"""Appointment API."""
from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends, Query

from app.core.security import require_roles
from app.database.connection import get_db
from app.schemas.appointment import AppointmentCreate, AppointmentOut, AppointmentUpdate
from app.services import appointment_service

router = APIRouter(
    prefix="/api/appointments", tags=["appointments"], dependencies=[Depends(require_roles('admin','superadmin','staff'))]
)


@router.post("", response_model=AppointmentOut, status_code=201)
def create_appointment(payload: AppointmentCreate, conn: sqlite3.Connection = Depends(get_db)):
    return appointment_service.create_appointment(conn, payload)


@router.get("", response_model=list[AppointmentOut])
def list_appointments(
    search: str = Query(default=""),
    status: str | None = None,
    appointment_date: str | None = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    conn: sqlite3.Connection = Depends(get_db),
):
    return appointment_service.list_appointments(
        conn, search, status, appointment_date, skip, limit
    )


@router.get("/{appointment_id}", response_model=AppointmentOut)
def get_appointment(appointment_id: int, conn: sqlite3.Connection = Depends(get_db)):
    return appointment_service.get_appointment(conn, appointment_id)


@router.put("/{appointment_id}", response_model=AppointmentOut)
def update_appointment(
    appointment_id: int, payload: AppointmentUpdate, conn: sqlite3.Connection = Depends(get_db)
):
    return appointment_service.update_appointment(conn, appointment_id, payload)


@router.delete("/{appointment_id}", status_code=204)
def delete_appointment(appointment_id: int, conn: sqlite3.Connection = Depends(get_db)):
    appointment_service.delete_appointment(conn, appointment_id)
