"""Full RAG orchestration: retrieve from SQL -> generate answer -> sources."""
from __future__ import annotations

import sqlite3
from typing import Any

from app.core.logging import get_logger
from app.rag import llm_service, retriever

logger = get_logger("mediflow.rag.pipeline")


def answer_question(conn: sqlite3.Connection, question: str) -> dict[str, Any]:
    chunks = retriever.retrieve(conn, question)
    answer, mode = llm_service.generate_answer(question, chunks)
    sources = [
        {
            "source": chunk["source_reference"],
            "document_title": chunk["document_title"],
            "score": chunk["score"],
            "excerpt": chunk["excerpt"],
        }
        for chunk in chunks
    ]
    logger.info("RAG answer generated in %s mode with %s sources", mode, len(sources))
    return {"answer": answer, "sources": sources, "mode": mode}
