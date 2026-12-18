"""Patient CRUD - every statement is parameterized SQL."""
from __future__ import annotations

import sqlite3
from datetime import date
from typing import Any

from fastapi import HTTPException, status

from app.schemas.patient import PatientCreate, PatientUpdate

UPDATABLE = {"full_name", "age", "gender", "phone", "email", "address", "city"}


def list_patients(
    conn: sqlite3.Connection,
    search: str = "",
    city: str | None = None,
    skip: int = 0,
    limit: int = 100,
) -> list[dict[str, Any]]:
    sql = "SELECT * FROM patients WHERE 1 = 1"
    params: list[Any] = []
    if search:
        sql += " AND (full_name LIKE ? OR phone LIKE ? OR email LIKE ?)"
        term = f"%{search}%"
        params.extend([term, term, term])
    if city:
        sql += " AND city = ?"
        params.append(city)
    sql += " ORDER BY patient_id DESC LIMIT ? OFFSET ?"
    params.extend([limit, skip])
    return [dict(r) for r in conn.execute(sql, params).fetchall()]


def get_patient(conn: sqlite3.Connection, patient_id: int) -> dict[str, Any]:
    row = conn.execute("SELECT * FROM patients WHERE patient_id = ?", (patient_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Patient not found")
    return dict(row)


def create_patient(conn: sqlite3.Connection, data: PatientCreate) -> dict[str, Any]:
    payload = data.model_dump(exclude_none=True)
    registration = payload.pop("registration_date", None) or date.today().isoformat()
    columns = list(payload.keys()) + ["registration_date"]
    values = list(payload.values()) + [registration]
    placeholders = ", ".join("?" for _ in columns)
    try:
        cur = conn.execute(
            f"INSERT INTO patients ({', '.join(columns)}) VALUES ({placeholders})", values
        )
    except sqlite3.IntegrityError as exc:
        raise HTTPException(status_code=409, detail="Phone or email already registered") from exc
    return get_patient(conn, cur.lastrowid)


def update_patient(conn: sqlite3.Connection, patient_id: int, data: PatientUpdate) -> dict[str, Any]:
    get_patient(conn, patient_id)
    payload = {k: v for k, v in data.model_dump(exclude_none=True).items() if k in UPDATABLE}
    if not payload:
        return get_patient(conn, patient_id)
    assignments = ", ".join(f"{key} = ?" for key in payload)
    params = list(payload.values()) + [patient_id]
    try:
        conn.execute(
            f"UPDATE patients SET {assignments}, updated_at = datetime('now') WHERE patient_id = ?",
            params,
        )
    except sqlite3.IntegrityError as exc:
        raise HTTPException(status_code=409, detail="Phone or email already registered") from exc
    return get_patient(conn, patient_id)


def delete_patient(conn: sqlite3.Connection, patient_id: int) -> None:
    get_patient(conn, patient_id)
    # Related appointments are removed by ON DELETE CASCADE in one transaction.
    with conn:
        conn.execute("DELETE FROM patients WHERE patient_id = ?", (patient_id,))


def patient_appointments(conn: sqlite3.Connection, patient_id: int) -> list[dict[str, Any]]:
    get_patient(conn, patient_id)
    rows = conn.execute(
        """SELECT a.appointment_id, a.appointment_date, a.appointment_time, a.status,
                  d.full_name AS doctor_name, dep.name AS department_name
           FROM appointments a
           JOIN doctors d ON d.doctor_id = a.doctor_id
           JOIN departments dep ON dep.department_id = a.department_id
           WHERE a.patient_id = ?
           ORDER BY a.appointment_date DESC""",
        (patient_id,),
    ).fetchall()
    return [dict(r) for r in rows]


def count_patients(conn: sqlite3.Connection) -> int:
    return int(conn.execute("SELECT COUNT(*) FROM patients").fetchone()[0])
