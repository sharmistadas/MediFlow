"""Verify that seed data is present and clearly labelled as fictional."""
from __future__ import annotations

import sqlite3


def check_seed(conn: sqlite3.Connection) -> dict[str, int | bool]:
    def count(sql: str) -> int:
        return int(conn.execute(sql).fetchone()[0])

    result = {
        "patients": count("SELECT COUNT(*) FROM patients"),
        "doctors": count("SELECT COUNT(*) FROM doctors"),
        "departments": count("SELECT COUNT(*) FROM departments"),
        "appointments": count("SELECT COUNT(*) FROM appointments"),
        "documents": count("SELECT COUNT(*) FROM documents"),
        "fictional_doctors": count("SELECT COUNT(*) FROM doctors WHERE is_demo = 1"),
        "all_patients_are_demo": count(
            "SELECT COUNT(*) FROM patients WHERE full_name LIKE 'Demo Patient %'"
        ) == count("SELECT COUNT(*) FROM patients"),
    }
    return result
