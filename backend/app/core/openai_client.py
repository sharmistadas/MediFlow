"""Reusable, safe OpenAI client factory and error classification.

The client is created lazily (after config is loaded) and cached per key/model
configuration. Secrets are never logged or returned in API responses.
"""
from __future__ import annotations

import hashlib
import threading
from typing import Any

from app.core.config import Settings, settings
from app.core.logging import get_logger

logger = get_logger("mediflow.openai")

_client_lock = threading.Lock()
_cached_client: Any = None
_cached_fingerprint: tuple[str, ...] = ()


class OpenAIServiceError(Exception):
    """User-safe OpenAI failure carrying an appropriate HTTP status code."""

    def __init__(self, message: str, status_code: int = 502, error_type: str = "openai_error"):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.error_type = error_type


def redact_secrets(text: str, secret: str = "") -> str:
    """Remove any configured key or sk-... substring from a message."""
    result = text or ""
    candidates = [secret or settings.OPENAI_API_KEY]
    for candidate in candidates:
        if candidate and len(candidate) >= 8:
            result = result.replace(candidate, "[REDACTED]")
    # OpenAI 401 messages include a masked key like PASTE_YO************HERE.
    import re

    result = re.sub(r"\bsk-[A-Za-z0-9_\-]{4}\*{2,}[A-Za-z0-9_\-]*\b", "[REDACTED]", result)
    result = re.sub(r"\b[A-Za-z0-9_\-]{4,}\*{4,}[A-Za-z0-9_\-]{2,}\b", "[REDACTED]", result)
    return result[:300]


def classify_openai_error(exc: Exception) -> OpenAIServiceError:
    """Map OpenAI SDK exceptions to a clear, non-secret error message."""
    import openai

    status = getattr(exc, "status_code", None)
    name = type(exc).__name__
    safe_detail = redact_secrets(str(exc))

    if isinstance(exc, (openai.AuthenticationError, openai.PermissionDeniedError)) or status in (401, 403):
        return OpenAIServiceError(
            "OpenAI authentication failed (401). OPENAI_API_KEY in backend/.env is invalid, "
            "revoked, or a placeholder. Replace it with a real key from "
            "https://platform.openai.com/api-keys and restart the backend.",
            status_code=502,
            error_type="authentication_error",
        )
    if isinstance(exc, openai.RateLimitError) or status == 429:
        return OpenAIServiceError(
            "OpenAI rate limit or quota exceeded (429). Check your OpenAI billing/usage limits "
            "and retry shortly, or leave OPENAI_API_KEY empty to use offline mode.",
            status_code=429,
            error_type="rate_limit_error",
        )
    if isinstance(exc, (openai.APITimeoutError, TimeoutError)):
        return OpenAIServiceError(
            "OpenAI request timed out. Check network connectivity and retry.",
            status_code=504,
            error_type="timeout_error",
        )
    if isinstance(exc, openai.APIConnectionError):
        return OpenAIServiceError(
            "Could not reach the OpenAI API. Check internet/proxy settings and retry.",
            status_code=503,
            error_type="connection_error",
        )
    if isinstance(exc, openai.InternalServerError) or (status is not None and status >= 500):
        return OpenAIServiceError(
            f"OpenAI server error (HTTP {status or 500}). Retry shortly.",
            status_code=502,
            error_type="server_error",
        )
    logger.warning("Unexpected OpenAI error type %s: %s", name, safe_detail)
    return OpenAIServiceError(
        f"OpenAI request failed ({name}). Check backend logs and your OpenAI configuration.",
        status_code=502,
        error_type=name,
    )


def get_openai_client(cfg: Settings | None = None) -> Any:
    """Return a cached OpenAI client, or None when OpenAI mode is not configured.

    Raises OpenAIServiceError with a safe configuration message when the provider
    is explicitly set to 'openai' but the key is missing/invalid/placeholder.
    """
    global _cached_client, _cached_fingerprint
    conf = cfg or settings
    status = conf.openai_key_status

    if status != "configured":
        if conf.EMBEDDING_PROVIDER == "openai":
            raise OpenAIServiceError(conf.openai_status_message, status_code=503, error_type="configuration_error")
        return None

    fingerprint = (
        hashlib.sha256(conf.OPENAI_API_KEY.encode("utf-8")).hexdigest(),
        conf.OPENAI_MODEL,
        conf.OPENAI_EMBEDDING_MODEL,
        str(conf.OPENAI_TIMEOUT_SECONDS),
        str(conf.OPENAI_MAX_RETRIES),
    )
    with _client_lock:
        if _cached_client is None or _cached_fingerprint != fingerprint:
            from openai import OpenAI

            _cached_client = OpenAI(
                api_key=conf.OPENAI_API_KEY,
                timeout=conf.OPENAI_TIMEOUT_SECONDS,
                max_retries=conf.OPENAI_MAX_RETRIES,
            )
            _cached_fingerprint = fingerprint
            logger.info("OpenAI client initialised (key status: configured, chat model: %s)", conf.OPENAI_MODEL)
        return _cached_client


def reset_openai_client() -> None:
    """Clear the cached client (useful in tests and after runtime config changes)."""
    global _cached_client, _cached_fingerprint
    with _client_lock:
        _cached_client = None
        _cached_fingerprint = ()


def verify_openai_connection(cfg: Settings | None = None) -> dict[str, Any]:
    """Perform a real authentication/live check via the installed OpenAI SDK."""
    conf = cfg or settings
    client = get_openai_client(conf)
    if client is None:
        return {
            "ok": False,
            "status": conf.openai_key_status,
            "mode": conf.openai_mode,
            "message": conf.openai_status_message,
        }
    try:
        # GET /v1/models verifies the key without generating paid completions.
        page = client.models.list()
        models = list(getattr(page, "data", []) or [])
        names = sorted(str(getattr(m, "id", "")) for m in models if getattr(m, "id", ""))
        logger.info("OpenAI authentication verified (%s models accessible)", len(names))
        return {
            "ok": True,
            "status": "configured",
            "mode": "openai",
            "chat_model": conf.OPENAI_MODEL,
            "embedding_model": conf.OPENAI_EMBEDDING_MODEL,
            "models_accessible": len(names),
            "message": "OpenAI API authentication succeeded.",
        }
    except Exception as exc:
        raise classify_openai_error(exc) from exc
