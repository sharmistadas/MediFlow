"""Plain Python domain models (dataclasses, NOT ORM).

SQLite rows returned as sqlite3.Row are converted by the service layer.
These classes document the shape of each entity and are used by helpers.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class Patient:
    patient_id: int
    full_name: str
    age: int
    gender: str
    phone: str
    email: str
    address: str
    city: str
    registration_date: str

    @classmethod
    def from_row(cls, row: Any) -> "Patient":
        return cls(**dict(row))


@dataclass
class Doctor:
    doctor_id: int
    full_name: str
    department_id: int
    qualification: str
    experience_years: int
    contact: str
    availability_status: str
    is_demo: int

    @classmethod
    def from_row(cls, row: Any) -> "Doctor":
        return cls(**dict(row))


@dataclass
class Appointment:
    appointment_id: int
    patient_id: int
    doctor_id: int
    department_id: int
    appointment_date: str
    appointment_time: str
    reason: str
    status: str

    @classmethod
    def from_row(cls, row: Any) -> "Appointment":
        return cls(**dict(row))
