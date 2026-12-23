"""Patient request/response schemas."""
from __future__ import annotations

from datetime import date

from pydantic import BaseModel, Field, field_validator

# We validate email with a small custom validator to avoid an extra dependency.
from app.schemas.common import ORMModel


class PatientBase(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    age: int = Field(ge=0, le=120)
    gender: str = Field(pattern="^(Male|Female|Other)$")
    phone: str = Field(min_length=7, max_length=20)
    email: str = Field(default="", min_length=0, max_length=150)
    address: str = Field(default="", max_length=300)
    city: str = Field(default="Bhubaneswar", max_length=80)
    registration_date: date | None = None

    @field_validator("email")
    @classmethod
    def check_email(cls, value: str) -> str:
        value = (value or "").strip().lower()
        if not value:
            return ""
        if "@" not in value or "." not in value.split("@")[-1]:
            raise ValueError("Enter a valid email address")
        return value

    @field_validator("full_name", "phone", "address", "city")
    @classmethod
    def stripped(cls, value: str) -> str:
        return value.strip()


class PatientCreate(PatientBase):
    pass


class PatientUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=120)
    age: int | None = Field(default=None, ge=0, le=120)
    gender: str | None = Field(default=None, pattern="^(Male|Female|Other)$")
    phone: str | None = Field(default=None, min_length=7, max_length=20)
    email: str | None = Field(default=None, min_length=0, max_length=150)
    address: str | None = Field(default=None, max_length=300)
    city: str | None = Field(default=None, max_length=80)

    @field_validator("email")
    @classmethod
    def check_email(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip().lower()
        if not value:
            return ""
        if "@" not in value or "." not in value.split("@")[-1]:
            raise ValueError("Enter a valid email address")
        return value


class PatientOut(ORMModel):
    patient_id: int
    full_name: str
    age: int
    gender: str
    phone: str
    email: str
    address: str
    city: str
    registration_date: str
    created_at: str
    updated_at: str
