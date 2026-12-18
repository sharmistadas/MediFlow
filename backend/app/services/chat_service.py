"""Chat session persistence and RAG orchestration."""
from __future__ import annotations

import json
import sqlite3
import uuid
from typing import Any

from fastapi import HTTPException

from app.core.logging import get_logger
from app.rag import rag_pipeline, retriever

logger = get_logger("mediflow.chat")


def _ensure_session(conn: sqlite3.Connection, session_key: str | None) -> str:
    key = session_key.strip() if session_key and session_key.strip() else f"session-{uuid.uuid4().hex}"
    if not conn.execute(
        "SELECT 1 FROM chat_sessions WHERE session_key = ?", (key,)
    ).fetchone():
        conn.execute(
            "INSERT INTO chat_sessions (session_key, visitor_label) VALUES (?, ?)",
            (key, "Patient visitor"),
        )
    return key


def send_message(conn: sqlite3.Connection, message: str, session_key: str | None) -> dict[str, Any]:
    key = _ensure_session(conn, session_key)
    session = conn.execute(
        "SELECT session_id FROM chat_sessions WHERE session_key = ?", (key,)
    ).fetchone()
    session_id = session["session_id"]
    safe_question = retriever.sanitise_question(message)

    conn.execute(
        "INSERT INTO chat_messages (session_id, role, content) VALUES (?, 'user', ?)",
        (session_id, safe_question),
    )
    result = rag_pipeline.answer_question(conn, safe_question)
    conn.execute(
        """INSERT INTO chat_messages (session_id, role, content, sources_json)
           VALUES (?, 'assistant', ?, ?)""",
        (session_id, result["answer"], json.dumps(result["sources"])),
    )
    conn.execute(
        "UPDATE chat_sessions SET updated_at = datetime('now') WHERE session_id = ?",
        (session_id,),
    )
    return {"session_key": key, **result}


def get_history(conn: sqlite3.Connection, session_key: str, limit: int = 100) -> list[dict[str, Any]]:
    rows = conn.execute(
        """SELECT m.message_id, m.role, m.content, m.sources_json, m.created_at
           FROM chat_messages m
           JOIN chat_sessions s ON s.session_id = m.session_id
           WHERE s.session_key = ?
           ORDER BY m.message_id DESC LIMIT ?""",
        (session_key, limit),
    ).fetchall()
    return [dict(r) for r in reversed(rows)]


def clear_history(conn: sqlite3.Connection, session_key: str) -> None:
    session = conn.execute(
        "SELECT session_id FROM chat_sessions WHERE session_key = ?", (session_key,)
    ).fetchone()
    if session is None:
        raise HTTPException(status_code=404, detail="Chat session not found")
    conn.execute("DELETE FROM chat_messages WHERE session_id = ?", (session["session_id"],))
