"""Doctor API."""
from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends, Query

from app.core.security import get_current_admin, require_roles
from app.database.connection import get_db
from app.schemas.doctor import DoctorCreate, DoctorOut, DoctorUpdate
from app.services import doctor_service

router = APIRouter(prefix="/api/doctors", tags=["doctors"])
_catalog_reader = Depends(require_roles("admin", "superadmin", "staff", "doctor"))


@router.post("", response_model=DoctorOut, status_code=201, dependencies=[Depends(get_current_admin)])
def create_doctor(payload: DoctorCreate, conn: sqlite3.Connection = Depends(get_db)):
    return doctor_service.create_doctor(conn, payload)


@router.get("", response_model=list[DoctorOut], dependencies=[_catalog_reader])
def list_doctors(
    search: str = Query(default=""),
    department_id: int | None = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    conn: sqlite3.Connection = Depends(get_db),
):
    return doctor_service.list_doctors(conn, search, department_id, skip, limit)


@router.get("/{doctor_id}", response_model=DoctorOut, dependencies=[_catalog_reader])
def get_doctor(doctor_id: int, conn: sqlite3.Connection = Depends(get_db)):
    return doctor_service.get_doctor(conn, doctor_id)


@router.put("/{doctor_id}", response_model=DoctorOut, dependencies=[Depends(get_current_admin)])
def update_doctor(
    doctor_id: int, payload: DoctorUpdate, conn: sqlite3.Connection = Depends(get_db)
):
    return doctor_service.update_doctor(conn, doctor_id, payload)


@router.delete("/{doctor_id}", status_code=204, dependencies=[Depends(get_current_admin)])
def delete_doctor(doctor_id: int, conn: sqlite3.Connection = Depends(get_db)):
    doctor_service.delete_doctor(conn, doctor_id)
