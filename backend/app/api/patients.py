"""Patient API - protected by JWT admin authentication."""
from __future__ import annotations

import sqlite3
from typing import Any

from fastapi import APIRouter, Depends, Query

from app.core.security import get_current_admin
from app.database.connection import get_db
from app.schemas.patient import PatientCreate, PatientOut, PatientUpdate
from app.services import patient_service

router = APIRouter(prefix="/api/patients", tags=["patients"], dependencies=[Depends(get_current_admin)])


@router.post("", response_model=PatientOut, status_code=201)
def create_patient(payload: PatientCreate, conn: sqlite3.Connection = Depends(get_db)):
    return patient_service.create_patient(conn, payload)


@router.get("", response_model=list[PatientOut])
def list_patients(
    search: str = Query(default=""),
    city: str | None = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    conn: sqlite3.Connection = Depends(get_db),
):
    return patient_service.list_patients(conn, search, city, skip, limit)


@router.get("/{patient_id}", response_model=PatientOut)
def get_patient(patient_id: int, conn: sqlite3.Connection = Depends(get_db)):
    return patient_service.get_patient(conn, patient_id)


@router.get("/{patient_id}/appointments")
def patient_appointments(patient_id: int, conn: sqlite3.Connection = Depends(get_db)):
    return patient_service.patient_appointments(conn, patient_id)


@router.put("/{patient_id}", response_model=PatientOut)
def update_patient(
    patient_id: int, payload: PatientUpdate, conn: sqlite3.Connection = Depends(get_db)
):
    return patient_service.update_patient(conn, patient_id, payload)


@router.delete("/{patient_id}", status_code=204)
def delete_patient(patient_id: int, conn: sqlite3.Connection = Depends(get_db)):
    patient_service.delete_patient(conn, patient_id)
