"""Rebuild all embeddings stored in SQLite after changing the embedding model.

Usage: uv run python scripts/rebuild_index.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.database.connection import get_connection, init_db, seed_db
from app.services.document_service import bootstrap_embeddings


def main() -> None:
    init_db()
    seed_db()
    with get_connection() as conn:
        conn.execute("UPDATE document_chunks SET embedding_json = '[]'")
    count = bootstrap_embeddings()
    print(f"Re-embedded {count} chunks in SQLite")


if __name__ == "__main__":
    main()
