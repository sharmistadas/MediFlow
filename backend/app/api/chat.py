"""Public patient enquiry chatbot API."""
from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends, Query

from app.database.connection import get_db
from app.schemas.chat import ChatMessageOut, ChatRequest, ChatResponse
from app.services import chat_service

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
def chat(payload: ChatRequest, conn: sqlite3.Connection = Depends(get_db)):
    return chat_service.send_message(conn, payload.message, payload.session_key)


@router.get("/history", response_model=list[ChatMessageOut])
def history(
    session_key: str = Query(min_length=1, max_length=120),
    conn: sqlite3.Connection = Depends(get_db),
):
    return chat_service.get_history(conn, session_key)


@router.delete("/history/{session_key}", status_code=204)
def clear_history(session_key: str, conn: sqlite3.Connection = Depends(get_db)):
    chat_service.clear_history(conn, session_key)
