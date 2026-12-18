"""Embedding generation: OpenAI, with a deterministic local fallback.

The fallback uses the hashing trick so the demo works without an API key.
Embeddings are ALWAYS stored in the SQL database as JSON text.
"""
from __future__ import annotations

import hashlib
import math
import re
from functools import lru_cache

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger("mediflow.rag.embeddings")
TOKEN_RE = re.compile(r"[a-z0-9]+")
STOPWORDS = {
    "the", "a", "an", "is", "are", "was", "were", "of", "in", "on", "at", "to",
    "for", "and", "or", "how", "what", "where", "which", "can", "do", "does",
    "i", "you", "it", "this", "that", "with", "from", "be", "my", "your",
}


@lru_cache(maxsize=1)
def _openai_client():
    if not settings.uses_openai:
        return None
    from openai import OpenAI

    return OpenAI(api_key=settings.OPENAI_API_KEY, timeout=30.0, max_retries=2)


def _hash_embedding(text: str, dimensions: int | None = None) -> list[float]:
    dims = dimensions or settings.EMBEDDING_DIMENSIONS
    vector = [0.0] * dims
    tokens = TOKEN_RE.findall(text.lower())
    for token in tokens:
        digest = hashlib.sha256(token.encode("utf-8")).digest()
        index = int.from_bytes(digest[:4], "big") % dims
        sign = 1.0 if digest[4] % 2 == 0 else -1.0
        weight = 0.15 if token in STOPWORDS else 1.0
        vector[index] += sign * weight
    # Add character trigrams to improve partial-word matching.
    normalised = " " + re.sub(r"\s+", " ", text.lower()) + " "
    for i in range(max(0, len(normalised) - 2)):
        trigram = normalised[i : i + 3]
        digest = hashlib.sha256(trigram.encode("utf-8")).digest()
        index = int.from_bytes(digest[:4], "big") % dims
        sign = 1.0 if digest[4] % 2 == 0 else -1.0
        vector[index] += 0.08 * sign
    norm = math.sqrt(sum(v * v for v in vector))
    if norm == 0:
        # Guarantee a non-zero vector for empty/unknown text.
        vector[0] = 1.0
        return vector
    return [v / norm for v in vector]


def embed_texts(texts: list[str]) -> list[list[float]]:
    """Return one embedding vector per text."""
    client = _openai_client()
    if client is not None:
        try:
            response = client.embeddings.create(
                model=settings.OPENAI_EMBEDDING_MODEL, input=texts
            )
            return [list(item.embedding) for item in sorted(response.data, key=lambda i: i.index)]
        except Exception as exc:
            logger.warning("OpenAI embeddings failed (%s); using local hashing embeddings", exc)
    return [_hash_embedding(text) for text in texts]


def embed_text(text: str) -> list[float]:
    return embed_texts([text])[0]


def embedding_provider() -> str:
    return "openai" if _openai_client() is not None else "hash"
