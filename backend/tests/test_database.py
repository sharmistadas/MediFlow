from app.database.connection import get_connection
from app.database.schema_check import check_schema
from app.database.seed_check import check_seed


def test_schema_has_all_tables_and_no_violations(client):
    with get_connection() as conn:
        result = check_schema(conn)
    assert result["missing_tables"] == []
    assert result["foreign_key_violations"] == 0
    assert result["integrity_ok"] is True


def test_seed_data_counts_and_fictional_labels(client):
    with get_connection() as conn:
        result = check_seed(conn)
    assert result["patients"] == 20
    assert result["doctors"] == 12
    assert result["departments"] == 14
    assert result["appointments"] == 30
    assert result["all_patients_are_demo"] is True
    assert result["fictional_doctors"] == result["doctors"]


def test_foreign_key_is_enforced(client):
    import sqlite3

    with get_connection() as conn:
        try:
            conn.execute(
                "INSERT INTO doctors (full_name, department_id) VALUES (?, ?)",
                ("Dr. Orphan Demo", 9999),
            )
        except sqlite3.IntegrityError:
            return
    raise AssertionError("Foreign key constraint was not enforced")


def test_parameterized_query_escaping(client):
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT COUNT(*) FROM patients WHERE full_name = ?", ("' OR 1=1 --",)
        ).fetchone()
    assert rows[0] == 0
