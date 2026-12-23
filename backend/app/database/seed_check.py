"""Verify that seed data is present and marked as synthetic."""
from __future__ import annotations

import sqlite3


def check_seed(conn: sqlite3.Connection) -> dict[str, int | bool]:
    def count(sql: str, params: tuple = ()) -> int:
        return int(conn.execute(sql, params).fetchone()[0])

    patients = count("SELECT COUNT(*) FROM patients")
    doctors = count("SELECT COUNT(*) FROM doctors")
    result = {
        "patients": patients,
        "doctors": doctors,
        "departments": count("SELECT COUNT(*) FROM departments"),
        "appointments": count("SELECT COUNT(*) FROM appointments"),
        "documents": count("SELECT COUNT(*) FROM documents"),
        "synthetic_doctors": count("SELECT COUNT(*) FROM doctors WHERE is_demo = 1"),
        "all_doctors_synthetic": count("SELECT COUNT(*) FROM doctors WHERE is_demo = 1") == doctors and doctors > 0,
        "has_seed_data": patients > 0 and doctors > 0,
    }
    return result
