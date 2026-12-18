"""Document upload, processing, re-indexing and deletion."""
from __future__ import annotations

import sqlite3
import uuid
from pathlib import Path
from typing import Any

from fastapi import HTTPException

from app.core.config import settings
from app.core.logging import get_logger
from app.rag import document_loader, embedding_service, text_chunker, vector_store

logger = get_logger("mediflow.documents")


def list_documents(conn: sqlite3.Connection) -> list[dict[str, Any]]:
    return [dict(r) for r in conn.execute(
        "SELECT * FROM documents ORDER BY document_id DESC"
    ).fetchall()]


def get_document(conn: sqlite3.Connection, document_id: int) -> dict[str, Any]:
    row = conn.execute("SELECT * FROM documents WHERE document_id = ?", (document_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return dict(row)


def process_document(conn: sqlite3.Connection, document_id: int) -> dict[str, Any]:
    """Text -> chunks -> embeddings -> SQL storage. Safe to call repeatedly."""
    doc = get_document(conn, document_id)
    conn.execute(
        "UPDATE documents SET processing_status = 'processing', error_message = '', updated_at = datetime('now') WHERE document_id = ?",
        (document_id,),
    )
    conn.commit()
    try:
        text = document_loader.load_text(doc["file_path"])
        chunks = text_chunker.chunk_text(text)
        if not chunks:
            raise ValueError("No chunks produced from document")
        embeddings = embedding_service.embed_texts(chunks)
        vector_store.save_chunks(conn, document_id, chunks, embeddings)
    except Exception as exc:
        logger.exception("Processing failed for document %s", document_id)
        conn.execute(
            "UPDATE documents SET processing_status = 'failed', error_message = ?, updated_at = datetime('now') WHERE document_id = ?",
            (str(exc)[:400], document_id),
        )
        conn.commit()
        raise HTTPException(status_code=422, detail=f"Document processing failed: {exc}") from exc
    return get_document(conn, document_id)


def upload_document(
    conn: sqlite3.Connection, filename: str, content: bytes, admin_id: int | None
) -> dict[str, Any]:
    extension = document_loader.validate_upload(filename, len(content))
    safe_name = f"{uuid.uuid4().hex}.{extension}"
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    destination = settings.upload_dir / safe_name
    destination.write_bytes(content)
    relative_path = f"{settings.UPLOAD_DIR}/{safe_name}"
    title = Path(filename).stem[:120]
    try:
        cur = conn.execute(
            """INSERT INTO documents
                 (title, original_filename, stored_filename, file_path, file_type,
                  file_size_bytes, description, processing_status, uploaded_by)
               VALUES (?, ?, ?, ?, ?, ?, ?, 'uploaded', ?)""",
            (title, Path(filename).name[:200], safe_name, relative_path,
             extension, len(content), "Uploaded through MediFlow admin", admin_id),
        )
    except Exception:
        destination.unlink(missing_ok=True)
        raise
    conn.commit()
    return process_document(conn, cur.lastrowid)


def delete_document(conn: sqlite3.Connection, document_id: int) -> None:
    doc = get_document(conn, document_id)
    conn.execute("DELETE FROM documents WHERE document_id = ?", (document_id,))
    try:
        path = document_loader.resolve_path(doc["file_path"])
        path.unlink(missing_ok=True)
    except HTTPException:
        logger.warning("Stored file missing for document %s; SQL row removed anyway", document_id)


def bootstrap_embeddings() -> int:
    """Fill embeddings for seeded chunks so RAG works on first startup."""
    from app.database.connection import get_connection

    with get_connection() as conn:
        count = vector_store.fill_missing_embeddings(conn, embedding_service.embed_texts)
    if count:
        logger.info("Backfilled embeddings for %s seeded chunks", count)
    return count


def reindex_all(conn: sqlite3.Connection) -> list[int]:
    ids = [row["document_id"] for row in conn.execute("SELECT document_id FROM documents")]
    for document_id in ids:
        process_document(conn, document_id)
    return ids
