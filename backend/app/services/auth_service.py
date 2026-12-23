"""Authentication service for admin/staff/doctor/patient roles."""
from __future__ import annotations

import re
import sqlite3
from datetime import timedelta

from fastapi import HTTPException, status

from app.core.config import settings
from app.core.security import create_access_token, verify_password
from app.schemas.auth import LoginRequest


def _token(
    payload: dict,
    role: str,
    full_name: str,
    user_id: int,
    username: str,
    remember_me: bool = False,
) -> dict:
    expires_delta = (
        timedelta(days=settings.REMEMBER_TOKEN_EXPIRE_DAYS) if remember_me else None
    )
    return {
        "access_token": create_access_token(payload, expires_delta),
        "token_type": "bearer",
        "role": role,
        "full_name": full_name,
        "user_id": user_id,
        "username": username,
    }


def _numeric_identifier(identifier: str, code_prefix: str, username_prefix: str | None = None) -> int | None:
    """Accept numeric IDs and readable forms such as ADM-0001 or doctor1."""
    value = identifier.strip()
    if value.isdigit():
        return int(value)

    code_match = re.fullmatch(rf"{re.escape(code_prefix)}[-_\s]?0*(\d+)", value, re.IGNORECASE)
    if code_match:
        return int(code_match.group(1))

    if username_prefix:
        username_match = re.fullmatch(rf"{re.escape(username_prefix)}0*(\d+)", value, re.IGNORECASE)
        if username_match:
            return int(username_match.group(1))
    return None


def _disabled_message() -> HTTPException:
    return HTTPException(status_code=403, detail="This account is disabled. Contact the hospital administrator.")


def authenticate(conn: sqlite3.Connection, credentials: LoginRequest) -> dict:
    role = (credentials.role or "admin").lower()
    identifier = credentials.username.strip()
    password = credentials.password
    remember_me = credentials.remember_me

    if role == "admin":
        admin_id = _numeric_identifier(identifier, "ADM")
        sql = """SELECT * FROM admins
                 WHERE (lower(username)=lower(?) OR lower(email)=lower(?)"""
        params: list[object] = [identifier, identifier]
        if admin_id is not None:
            sql += " OR admin_id=?"
            params.append(admin_id)
        sql += ") LIMIT 1"
        row = conn.execute(sql, params).fetchone()
        if row is None or not verify_password(password, row["password_hash"]):
            raise HTTPException(status_code=401, detail="Incorrect Admin ID or email, or password")
        if not row["is_active"]:
            raise _disabled_message()
        return _token(
            {"sub": row["username"], "role": "admin", "admin_id": row["admin_id"]},
            "admin", row["full_name"], row["admin_id"], row["username"], remember_me,
        )

    if role == "staff":
        staff_id = _numeric_identifier(identifier, "EMP")
        sql = """SELECT * FROM staff
                 WHERE (lower(username)=lower(?) OR lower(email)=lower(?)"""
        params = [identifier, identifier]
        if staff_id is not None:
            sql += " OR staff_id=?"
            params.append(staff_id)
        sql += ") LIMIT 1"
        row = conn.execute(sql, params).fetchone()
        if row is None or not verify_password(password, row["password_hash"]):
            raise HTTPException(status_code=401, detail="Incorrect Employee ID or email, or password")
        if not row["is_active"]:
            raise _disabled_message()
        return _token(
            {"sub": row["username"], "role": "staff", "staff_id": row["staff_id"]},
            "staff", row["full_name"], row["staff_id"], row["username"], remember_me,
        )

    if role == "doctor":
        doctor_id = _numeric_identifier(identifier, "DOC", "doctor")
        sql = """SELECT da.*, d.full_name, d.department_id, d.email, dep.name AS department_name
                 FROM doctor_accounts da
                 JOIN doctors d ON d.doctor_id = da.doctor_id
                 LEFT JOIN departments dep ON dep.department_id = d.department_id
                 WHERE (lower(da.username)=lower(?) OR lower(d.email)=lower(?)"""
        params = [identifier, identifier]
        if doctor_id is not None:
            sql += " OR da.doctor_id=?"
            params.append(doctor_id)
        sql += ") LIMIT 1"
        row = conn.execute(sql, params).fetchone()
        if row is None or not verify_password(password, row["password_hash"]):
            raise HTTPException(status_code=401, detail="Incorrect Doctor ID or email, or password")
        if not row["is_active"]:
            raise _disabled_message()
        return _token(
            {"sub": row["username"], "role": "doctor", "doctor_id": row["doctor_id"]},
            "doctor", row["full_name"], row["doctor_id"], row["username"], remember_me,
        )

    if role == "patient":
        # Patient login remains patient-code based so existing workflows are unchanged.
        row = conn.execute(
            """SELECT pa.*, p.full_name, p.phone, p.email
               FROM patient_accounts pa
               JOIN patients p ON p.patient_id = pa.patient_id
               WHERE upper(pa.patient_code)=upper(?)""",
            (identifier,),
        ).fetchone()
        if row is None or not verify_password(password, row["password_hash"]):
            raise HTTPException(status_code=401, detail="Incorrect Patient ID or password")
        if not row["is_active"]:
            raise _disabled_message()
        return _token(
            {"sub": row["patient_code"], "role": "patient", "patient_id": row["patient_id"]},
            "patient", row["full_name"], row["patient_id"], row["patient_code"], remember_me,
        )

    raise HTTPException(status_code=400, detail="Unsupported role")


def get_admin_by_username(conn: sqlite3.Connection, username: str) -> dict:
    row = conn.execute("SELECT * FROM admins WHERE username = ?", (username,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Admin not found")
    return dict(row)


def get_current_user(conn: sqlite3.Connection, token_payload: dict) -> dict:
    role = token_payload.get("role", "admin")
    if role == "admin":
        row = conn.execute("SELECT * FROM admins WHERE username=?", (token_payload.get("sub"),)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Admin not found")
        d = dict(row); d["id"] = d["admin_id"]; d["role"] = "admin"; return d
    if role == "staff":
        row = conn.execute("SELECT * FROM staff WHERE username=?", (token_payload.get("sub"),)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Staff not found")
        d = dict(row); d["id"] = d["staff_id"]; d["role"] = "staff"; return d
    if role == "doctor":
        row = conn.execute(
            """SELECT da.username, da.doctor_id as id, d.full_name, d.department_id, dep.name as department_name, d.email as email
               FROM doctor_accounts da JOIN doctors d ON d.doctor_id=da.doctor_id
               LEFT JOIN departments dep ON dep.department_id=d.department_id
               WHERE da.username=?""", (token_payload.get("sub"),)).fetchone()
        if not row:
            # doctors table may not have email
            row = conn.execute(
                """SELECT da.username, da.doctor_id as id, d.full_name, d.department_id, dep.name as department_name
                   FROM doctor_accounts da JOIN doctors d ON d.doctor_id=da.doctor_id
                   LEFT JOIN departments dep ON dep.department_id=d.department_id
                   WHERE da.username=?""", (token_payload.get("sub"),)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Doctor not found")
        d = dict(row); d["role"] = "doctor"; d.setdefault("email", ""); return d
    if role == "patient":
        row = conn.execute(
            """SELECT pa.patient_code as username, pa.patient_id as id, p.full_name, p.email, p.phone
               FROM patient_accounts pa JOIN patients p ON p.patient_id=pa.patient_id
               WHERE pa.patient_code=?""", (token_payload.get("sub"),)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Patient not found")
        d = dict(row); d["role"] = "patient"; return d
    raise HTTPException(status_code=401, detail="Invalid session")
