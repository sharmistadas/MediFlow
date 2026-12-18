"""Admin authentication routes."""
from __future__ import annotations

import sqlite3
from typing import Any

from fastapi import APIRouter, Depends

from app.core.security import get_current_admin
from app.database.connection import get_db
from app.schemas.auth import AdminOut, LoginRequest, TokenResponse
from app.services import auth_service

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, conn: sqlite3.Connection = Depends(get_db)):
    return auth_service.authenticate(conn, payload)


@router.get("/me", response_model=AdminOut)
def me(
    admin: dict[str, Any] = Depends(get_current_admin),
    conn: sqlite3.Connection = Depends(get_db),
):
    return auth_service.get_admin_by_username(conn, admin["username"])


@router.post("/logout")
def logout(admin: dict[str, Any] = Depends(get_current_admin)) -> dict:
    # JWTs are stateless; the frontend discards the token. A server-side
    # deny-list can be added here in a production deployment.
    return {"message": "Logged out", "username": admin["username"]}
