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


def _placeholder_email(phone: str) -> str:
    digits = "".join(ch for ch in (phone or "") if ch.isdigit()) or "patient"
    return f"patient.{digits}@mediflow.local"


def unique_generated_email(conn: sqlite3.Connection, phone: str) -> str:
    """Generate a unique placeholder email when the registration form omits email."""
    base = _placeholder_email(phone)
    candidate = base
    n = 1
    while conn.execute("SELECT 1 FROM patients WHERE email = ?", (candidate,)).fetchone():
        n += 1
        candidate = base.replace("@", f".{n}@")
    return candidate


def duplicate_patient_conflict(
    conn: sqlite3.Connection,
    phone: str,
    email: str,
    exclude_patient_id: int | None = None,
) -> str | None:
    """Return a clear 409 detail identifying the duplicate field, or None if unique.

    Checks the exact columns with UNIQUE constraints (`patients.phone`,
    `patients.email`) using normalised values so the UI can explain precisely
    which field must be changed without deleting or overwriting existing records.
    """
    phone = (phone or "").strip()
    email = (email or "").strip().lower()
    extra_sql = " AND patient_id != ?" if exclude_patient_id is not None else ""
    extra_params = [exclude_patient_id] if exclude_patient_id is not None else []

    phone_hit = None
    if phone:
        phone_hit = conn.execute(
            f"SELECT patient_id FROM patients WHERE phone = ?{extra_sql}", [phone, *extra_params]
        ).fetchone()
    email_hit = None
    if email:
        email_hit = conn.execute(
            f"SELECT patient_id FROM patients WHERE email = ?{extra_sql}", [email, *extra_params]
        ).fetchone()

    if phone_hit and email_hit:
        return "Phone number and email address are both already registered. Use a different phone and email."
    if phone_hit:
        return "Phone number is already registered. Use a different phone number."
    if email_hit:
        return "Email address is already registered. Use a different email or leave it blank."
    return None


def integrity_conflict_detail(exc: sqlite3.IntegrityError) -> str:
    """Safe fallback message if an INSERT/UPDATE still hits a UNIQUE constraint."""
    text = str(exc).lower()
    if "patients.phone" in text:
        return "Phone number is already registered. Use a different phone number."
    if "patients.email" in text:
        return "Email address is already registered. Use a different email or leave it blank."
    return "Phone or email is already registered. Use unique values."


def create_patient(conn: sqlite3.Connection, data: PatientCreate) -> dict[str, Any]:
    payload = data.model_dump(exclude_none=True)
    registration = payload.pop("registration_date", None) or date.today().isoformat()
    phone = (payload.get("phone") or "").strip()
    email = (payload.get("email") or "").strip().lower()
    if not email:
        # Generate a unique placeholder when email is not provided (schema requires a value).
        email = unique_generated_email(conn, phone)
    conflict = duplicate_patient_conflict(conn, phone, email)
    if conflict:
        raise HTTPException(status_code=409, detail=conflict)
    payload["phone"] = phone
    payload["email"] = email
    columns = list(payload.keys()) + ["registration_date"]
    values = list(payload.values()) + [registration]
    placeholders = ", ".join("?" for _ in columns)
    try:
        cur = conn.execute(
            f"INSERT INTO patients ({', '.join(columns)}) VALUES ({placeholders})", values
        )
    except sqlite3.IntegrityError as exc:
        raise HTTPException(status_code=409, detail=integrity_conflict_detail(exc)) from exc
    return get_patient(conn, cur.lastrowid)


def update_patient(conn: sqlite3.Connection, patient_id: int, data: PatientUpdate) -> dict[str, Any]:
    existing = get_patient(conn, patient_id)
    payload = {k: v for k, v in data.model_dump(exclude_none=True).items() if k in UPDATABLE}
    if not payload:
        return existing
    phone = (payload.get("phone") if "phone" in payload else existing["phone"]).strip()
    email = (payload.get("email") if "email" in payload else existing["email"]).strip().lower()
    if "email" in payload and not email:
        email = unique_generated_email(conn, phone)
    payload["phone"] = phone
    payload["email"] = email
    conflict = duplicate_patient_conflict(conn, phone, email, exclude_patient_id=patient_id)
    if conflict:
        raise HTTPException(status_code=409, detail=conflict)
    assignments = ", ".join(f"{key} = ?" for key in payload)
    params = list(payload.values()) + [patient_id]
    try:
        conn.execute(
            f"UPDATE patients SET {assignments}, updated_at = datetime('now') WHERE patient_id = ?",
            params,
        )
    except sqlite3.IntegrityError as exc:
        raise HTTPException(status_code=409, detail=integrity_conflict_detail(exc)) from exc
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
