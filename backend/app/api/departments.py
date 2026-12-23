"""Department API (read-only for admins; full CRUD exposed for management)."""
from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends, Query

from app.core.security import get_current_admin, require_roles
from app.database.connection import get_db
from app.schemas.department import DepartmentCreate, DepartmentOut, DepartmentUpdate
from app.services import department_service, doctor_service

router = APIRouter(prefix="/api/departments", tags=["departments"])
_catalog_reader = Depends(require_roles("admin", "superadmin", "staff", "doctor"))


@router.get("", response_model=list[DepartmentOut], dependencies=[_catalog_reader])
def list_departments(
    search: str = Query(default=""),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    conn: sqlite3.Connection = Depends(get_db),
):
    return department_service.list_departments(conn, search, skip, limit)


@router.post("", response_model=DepartmentOut, status_code=201, dependencies=[Depends(get_current_admin)])
def create_department(payload: DepartmentCreate, conn: sqlite3.Connection = Depends(get_db)):
    return department_service.create_department(conn, payload)


@router.get("/{department_id}", response_model=DepartmentOut, dependencies=[_catalog_reader])
def get_department(department_id: int, conn: sqlite3.Connection = Depends(get_db)):
    return department_service.get_department(conn, department_id)


@router.get("/{department_id}/doctors", response_model=list[dict], dependencies=[_catalog_reader])
def department_doctors(department_id: int, conn: sqlite3.Connection = Depends(get_db)):
    department_service.get_department(conn, department_id)
    return doctor_service.doctors_by_department(conn, department_id)


@router.put("/{department_id}", response_model=DepartmentOut, dependencies=[Depends(get_current_admin)])
def update_department(
    department_id: int, payload: DepartmentUpdate, conn: sqlite3.Connection = Depends(get_db)
):
    return department_service.update_department(conn, department_id, payload)


@router.delete("/{department_id}", status_code=204, dependencies=[Depends(get_current_admin)])
def delete_department(department_id: int, conn: sqlite3.Connection = Depends(get_db)):
    department_service.delete_department(conn, department_id)
