"""Load text from uploaded TXT and PDF files."""
from __future__ import annotations

from pathlib import Path

from fastapi import HTTPException

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger("mediflow.rag.loader")
ALLOWED_EXTENSIONS = {"pdf", "txt"}


def resolve_path(file_path: str) -> Path:
    """Paths may be relative to backend/ (uploads) or project root (seed docs)."""
    candidate = Path(file_path)
    if candidate.is_absolute() and candidate.exists():
        return candidate
    for base in (settings.backend_dir, settings.backend_dir.parent):
        resolved = (base / candidate).resolve()
        if resolved.exists():
            return resolved
    raise HTTPException(status_code=404, detail="Document file not found on disk")


def validate_upload(filename: str, size_bytes: int) -> str:
    extension = Path(filename).suffix.lower().lstrip(".")
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Only PDF and TXT documents are allowed")
    max_bytes = settings.MAX_UPLOAD_MB * 1024 * 1024
    if size_bytes > max_bytes:
        raise HTTPException(status_code=413, detail=f"File exceeds {settings.MAX_UPLOAD_MB} MB limit")
    if size_bytes == 0:
        raise HTTPException(status_code=400, detail="Empty files cannot be processed")
    return extension


def load_text(file_path: str) -> str:
    """Extract plain text from a stored document."""
    path = resolve_path(file_path)
    if path.suffix.lower() == ".txt":
        text = path.read_text(encoding="utf-8", errors="replace")
    elif path.suffix.lower() == ".pdf":
        try:
            from pypdf import PdfReader

            reader = PdfReader(str(path))
            text = "\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception as exc:
            raise HTTPException(status_code=422, detail=f"Could not read PDF: {exc}") from exc
    else:
        raise HTTPException(status_code=400, detail="Unsupported document type")
    text = text.replace("\x00", "").strip()
    if not text:
        raise HTTPException(status_code=422, detail="No readable text found in document")
    logger.info("Loaded %s characters from %s", len(text), path.name)
    return text
