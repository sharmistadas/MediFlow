"""Application configuration loaded from environment variables / .env.

Environment loading is anchored to the backend project root (absolute path), so
the app behaves consistently regardless of the current working directory and
never depends on python-dotenv's find_dotenv() assertion-prone discovery.
"""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]
ENV_FILE = BACKEND_DIR / ".env"

# Load once before Settings is constructed; explicit absolute path avoids
# find_dotenv() AssertionError and cwd-dependent behaviour.
load_dotenv(ENV_FILE, override=False)

PLACEHOLDER_MARKERS = (
    "paste_yo", "your_api", "your-api", "yourapi", "replace_me", "replace-this",
    "changeme", "change_me", "placeholder", "example", "dummy",
    "sk-test-key", "sk-xxxxx", "sk-your", "sk-paste", "<", ">",
)


def normalise_api_key(value: str) -> str:
    """Strip common paste mistakes without ever inventing or replacing a key."""
    key = (value or "").strip().strip('"').strip("'").strip()
    if key.lower().startswith("bearer "):
        key = key[7:].strip()
    return key


def classify_api_key(raw_key: str) -> tuple[str, str]:
    """Return (status, safe_message). Never returns or logs the key value."""
    key = normalise_api_key(raw_key)
    if not key:
        return (
            "missing",
            "OPENAI_API_KEY is not set in backend/.env. Add a real key starting with 'sk-' "
            "or leave it empty to use the documented offline extractive mode.",
        )
    lowered = key.lower()
    if any(marker in lowered for marker in PLACEHOLDER_MARKERS):
        return (
            "placeholder",
            "OPENAI_API_KEY in backend/.env is still a placeholder. Replace it with your "
            "real OpenAI key from https://platform.openai.com/api-keys (starting with 'sk-') "
            "and restart the backend. Never commit backend/.env.",
        )
    if not key.startswith("sk-"):
        return (
            "malformed",
            "OPENAI_API_KEY must start with 'sk-'. Check for accidental whitespace, quotes, "
            "or a truncated/pasted value in backend/.env, then restart the backend.",
        )
    if len(key) < 24 or any(ch.isspace() for ch in key):
        return (
            "malformed",
            "OPENAI_API_KEY looks truncated or contains whitespace. Re-copy the complete "
            "key from OpenAI into backend/.env with no quotes or extra spaces.",
        )
    return ("configured", "OpenAI API key is configured.")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(ENV_FILE),
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    APP_NAME: str = "MediFlow"
    DEBUG: bool = True
    SECRET_KEY: str = "dev-only-secret-change-this-value-before-deployment-12345"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REMEMBER_TOKEN_EXPIRE_DAYS: int = 14

    DB_PATH: str = "data/mediflow.db"
    UPLOAD_DIR: str = "uploads"
    DOCS_DIR: str = "../documents"
    SQL_DIR: str = "../database"

    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"
    OPENAI_EMBEDDING_MODEL: str = "text-embedding-3-small"
    EMBEDDING_PROVIDER: str = "auto"  # auto | openai | hash
    EMBEDDING_DIMENSIONS: int = 1536
    OPENAI_TIMEOUT_SECONDS: float = 30.0
    OPENAI_MAX_RETRIES: int = 2

    RAG_TOP_K: int = 3
    RAG_THRESHOLD: float = 0.22
    CHUNK_SIZE_CHARS: int = 900
    CHUNK_OVERLAP_CHARS: int = 150

    MAX_UPLOAD_MB: int = 10
    RATE_LIMIT_PER_MINUTE: int = 120
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:5173,http://127.0.0.1:5173"

    @field_validator("OPENAI_API_KEY")
    @classmethod
    def clean_api_key(cls, value: str) -> str:
        return normalise_api_key(value)

    @property
    def backend_dir(self) -> Path:
        return BACKEND_DIR

    @property
    def env_file(self) -> Path:
        return ENV_FILE

    @property
    def db_file(self) -> Path:
        return (self.backend_dir / self.DB_PATH).resolve()

    @property
    def upload_dir(self) -> Path:
        return (self.backend_dir / self.UPLOAD_DIR).resolve()

    @property
    def docs_dir(self) -> Path:
        return (self.backend_dir / self.DOCS_DIR).resolve()

    @property
    def sql_dir(self) -> Path:
        return (self.backend_dir / self.SQL_DIR).resolve()

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    @property
    def openai_key_status(self) -> str:
        """One of: missing | placeholder | malformed | configured."""
        return classify_api_key(self.OPENAI_API_KEY)[0]

    @property
    def openai_status_message(self) -> str:
        return classify_api_key(self.OPENAI_API_KEY)[1]

    @property
    def uses_openai(self) -> bool:
        if self.EMBEDDING_PROVIDER == "hash":
            return False
        return self.openai_key_status == "configured"

    @property
    def openai_mode(self) -> str:
        """Safe, non-secret mode label for health/diagnostics."""
        if self.uses_openai:
            return "openai"
        if self.EMBEDDING_PROVIDER == "openai" or self.openai_key_status != "missing":
            return f"offline-fallback ({self.openai_key_status})"
        return "offline-fallback"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
