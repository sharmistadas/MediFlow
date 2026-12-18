"""Chatbot schemas."""
from __future__ import annotations

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    session_key: str | None = Field(default=None, max_length=120)


class SourceReference(BaseModel):
    source: str
    document_title: str
    score: float
    excerpt: str


class ChatResponse(BaseModel):
    session_key: str
    answer: str
    sources: list[SourceReference]
    mode: str


class ChatMessageOut(BaseModel):
    message_id: int
    role: str
    content: str
    sources_json: str
    created_at: str
