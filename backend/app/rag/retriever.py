"""Top-K SQL retrieval with Python similarity, threshold and injection filtering."""
from __future__ import annotations

import re
import sqlite3
from typing import Any

from app.core.config import settings
from app.core.logging import get_logger
from app.rag import embedding_service, vector_store

logger = get_logger("mediflow.rag.retriever")

INJECTION_PATTERNS = re.compile(
    r"ignore (all |any )?(previous|prior|above) instructions|"
    r"disregard (the )?system|reveal (your )?(system prompt|api key)|"
    r"act as (an? )?(unrestricted|developer)",
    re.IGNORECASE,
)


CONTENT_WORDS = re.compile(r"[a-z0-9]+")
STOPWORDS = {
    "the", "a", "an", "is", "are", "was", "were", "of", "in", "on", "at", "to",
    "for", "and", "or", "how", "what", "where", "which", "who", "can", "do",
    "does", "i", "you", "it", "this", "that", "with", "from", "be", "my", "your",
}


def lexical_score(question: str, content: str) -> float:
    """Fraction of meaningful question words found in the chunk (hybrid signal)."""
    query_words = {w for w in CONTENT_WORDS.findall(question.lower()) if w not in STOPWORDS}
    if not query_words:
        return 0.0
    text = content.lower()
    return sum(1 for word in query_words if word in text) / len(query_words)


def sanitise_question(question: str) -> str:
    """Strip control characters and flag (not execute) injection attempts."""
    cleaned = "".join(ch for ch in question if ch.isprintable() or ch in "\n\t").strip()
    if INJECTION_PATTERNS.search(cleaned):
        logger.warning("Prompt-injection pattern detected in a question; treated as untrusted data")
    return cleaned[:2000]


def retrieve(
    conn: sqlite3.Connection,
    question: str,
    top_k: int | None = None,
    threshold: float | None = None,
) -> list[dict[str, Any]]:
    top_k = top_k or settings.RAG_TOP_K
    threshold = threshold if threshold is not None else settings.RAG_THRESHOLD
    query_question = sanitise_question(question)
    query_vector = embedding_service.embed_text(query_question)
    candidates = vector_store.fetch_ready_chunks(conn)
    scored = []
    for chunk in candidates:
        semantic = vector_store.cosine_similarity(query_vector, chunk["embedding"])
        lexical = lexical_score(query_question, chunk["content"])
        # Hybrid score keeps hashing embeddings useful without a vector DB.
        score = 0.6 * semantic + 0.4 * lexical
        if score >= threshold:
            item = dict(chunk)
            item["score"] = round(score, 4)
            item["excerpt"] = chunk["content"][:300]
            scored.append(item)
    scored.sort(key=lambda item: item["score"], reverse=True)
    logger.info("Retrieved %s of %s chunks (threshold %.2f)", len(scored[:top_k]), len(candidates), threshold)
    return scored[:top_k]
