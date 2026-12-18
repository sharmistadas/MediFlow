"""Authentication schemas."""
from __future__ import annotations

from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=1, max_length=200)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    full_name: str


class AdminOut(BaseModel):
    admin_id: int
    username: str
    full_name: str
    email: str
    role: str
    is_active: int
    created_at: str
