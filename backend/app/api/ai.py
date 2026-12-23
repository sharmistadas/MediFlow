"""Safe OpenAI diagnostics endpoints (never expose secrets)."""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends

from app.core.config import settings
from app.core.openai_client import OpenAIServiceError, verify_openai_connection
from app.core.security import get_current_admin

router = APIRouter(prefix="/api/ai", tags=["ai"])


@router.get("/status")
def ai_status() -> dict[str, Any]:
    """Public configuration status with safe guidance and zero secret values."""
    return {
        "key_status": settings.openai_key_status,
        "mode": settings.openai_mode,
        "uses_openai": settings.uses_openai,
        "chat_model": settings.OPENAI_MODEL,
        "embedding_model": settings.OPENAI_EMBEDDING_MODEL,
        "embedding_provider_setting": settings.EMBEDDING_PROVIDER,
        "message": settings.openai_status_message,
    }


@router.post("/test")
def ai_test(admin: dict[str, Any] = Depends(get_current_admin)) -> dict[str, Any]:
    """Admin-only real OpenAI authentication check via the installed SDK."""
    try:
        return verify_openai_connection()
    except OpenAIServiceError as exc:
        return {
            "ok": False,
            "status": settings.openai_key_status,
            "mode": settings.openai_mode,
            "error_type": exc.error_type,
            "message": exc.message,
        }
