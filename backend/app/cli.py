"""MediFlow backend CLI: safe OpenAI checks and explicit RAG reindexing.

Run with: uv run python -m app.cli check-openai
           uv run python -m app.cli reindex-embeddings
"""
from __future__ import annotations

import argparse
import sys

from app.core.config import settings
from app.core.openai_client import OpenAIServiceError, verify_openai_connection


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="MediFlow backend utilities")
    parser.add_argument("command", choices=["check-openai", "reindex-embeddings"])
    args = parser.parse_args(argv)

    if args.command == "check-openai":
        try:
            result = verify_openai_connection()
        except OpenAIServiceError as exc:
            print(f"FAIL: {exc.message}")
            return 1
        print(f"status={result['status']} mode={result['mode']} message={result['message']}")
        if result.get("ok"):
            print(f"chat_model={result['chat_model']} embedding_model={result['embedding_model']} models_accessible={result['models_accessible']}")
            return 0
        print(f"guidance={settings.openai_status_message}")
        return 1

    if args.command == "reindex-embeddings":
        from app.database.connection import get_connection
        from app.services import document_service

        with get_connection() as conn:
            ids = document_service.reindex_all(conn)
        print(f"Reindexed {len(ids)} document(s) using provider={settings.openai_mode}")
        return 0

    return 2


if __name__ == "__main__":
    sys.exit(main())
