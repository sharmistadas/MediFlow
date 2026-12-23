"""End-to-end portal audit regressions: availability, emergencies, appointments, UI contracts."""
from __future__ import annotations

import re
from pathlib import Path

import pytest

FRONTEND = Path(__file__).resolve().parents[2] / "frontend" / "src"


def _login(client, username: str, password: str, role: str) -> dict[str, str]:
    response = client.post(
        "/api/auth/login",
        json={"username": username, "password": password, "role": role},
    )
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


@pytest.fixture()
def doctor_headers(client):
    return _login(client, "DOC-0001", "doctor123", "doctor")


@pytest.fixture()
def staff_headers(client):
    return _login(client, "EMP-0001", "staff123", "staff")


@pytest.fixture()
def patient_headers(client):
    return _login(client, "PAT-0001", "patient123", "patient")


def test_doctor_availability_respects_form_string_false(client, doctor_headers):
    """DoctorDashboard sends HTML select values '1'/'0'; '0' must save as unavailable."""
    body = {
        "day_of_week": "Monday",
        "start_time": "10:00",
        "end_time": "11:00",
        "slot_minutes": 30,
        "is_available": "0",
    }
    response = client.post("/api/portal/availability", headers=doctor_headers, json=body)
    assert response.status_code == 201, response.text
    assert response.json()["is_available"] == 0
    aid = response.json()["availability_id"]

    listed = client.get("/api/portal/availability", headers=doctor_headers).json()
    assert next(a for a in listed if a["availability_id"] == aid)["is_available"] == 0
    assert client.delete(f"/api/portal/availability/{aid}", headers=doctor_headers).status_code == 204

    available = client.post("/api/portal/availability", headers=doctor_headers, json={**body, "is_available": "1"})
    assert available.status_code == 201
    assert available.json()["is_available"] == 1


def test_emergency_status_update_preserves_existing_details(client, patient_headers, staff_headers):
    created = client.post(
        "/api/portal/emergencies",
        headers=patient_headers,
        json={"details": "Chest pain, front desk notified"},
    )
    assert created.status_code == 201, created.text
    eid = created.json()["emergency_id"]

    updated = client.patch(
        f"/api/portal/emergencies/{eid}",
        headers=staff_headers,
        json={"status": "Assigned", "details": ""},
    )
    assert updated.status_code == 200, updated.text
    assert updated.json()["status"] == "Assigned"
    assert updated.json()["details"] == "Chest pain, front desk notified"


def test_doctor_default_patient_list_includes_names_without_letter_a(client, auth_headers, staff_headers, doctor_headers):
    created = client.post(
        "/api/portal/staff/patients",
        headers=staff_headers,
        json={
            "full_name": "Zz Unique Person",
            "age": 29,
            "gender": "Male",
            "phone": "91999984444",
            "email": "zz.unique@example.com",
        },
    )
    assert created.status_code == 201, created.text
    patient_id = created.json()["patient_id"]
    departments = client.get("/api/departments", headers=auth_headers).json()
    booked = client.post(
        "/api/appointments",
        headers=auth_headers,
        json={
            "patient_id": patient_id,
            "doctor_id": 1,
            "department_id": departments[0]["department_id"],
            "appointment_date": "2031-06-15",
            "appointment_time": "12:45",
            "reason": "Doctor patient list audit",
        },
    )
    assert booked.status_code == 201, booked.text
    rows = client.get("/api/portal/doctor/patients", headers=doctor_headers).json()
    assert any(p["patient_id"] == patient_id for p in rows)


def test_appointment_booking_status_update_and_stats_consistency(client, auth_headers):
    patients = client.get("/api/patients", headers=auth_headers).json()
    doctors = client.get("/api/doctors", headers=auth_headers).json()
    departments = client.get("/api/departments", headers=auth_headers).json()
    booked = client.post(
        "/api/appointments",
        headers=auth_headers,
        json={
            "patient_id": patients[0]["patient_id"],
            "doctor_id": doctors[0]["doctor_id"],
            "department_id": departments[0]["department_id"],
            "appointment_date": "2031-05-19",
            "appointment_time": "15:30",
            "reason": "Audit status update",
        },
    )
    assert booked.status_code == 201, booked.text
    aid = booked.json()["appointment_id"]

    updated = client.put(
        f"/api/appointments/{aid}",
        headers=auth_headers,
        json={"status": "completed"},
    )
    assert updated.status_code == 200, updated.text
    assert updated.json()["status"] == "completed"

    stats = client.get("/api/dashboard/stats", headers=auth_headers).json()
    admin_stats = client.get("/api/portal/admin/stats", headers=auth_headers).json()
    assert stats["total_appointments"] == (
        stats["pending_appointments"]
        + stats["confirmed_appointments"]
        + stats["completed_appointments"]
        + stats["cancelled_appointments"]
    )
    assert stats["confirmed_appointments"] >= 1
    assert stats["completed_appointments"] >= 1
    assert admin_stats["total_appointments"] == stats["total_appointments"]
    assert admin_stats["total_patients"] == stats["total_patients"]
    assert admin_stats["total_doctors"] == stats["total_doctors"]
    assert admin_stats["total_departments"] == stats["total_departments"]


def test_admin_staff_creation_and_management(client, auth_headers):
    created = client.post(
        "/api/portal/admin/staff",
        headers=auth_headers,
        json={
            "username": "audit_receptionist",
            "full_name": "Audit Receptionist",
            "email": "audit.receptionist@mediflow.local",
            "password": "reception123",
            "role": "receptionist",
        },
    )
    assert created.status_code == 201, created.text
    assert created.json()["role"] == "receptionist"
    assert created.json()["is_active"] == 1

    staff = client.get("/api/portal/admin/staff", headers=auth_headers).json()
    assert any(s["username"] == "audit_receptionist" for s in staff)
    assert _login(client, "audit_receptionist", "reception123", "staff")["Authorization"]
    assert client.post(
        "/api/portal/admin/staff",
        headers=auth_headers,
        json={"username": "audit_receptionist", "full_name": "Duplicate", "password": "reception123"},
    ).status_code == 409


# -------------------- static frontend integration contracts --------------------

def test_every_sidebar_link_has_a_route():
    sidebar = (FRONTEND / "components" / "Sidebar.jsx").read_text(encoding="utf-8")
    app = (FRONTEND / "App.jsx").read_text(encoding="utf-8")
    targets = set(re.findall(r"to:\s*'([^']+)'", sidebar))
    routes = set(re.findall(r'path="([^"]+)"', app))
    assert targets, "No sidebar links discovered"
    assert targets <= routes, f"Sidebar links without routes: {targets - routes}"


def test_modal_footer_save_buttons_use_form_attribute():
    for name in ("Patients.jsx", "Doctors.jsx", "Departments.jsx"):
        source = (FRONTEND / "pages" / name).read_text(encoding="utf-8")
        assert re.search(r'type="submit"\s+form="[^"]+-form"', source), f"{name}: footer submit must reference form id"
        assert not re.search(r'<button[^>]*onClick=\{save\}', source), f"{name}: save must be triggered via form submit"


def test_doctors_open_edit_handles_null_experience():
    source = (FRONTEND / "pages" / "Doctors.jsx").read_text(encoding="utf-8")
    assert "row.experience_years == null" in source


def test_portal_dashboards_guard_possible_null_lists():
    for name in ("AdminPortal.jsx", "StaffDashboard.jsx", "DoctorDashboard.jsx", "PatientDashboard.jsx"):
        source = (FRONTEND / "pages" / name).read_text(encoding="utf-8")
        assert "|| []" in source, f"{name}: expected normalized list fallbacks"


def test_rate_limit_429_keeps_cors_headers(client):
    """429 must carry CORS headers so browsers show the message, not 'Network Error'."""
    import time
    from collections import deque

    from app.core.config import settings
    from app.main import _hits

    original = settings.RATE_LIMIT_PER_MINUTE
    settings.RATE_LIMIT_PER_MINUTE = 3
    _hits.clear()
    try:
        for _ in range(3):
            assert client.get("/api/health", headers={"Origin": "http://localhost:5173"}).status_code == 200
        limited = client.get("/api/health", headers={"Origin": "http://localhost:5173"})
        assert limited.status_code == 429
        assert limited.headers.get("access-control-allow-origin") == "http://localhost:5173"
        assert "Too many requests" in limited.json()["detail"]
    finally:
        settings.RATE_LIMIT_PER_MINUTE = original
        _hits.clear()
