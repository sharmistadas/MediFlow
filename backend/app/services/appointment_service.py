"""Appointment booking with SQL transactions and slot-conflict protection."""
from __future__ import annotations

import sqlite3
from datetime import date
from typing import Any

from fastapi import HTTPException

from app.core.logging import get_logger
from app.schemas.appointment import AppointmentCreate, AppointmentUpdate

logger = get_logger("mediflow.appointments")
UPDATABLE = {
    "patient_id", "doctor_id", "department_id", "appointment_date",
    "appointment_time", "reason", "status",
}


def _validate_date(value: str) -> None:
    try:
        date.fromisoformat(value)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail="appointment_date must be YYYY-MM-DD") from exc


def _joined_appointment(conn: sqlite3.Connection, appointment_id: int) -> dict[str, Any]:
    row = conn.execute(
        """SELECT a.*, p.full_name AS patient_name, d.full_name AS doctor_name,
                  dep.name AS department_name
           FROM appointments a
           JOIN patients p ON p.patient_id = a.patient_id
           JOIN doctors d ON d.doctor_id = a.doctor_id
           JOIN departments dep ON dep.department_id = a.department_id
           WHERE a.appointment_id = ?""",
        (appointment_id,),
    ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Appointment not found")
    return dict(row)


def list_appointments(
    conn: sqlite3.Connection,
    search: str = "",
    status: str | None = None,
    appointment_date: str | None = None,
    skip: int = 0,
    limit: int = 100,
) -> list[dict[str, Any]]:
    sql = """SELECT a.*, p.full_name AS patient_name, d.full_name AS doctor_name,
                    dep.name AS department_name
             FROM appointments a
             JOIN patients p ON p.patient_id = a.patient_id
             JOIN doctors d ON d.doctor_id = a.doctor_id
             JOIN departments dep ON dep.department_id = a.department_id
             WHERE 1 = 1"""
    params: list[Any] = []
    if search:
        sql += " AND (p.full_name LIKE ? OR d.full_name LIKE ? OR a.reason LIKE ?)"
        term = f"%{search}%"
        params.extend([term, term, term])
    if status:
        sql += " AND a.status = ?"
        params.append(status)
    if appointment_date:
        sql += " AND a.appointment_date = ?"
        params.append(appointment_date)
    sql += " ORDER BY a.appointment_date DESC, a.appointment_time DESC LIMIT ? OFFSET ?"
    params.extend([limit, skip])
    return [dict(r) for r in conn.execute(sql, params).fetchall()]


def get_appointment(conn: sqlite3.Connection, appointment_id: int) -> dict[str, Any]:
    return _joined_appointment(conn, appointment_id)


def create_appointment(conn: sqlite3.Connection, data: AppointmentCreate) -> dict[str, Any]:
    payload = data.model_dump()
    _validate_date(payload["appointment_date"])
    # BEGIN IMMEDIATE locks writers so the uniqueness check cannot race.
    conn.execute("BEGIN IMMEDIATE")
    try:
        for table, column, value in (
            ("patients", "patient_id", payload["patient_id"]),
            ("doctors", "doctor_id", payload["doctor_id"]),
            ("departments", "department_id", payload["department_id"]),
        ):
            if not conn.execute(f"SELECT 1 FROM {table} WHERE {column} = ?", (value,)).fetchone():
                raise HTTPException(status_code=404, detail=f"{table[:-1].capitalize()} not found")

        conflict = conn.execute(
            """SELECT COUNT(*) FROM appointments
               WHERE doctor_id = ? AND appointment_date = ? AND appointment_time = ?
                 AND status IN ('pending', 'confirmed')""",
            (payload["doctor_id"], payload["appointment_date"], payload["appointment_time"]),
        ).fetchone()[0]
        if conflict:
            raise HTTPException(status_code=409, detail="Doctor already has an appointment at this slot")

        columns = list(payload.keys())
        placeholders = ", ".join("?" for _ in columns)
        cur = conn.execute(
            f"INSERT INTO appointments ({', '.join(columns)}) VALUES ({placeholders})",
            list(payload.values()),
        )
        appointment_id = cur.lastrowid
    except sqlite3.IntegrityError as exc:
        raise HTTPException(status_code=409, detail="Duplicate appointment slot") from exc
    conn.commit()
    result = _joined_appointment(conn, appointment_id)
    logger.info("Booked fictional appointment #%s", appointment_id)
    return result


def update_appointment(
    conn: sqlite3.Connection, appointment_id: int, data: AppointmentUpdate
) -> dict[str, Any]:
    existing = get_appointment(conn, appointment_id)
    payload = {k: v for k, v in data.model_dump(exclude_none=True).items() if k in UPDATABLE}
    if not payload:
        return existing
    if "appointment_date" in payload:
        _validate_date(payload["appointment_date"])
    new_doctor = payload.get("doctor_id", existing["doctor_id"])
    new_date = payload.get("appointment_date", existing["appointment_date"])
    new_time = payload.get("appointment_time", existing["appointment_time"])
    conn.execute("BEGIN IMMEDIATE")
    try:
        conflict = conn.execute(
            """SELECT COUNT(*) FROM appointments
               WHERE doctor_id = ? AND appointment_date = ? AND appointment_time = ?
                 AND status IN ('pending', 'confirmed') AND appointment_id != ?""",
            (new_doctor, new_date, new_time, appointment_id),
        ).fetchone()[0]
        if conflict:
            raise HTTPException(status_code=409, detail="Doctor already has an appointment at this slot")
        assignments = ", ".join(f"{key} = ?" for key in payload)
        conn.execute(
            f"UPDATE appointments SET {assignments}, updated_at = datetime('now') WHERE appointment_id = ?",
            list(payload.values()) + [appointment_id],
        )
    except sqlite3.IntegrityError as exc:
        raise HTTPException(status_code=409, detail="Duplicate appointment slot") from exc
    conn.commit()
    return get_appointment(conn, appointment_id)


def delete_appointment(conn: sqlite3.Connection, appointment_id: int) -> None:
    get_appointment(conn, appointment_id)
    conn.execute("DELETE FROM appointments WHERE appointment_id = ?", (appointment_id,))


def dashboard_appointment_rows(conn: sqlite3.Connection) -> list[dict[str, Any]]:
    return [dict(r) for r in conn.execute(
        """SELECT a.appointment_id, a.appointment_date, a.appointment_time, a.status,
                  p.full_name AS patient_name, d.full_name AS doctor_name
           FROM appointments a
           JOIN patients p ON p.patient_id = a.patient_id
           JOIN doctors d ON d.doctor_id = a.doctor_id
           ORDER BY a.appointment_id DESC LIMIT 5"""
    ).fetchall()]
