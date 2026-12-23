"""Doctor request/response schemas."""
from __future__ import annotations

from pydantic import BaseModel, Field

from app.schemas.common import ORMModel


class DoctorBase(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    department_id: int = Field(gt=0)
    qualification: str = Field(default="", max_length=200)
    experience_years: int = Field(default=0, ge=0, le=60)
    contact: str = Field(default="", max_length=80)
    availability_status: str = Field(default="available", pattern="^(available|busy|unavailable)$")
    is_demo: bool = True
    source_reference: str = Field(default="Synthetic educational record", max_length=300)


class DoctorCreate(DoctorBase):
    pass


class DoctorUpdate(BaseModel):
    full_name: str | None = None
    department_id: int | None = Field(default=None, gt=0)
    qualification: str | None = None
    experience_years: int | None = Field(default=None, ge=0, le=60)
    contact: str | None = None
    availability_status: str | None = Field(default=None, pattern="^(available|busy|unavailable)$")
    is_demo: bool | None = None
    source_reference: str | None = None


class DoctorOut(ORMModel):
    doctor_id: int
    full_name: str
    department_id: int
    qualification: str
    experience_years: int
    contact: str
    availability_status: str
    is_demo: int
    source_reference: str
    created_at: str
    updated_at: str
    department_name: str | None = None
