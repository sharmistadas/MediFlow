"""Application configuration loaded from environment variables / .env."""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BACKEND_DIR / ".env")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(BACKEND_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    APP_NAME: str = "MediFlow"
    DEBUG: bool = True
    SECRET_KEY: str = "dev-only-secret-change-this-value-before-deployment-12345"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    DB_PATH: str = "data/mediflow.db"
    UPLOAD_DIR: str = "uploads"
    DOCS_DIR: str = "../documents"
    SQL_DIR: str = "../database"

    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"
    OPENAI_EMBEDDING_MODEL: str = "text-embedding-3-small"
    EMBEDDING_PROVIDER: str = "auto"  # auto | openai | hash
    EMBEDDING_DIMENSIONS: int = 1536

    RAG_TOP_K: int = 3
    RAG_THRESHOLD: float = 0.22
    CHUNK_SIZE_CHARS: int = 900
    CHUNK_OVERLAP_CHARS: int = 150

    MAX_UPLOAD_MB: int = 10
    RATE_LIMIT_PER_MINUTE: int = 120
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:5173,http://127.0.0.1:5173,https://frontend-dun-five-12.vercel.app"

    @property
    def backend_dir(self) -> Path:
        return BACKEND_DIR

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
    def uses_openai(self) -> bool:
        if self.EMBEDDING_PROVIDER == "openai":
            return True
        if self.EMBEDDING_PROVIDER == "hash":
            return False
        return bool(self.OPENAI_API_KEY and self.OPENAI_API_KEY.startswith("sk-"))


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
