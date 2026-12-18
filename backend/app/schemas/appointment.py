"""Appointment request/response schemas."""
from __future__ import annotations

from pydantic import BaseModel, Field, field_validator

from app.schemas.common import ORMModel


class AppointmentBase(BaseModel):
    patient_id: int = Field(gt=0)
    doctor_id: int = Field(gt=0)
    department_id: int = Field(gt=0)
    appointment_date: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$")
    appointment_time: str = Field(pattern=r"^\d{2}:\d{2}$")
    reason: str = Field(default="", max_length=400)


class AppointmentCreate(AppointmentBase):
    status: str = Field(default="pending", pattern="^(pending|confirmed|completed|cancelled)$")

    @field_validator("appointment_time")
    @classmethod
    def valid_time(cls, value: str) -> str:
        hour, minute = map(int, value.split(":"))
        if hour > 23 or minute > 59:
            raise ValueError("Invalid time")
        return value


class AppointmentUpdate(BaseModel):
    patient_id: int | None = Field(default=None, gt=0)
    doctor_id: int | None = Field(default=None, gt=0)
    department_id: int | None = Field(default=None, gt=0)
    appointment_date: str | None = Field(default=None, pattern=r"^\d{4}-\d{2}-\d{2}$")
    appointment_time: str | None = Field(default=None, pattern=r"^\d{2}:\d{2}$")
    reason: str | None = None
    status: str | None = Field(default=None, pattern="^(pending|confirmed|completed|cancelled)$")


class AppointmentOut(ORMModel):
    appointment_id: int
    patient_id: int
    doctor_id: int
    department_id: int
    appointment_date: str
    appointment_time: str
    reason: str
    status: str
    created_at: str
    updated_at: str
    patient_name: str | None = None
    doctor_name: str | None = None
    department_name: str | None = None
