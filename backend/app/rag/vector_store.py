"""SQL-based vector storage and Python cosine similarity (no vector database)."""
from __future__ import annotations

import json
import math
import sqlite3
from typing import Any


def cosine_similarity(a: list[float], b: list[float]) -> float:
    if not a or not b:
        return 0.0
    length = min(len(a), len(b))
    dot = sum(a[i] * b[i] for i in range(length))
    norm_a = math.sqrt(sum(v * v for v in a[:length]))
    norm_b = math.sqrt(sum(v * v for v in b[:length]))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


def fetch_ready_chunks(conn: sqlite3.Connection, limit: int = 1000) -> list[dict[str, Any]]:
    """SQL retrieval step: only ready, embedded, public knowledge chunks."""
    rows = conn.execute(
        """SELECT c.chunk_id, c.document_id, c.chunk_index, c.content,
                  c.embedding_json, c.source_reference, d.title AS document_title
           FROM document_chunks c
           INNER JOIN documents d ON d.document_id = c.document_id
           WHERE d.processing_status = 'ready'
             AND c.embedding_json IS NOT NULL
             AND c.embedding_json != '[]'
           ORDER BY c.document_id, c.chunk_index
           LIMIT ?""",
        (limit,),
    ).fetchall()
    result = []
    for row in rows:
        item = dict(row)
        try:
            item["embedding"] = json.loads(item["embedding_json"])
        except (json.JSONDecodeError, TypeError):
            continue
        if isinstance(item["embedding"], list) and item["embedding"]:
            result.append(item)
    return result


def save_chunks(
    conn: sqlite3.Connection,
    document_id: int,
    chunks: list[str],
    embeddings: list[list[float]],
) -> int:
    """Replace all chunks for a document in one transaction."""
    conn.execute("BEGIN IMMEDIATE")
    conn.execute("DELETE FROM document_chunks WHERE document_id = ?", (document_id,))
    for index, (content, embedding) in enumerate(zip(chunks, embeddings)):
        conn.execute(
            """INSERT INTO document_chunks
                 (document_id, chunk_index, content, embedding_json, token_count, source_reference)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (
                document_id,
                index,
                content,
                json.dumps(embedding),
                len(content.split()),
                f"doc-{document_id}#chunk-{index}",
            ),
        )
    conn.execute(
        "UPDATE documents SET chunk_count = ?, processing_status = 'ready', "
        "error_message = '', updated_at = datetime('now') WHERE document_id = ?",
        (len(chunks), document_id),
    )
    conn.commit()
    return len(chunks)


def fill_missing_embeddings(
    conn: sqlite3.Connection, embedding_fn, batch_size: int = 64
) -> int:
    """Backfill embeddings for chunks seeded with '[]' (e.g. first run)."""
    rows = conn.execute(
        """SELECT chunk_id, content FROM document_chunks
           WHERE embedding_json = '[]' OR embedding_json IS NULL"""
    ).fetchall()
    if not rows:
        return 0
    for start in range(0, len(rows), batch_size):
        batch = rows[start : start + batch_size]
        vectors = embedding_fn([row["content"] for row in batch])
        for row, vector in zip(batch, vectors):
            conn.execute(
                "UPDATE document_chunks SET embedding_json = ?, token_count = ? WHERE chunk_id = ?",
                (json.dumps(vector), len(row["content"].split()), row["chunk_id"]),
            )
    conn.commit()
    return len(rows)
