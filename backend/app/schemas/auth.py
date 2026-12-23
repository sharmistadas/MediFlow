"""Authentication schemas."""
from __future__ import annotations

from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    # `username` carries the ID or email typed into the role-specific login page.
    # Keeping the field name preserves compatibility with the original clients.
    username: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=1, max_length=200)
    role: str = Field(default="admin", pattern="^(admin|staff|doctor|patient)$")
    remember_me: bool = False


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    full_name: str
    user_id: int | None = None
    username: str | None = None


class AdminOut(BaseModel):
    admin_id: int
    username: str
    full_name: str
    email: str
    role: str
    is_active: int
    created_at: str


class UserOut(BaseModel):
    id: int
    username: str
    full_name: str
    role: str
    email: str = ""
    extra: dict = {}
