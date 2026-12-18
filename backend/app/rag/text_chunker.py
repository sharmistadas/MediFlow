"""Split document text into meaningful overlapping chunks."""
from __future__ import annotations

import re

from app.core.config import settings


def _split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+", text.replace("\r", " "))
    return [p.strip() for p in parts if p.strip()]


def chunk_text(text: str, chunk_size: int | None = None, overlap: int | None = None) -> list[str]:
    """Sentence-aware chunking with character overlap.

    Very long sentences are split on word boundaries so no chunk exceeds
    chunk_size characters.
    """
    chunk_size = chunk_size or settings.CHUNK_SIZE_CHARS
    overlap = overlap if overlap is not None else settings.CHUNK_OVERLAP_CHARS
    if chunk_size < 100:
        raise ValueError("chunk_size must be at least 100 characters")
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size")

    sentences = _split_sentences(text)
    chunks: list[str] = []
    current = ""

    for sentence in sentences:
        words = sentence.split()
        pieces: list[str] = []
        piece = ""
        for word in words:
            candidate = f"{piece} {word}".strip()
            if len(candidate) > chunk_size and piece:
                pieces.append(piece)
                piece = word
            else:
                piece = candidate
        if piece:
            pieces.append(piece)

        for piece in pieces:
            candidate = f"{current} {piece}".strip()
            if current and len(candidate) > chunk_size:
                chunks.append(current)
                tail = current[-overlap:] if overlap else ""
                current = f"{tail} {piece}".strip()
            else:
                current = candidate
    if current:
        chunks.append(current)
    return chunks
