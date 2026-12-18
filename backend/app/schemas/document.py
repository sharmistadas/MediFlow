"""Document schemas."""
from __future__ import annotations

from pydantic import BaseModel


class DocumentOut(BaseModel):
    document_id: int
    title: str
    original_filename: str
    stored_filename: str
    file_type: str
    file_size_bytes: int
    description: str
    processing_status: str
    error_message: str
    chunk_count: int
    created_at: str
    updated_at: str


class ReprocessRequest(BaseModel):
    document_id: int
