"""Department service with doctor counts."""
from __future__ import annotations

import sqlite3
from typing import Any

from fastapi import HTTPException

from app.schemas.department import DepartmentCreate, DepartmentUpdate


def list_departments(
    conn: sqlite3.Connection, search: str = "", skip: int = 0, limit: int = 100
) -> list[dict[str, Any]]:
    sql = """SELECT dep.*,
                    (SELECT COUNT(*) FROM doctors d WHERE d.department_id = dep.department_id) AS doctor_count
             FROM departments dep WHERE 1 = 1"""
    params: list[Any] = []
    if search:
        sql += " AND (dep.name LIKE ? OR dep.description LIKE ?)"
        term = f"%{search}%"
        params.extend([term, term])
    sql += " ORDER BY dep.department_id LIMIT ? OFFSET ?"
    params.extend([limit, skip])
    return [dict(r) for r in conn.execute(sql, params).fetchall()]


def get_department(conn: sqlite3.Connection, department_id: int) -> dict[str, Any]:
    row = conn.execute(
        """SELECT dep.*,
                  (SELECT COUNT(*) FROM doctors d WHERE d.department_id = dep.department_id) AS doctor_count
           FROM departments dep WHERE dep.department_id = ?""",
        (department_id,),
    ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Department not found")
    return dict(row)


def create_department(conn: sqlite3.Connection, data: DepartmentCreate) -> dict[str, Any]:
    try:
        cur = conn.execute(
            "INSERT INTO departments (name, description) VALUES (?, ?)",
            (data.name, data.description),
        )
    except sqlite3.IntegrityError as exc:
        raise HTTPException(status_code=409, detail="Department name already exists") from exc
    return get_department(conn, cur.lastrowid)


def update_department(
    conn: sqlite3.Connection, department_id: int, data: DepartmentUpdate
) -> dict[str, Any]:
    get_department(conn, department_id)
    payload = data.model_dump(exclude_none=True)
    if not payload:
        return get_department(conn, department_id)
    assignments = ", ".join(f"{key} = ?" for key in payload)
    try:
        conn.execute(
            f"UPDATE departments SET {assignments}, updated_at = datetime('now') WHERE department_id = ?",
            list(payload.values()) + [department_id],
        )
    except sqlite3.IntegrityError as exc:
        raise HTTPException(status_code=409, detail="Department name already exists") from exc
    return get_department(conn, department_id)


def delete_department(conn: sqlite3.Connection, department_id: int) -> None:
    get_department(conn, department_id)
    if conn.execute(
        "SELECT COUNT(*) FROM doctors WHERE department_id = ?", (department_id,)
    ).fetchone()[0]:
        raise HTTPException(status_code=409, detail="Department still has doctors")
    conn.execute("DELETE FROM departments WHERE department_id = ?", (department_id,))
