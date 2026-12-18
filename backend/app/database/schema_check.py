"""Diagnostic helpers for checking schema integrity."""
from __future__ import annotations

import sqlite3

from app.core.logging import get_logger

logger = get_logger("mediflow.schema_check")

EXPECTED_TABLES = {
    "admins", "patients", "doctors", "departments", "appointments",
    "documents", "document_chunks", "chat_sessions", "chat_messages",
}


def check_schema(conn: sqlite3.Connection) -> dict[str, object]:
    rows = conn.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
    ).fetchall()
    found = {r["name"] for r in rows}
    fk_violations = conn.execute("PRAGMA foreign_key_check").fetchall()
    result = {
        "tables_found": sorted(found),
        "missing_tables": sorted(EXPECTED_TABLES - found),
        "foreign_key_violations": len(fk_violations),
        "integrity_ok": conn.execute("PRAGMA integrity_check").fetchone()[0] == "ok",
    }
    logger.info("Schema check: %s", result)
    return result
