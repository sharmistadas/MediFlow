"""Doctor CRUD and filtering - parameterized SQL only."""
from __future__ import annotations

import sqlite3
from typing import Any

from fastapi import HTTPException

from app.schemas.doctor import DoctorCreate, DoctorUpdate

UPDATABLE = {
    "full_name", "department_id", "qualification", "experience_years",
    "contact", "availability_status", "is_demo", "source_reference",
}


def list_doctors(
    conn: sqlite3.Connection,
    search: str = "",
    department_id: int | None = None,
    skip: int = 0,
    limit: int = 100,
) -> list[dict[str, Any]]:
    sql = """SELECT d.*, dep.name AS department_name
             FROM doctors d LEFT JOIN departments dep ON dep.department_id = d.department_id
             WHERE 1 = 1"""
    params: list[Any] = []
    if search:
        sql += " AND (d.full_name LIKE ? OR d.qualification LIKE ?)"
        term = f"%{search}%"
        params.extend([term, term])
    if department_id is not None:
        sql += " AND d.department_id = ?"
        params.append(department_id)
    sql += " ORDER BY d.doctor_id LIMIT ? OFFSET ?"
    params.extend([limit, skip])
    return [dict(r) for r in conn.execute(sql, params).fetchall()]


def get_doctor(conn: sqlite3.Connection, doctor_id: int) -> dict[str, Any]:
    row = conn.execute(
        """SELECT d.*, dep.name AS department_name
           FROM doctors d LEFT JOIN departments dep ON dep.department_id = d.department_id
           WHERE d.doctor_id = ?""",
        (doctor_id,),
    ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Doctor not found")
    return dict(row)


def create_doctor(conn: sqlite3.Connection, data: DoctorCreate) -> dict[str, Any]:
    payload = data.model_dump(exclude_none=True)
    payload["is_demo"] = int(payload.get("is_demo", True))
    columns = list(payload.keys())
    placeholders = ", ".join("?" for _ in columns)
    if not conn.execute(
        "SELECT 1 FROM departments WHERE department_id = ?", (payload["department_id"],)
    ).fetchone():
        raise HTTPException(status_code=404, detail="Department not found")
    cur = conn.execute(
        f"INSERT INTO doctors ({', '.join(columns)}) VALUES ({placeholders})",
        list(payload.values()),
    )
    return get_doctor(conn, cur.lastrowid)


def update_doctor(conn: sqlite3.Connection, doctor_id: int, data: DoctorUpdate) -> dict[str, Any]:
    get_doctor(conn, doctor_id)
    payload = {k: v for k, v in data.model_dump(exclude_none=True).items() if k in UPDATABLE}
    if "is_demo" in payload:
        payload["is_demo"] = int(payload["is_demo"])
    if not payload:
        return get_doctor(conn, doctor_id)
    assignments = ", ".join(f"{key} = ?" for key in payload)
    conn.execute(
        f"UPDATE doctors SET {assignments}, updated_at = datetime('now') WHERE doctor_id = ?",
        list(payload.values()) + [doctor_id],
    )
    return get_doctor(conn, doctor_id)


def delete_doctor(conn: sqlite3.Connection, doctor_id: int) -> None:
    get_doctor(conn, doctor_id)
    if conn.execute(
        "SELECT COUNT(*) FROM appointments WHERE doctor_id = ?", (doctor_id,)
    ).fetchone()[0]:
        raise HTTPException(
            status_code=409,
            detail="Doctor has appointments. Cancel or delete them before removing this doctor.",
        )
    conn.execute("DELETE FROM doctors WHERE doctor_id = ?", (doctor_id,))


def doctors_by_department(conn: sqlite3.Connection, department_id: int) -> list[dict[str, Any]]:
    return list_doctors(conn, department_id=department_id, limit=500)
