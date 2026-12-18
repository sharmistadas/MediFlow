"""Admin dashboard statistics endpoint."""
from __future__ import annotations

import sqlite3
from typing import Any

from fastapi import APIRouter, Depends

from app.core.security import get_current_admin
from app.database.connection import get_db
from app.schemas.dashboard import DashboardStats
from app.services import dashboard_service

router = APIRouter(
    prefix="/api/dashboard", tags=["dashboard"], dependencies=[Depends(get_current_admin)]
)


@router.get("/stats", response_model=DashboardStats)
def stats(
    conn: sqlite3.Connection = Depends(get_db),
    admin: dict[str, Any] = Depends(get_current_admin),
):
    return dashboard_service.get_stats(conn)
