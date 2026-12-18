"""Admin authentication service."""
from __future__ import annotations

import sqlite3

from fastapi import HTTPException, status

from app.core.security import create_access_token, verify_password
from app.schemas.auth import LoginRequest


def authenticate(conn: sqlite3.Connection, credentials: LoginRequest) -> dict:
    row = conn.execute(
        "SELECT * FROM admins WHERE username = ?", (credentials.username.strip().lower(),)
    ).fetchone()
    if row is None or not verify_password(credentials.password, row["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect username or password"
        )
    if not row["is_active"]:
        raise HTTPException(status_code=403, detail="This admin account is disabled")
    token = create_access_token(
        {"sub": row["username"], "role": row["role"], "admin_id": row["admin_id"]}
    )
    return {
        "access_token": token,
        "token_type": "bearer",
        "role": row["role"],
        "full_name": row["full_name"],
    }


def get_admin_by_username(conn: sqlite3.Connection, username: str) -> dict:
    row = conn.execute("SELECT * FROM admins WHERE username = ?", (username,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Admin not found")
    return dict(row)
