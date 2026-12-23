"""Authentication routes for all roles."""
from __future__ import annotations

import sqlite3
from typing import Any

from fastapi import APIRouter, Depends

from app.core.security import get_current_user_payload
from app.database.connection import get_db
from app.schemas.auth import LoginRequest, TokenResponse
from app.services import auth_service

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, conn: sqlite3.Connection = Depends(get_db)):
    return auth_service.authenticate(conn, payload)


@router.get("/me")
def me(
    payload: dict[str, Any] = Depends(get_current_user_payload),
    conn: sqlite3.Connection = Depends(get_db),
):
    return auth_service.get_current_user(conn, payload)


@router.post("/logout")
def logout(payload: dict[str, Any] = Depends(get_current_user_payload)) -> dict:
    # JWTs are stateless; the frontend discards the token.
    return {"message": "Logged out", "username": payload.get("sub"), "role": payload.get("role")}
