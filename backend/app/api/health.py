"""Health and database diagnostics endpoints (public)."""
from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends

from app.core.config import settings
from app.database.connection import get_db
from app.database.schema_check import check_schema
from app.database.seed_check import check_seed

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health")
def health(conn: sqlite3.Connection = Depends(get_db)) -> dict:
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "database": "sqlite",
        "database_file": str(settings.db_file),
        "openai_mode": "enabled" if settings.uses_openai else "offline-fallback",
        "tables": check_schema(conn),
        "seed": check_seed(conn),
    }
