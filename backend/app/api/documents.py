"""Admin document management API (PDF/TXT uploads for RAG)."""
from __future__ import annotations

import sqlite3
from typing import Any

from fastapi import APIRouter, Depends, File, UploadFile

from app.core.security import get_current_admin
from app.database.connection import get_db
from app.schemas.document import DocumentOut
from app.services import document_service

router = APIRouter(
    prefix="/api/documents", tags=["documents"], dependencies=[Depends(get_current_admin)]
)


@router.post("/upload", response_model=DocumentOut, status_code=201)
async def upload_document(
    file: UploadFile = File(...),
    admin: dict[str, Any] = Depends(get_current_admin),
    conn: sqlite3.Connection = Depends(get_db),
):
    content = await file.read()
    return document_service.upload_document(conn, file.filename or "document", content, admin.get("admin_id"))


@router.get("", response_model=list[DocumentOut])
def list_documents(conn: sqlite3.Connection = Depends(get_db)):
    return document_service.list_documents(conn)


@router.post("/{document_id}/reprocess", response_model=DocumentOut)
def reprocess_document(document_id: int, conn: sqlite3.Connection = Depends(get_db)):
    return document_service.process_document(conn, document_id)


@router.delete("/{document_id}", status_code=204)
def delete_document(document_id: int, conn: sqlite3.Connection = Depends(get_db)):
    document_service.delete_document(conn, document_id)
