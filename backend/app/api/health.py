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
        "openai_mode": settings.openai_mode,
        "openai_key_status": settings.openai_key_status,
        "openai_config_message": settings.openai_status_message,
        "tables": check_schema(conn),
        "seed": check_seed(conn),
    }
