"""Regression tests for MediFlow dashboard bugs (registration, resets, notifications, RBAC)."""
from __future__ import annotations

import pytest


def _login(client, username: str, password: str, role: str) -> dict[str, str]:
    response = client.post(
        "/api/auth/login",
        json={"username": username, "password": password, "role": role},
    )
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


@pytest.fixture()
def staff_headers(client):
    return _login(client, "EMP-0001", "staff123", "staff")


@pytest.fixture()
def doctor_headers(client):
    return _login(client, "DOC-0001", "doctor123", "doctor")


@pytest.fixture()
def patient_headers(client):
    return _login(client, "PAT-0001", "patient123", "patient")


# -------------------- Issue 1: patient registration duplicates --------------------

def _registration(full_name="Test Unique Patient", phone="91999990001", email="", **extra):
    return {
        "full_name": full_name,
        "age": 34,
        "gender": "Female",
        "phone": phone,
        "email": email,
        "city": "Bhubaneswar",
        **extra,
    }


def test_duplicate_phone_registration_identifies_phone(client, staff_headers):
    patients = client.get("/api/portal/staff/patients", headers=staff_headers).json()
    existing = patients[0]
    response = client.post(
        "/api/portal/staff/patients",
        headers=staff_headers,
        json=_registration(phone=existing["phone"], email="brand.new.address@example.com"),
    )
    assert response.status_code == 409
    assert "phone number is already registered" in response.json()["detail"].lower()
    assert "email" not in response.json()["detail"].lower()


def test_duplicate_email_registration_identifies_email(client, staff_headers):
    patients = client.get("/api/portal/staff/patients", headers=staff_headers).json()
    existing = patients[0]
    response = client.post(
        "/api/portal/staff/patients",
        headers=staff_headers,
        json=_registration(phone="91999991111", email=existing["email"]),
    )
    assert response.status_code == 409
    assert "email address is already registered" in response.json()["detail"].lower()
    assert "phone number" not in response.json()["detail"].lower()


def test_duplicate_phone_and_email_identifies_both(client, staff_headers):
    existing = client.get("/api/portal/staff/patients", headers=staff_headers).json()[0]
    response = client.post(
        "/api/portal/staff/patients",
        headers=staff_headers,
        json=_registration(phone=existing["phone"], email=existing["email"]),
    )
    assert response.status_code == 409
    assert "phone" in response.json()["detail"].lower()
    assert "email" in response.json()["detail"].lower()


def test_unique_patient_registration_blank_email_succeeds_and_can_login(client, staff_headers):
    response = client.post(
        "/api/portal/staff/patients",
        headers=staff_headers,
        json=_registration(full_name="Fresh Registration", phone="91999992222", email=""),
    )
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["patient_code"].startswith("PAT-")
    assert body["email"].endswith("@mediflow.local")
    assert body["temporary_password"] == "patient123"

    login = client.post(
        "/api/auth/login",
        json={"username": body["patient_code"], "password": "patient123", "role": "patient"},
    )
    assert login.status_code == 200
    dashboard = client.get("/api/portal/patient/dashboard", headers={"Authorization": f"Bearer {login.json()['access_token']}"})
    assert dashboard.status_code == 200
    assert dashboard.json()["profile"]["patient_code"] == body["patient_code"]


def test_unique_patient_registration_with_email_succeeds(client, staff_headers):
    response = client.post(
        "/api/portal/staff/patients",
        headers=staff_headers,
        json=_registration(full_name="Another New Patient", phone="91999993333", email="another.new@example.com"),
    )
    assert response.status_code == 201, response.text
    assert response.json()["email"] == "another.new@example.com"


def test_admin_patient_create_duplicate_identifies_field(client, auth_headers):
    existing = client.get("/api/patients", headers=auth_headers).json()[0]
    response = client.post(
        "/api/patients",
        headers=auth_headers,
        json=_registration(phone=existing["phone"], email="fresh.email@example.com"),
    )
    assert response.status_code == 409
    assert "phone number is already registered" in response.json()["detail"].lower()


# -------------------- Issue 2: staff account creation + payment recording --------------------

def test_admin_staff_account_creation_and_duplicate(client, auth_headers):
    created = client.post(
        "/api/portal/admin/staff",
        headers=auth_headers,
        json={
            "username": "regression_staff_01",
            "full_name": "Regression Staff",
            "email": "regression.staff@mediflow.local",
            "phone": "9000009999",
            "password": "staff12345",
            "role": "staff",
        },
    )
    assert created.status_code == 201, created.text
    assert created.json()["username"] == "regression_staff_01"
    assert client.post(
        "/api/auth/login",
        json={"username": "regression_staff_01", "password": "staff12345", "role": "staff"},
    ).status_code == 200

    duplicate = client.post(
        "/api/portal/admin/staff",
        headers=auth_headers,
        json={"username": "regression_staff_01", "full_name": "Duplicate", "password": "staff12345"},
    )
    assert duplicate.status_code == 409
    assert "username already exists" in duplicate.json()["detail"].lower()


def test_admin_payment_recording(client, auth_headers):
    patient_id = client.get("/api/patients", headers=auth_headers).json()[0]["patient_id"]
    response = client.post(
        "/api/portal/admin/payments",
        headers=auth_headers,
        json={
            "patient_id": patient_id,
            "category": "Registration",
            "amount": 250.0,
            "status": "Completed",
            "payment_method": "UPI",
            "notes": "Regression test payment",
        },
    )
    assert response.status_code == 201, response.text
    assert response.json()["amount"] == 250.0
    assert response.json()["status"] == "Completed"


# -------------------- Issue 4: patient dashboard, emergency, isolation --------------------

def test_patient_dashboard_contains_own_data_only(client, patient_headers):
    data = client.get("/api/portal/patient/dashboard", headers=patient_headers).json()
    assert data["profile"]["patient_code"] == "PAT-0001"
    for key in ("appointments", "upcoming_appointments", "scans", "reports", "notifications", "emergencies", "consultations"):
        assert isinstance(data[key], list)


def test_patient_emergency_saved_and_visible_to_staff_admin(client, patient_headers, staff_headers, auth_headers):
    created = client.post(
        "/api/portal/emergencies",
        headers=patient_headers,
        json={"details": "Regression emergency request from PAT-0001"},
    )
    assert created.status_code == 201, created.text
    eid = created.json()["emergency_id"]
    assert created.json()["patient_id"] == 1
    assert created.json()["requested_by_role"] == "patient"
    assert created.json()["status"] == "Requested"

    patient_view = client.get("/api/portal/emergencies", headers=patient_headers).json()
    assert any(e["emergency_id"] == eid for e in patient_view)
    staff_view = client.get("/api/portal/emergencies", headers=staff_headers).json()
    assert any(e["emergency_id"] == eid for e in staff_view)
    admin_view = client.get("/api/portal/emergencies", headers=auth_headers).json()
    assert any(e["emergency_id"] == eid for e in admin_view)

    staff_notices = client.get("/api/portal/notifications", headers=staff_headers).json()
    assert any("Emergency request received" == n["title"] for n in staff_notices)

    updated = client.patch(
        f"/api/portal/emergencies/{eid}",
        headers=staff_headers,
        json={"status": "Assigned", "details": "Ambulance dispatched"},
    )
    assert updated.status_code == 200
    assert updated.json()["status"] == "Assigned"


def test_patient_data_isolation_and_report_export(client, patient_headers, staff_headers):
    other_token = _login(client, "PAT-0002", "patient123", "patient")
    own = client.get("/api/portal/patient/dashboard", headers=patient_headers).json()
    other = client.get("/api/portal/patient/dashboard", headers=other_token).json()
    assert own["profile"]["patient_id"] != other["profile"]["patient_id"]
    assert all(r["patient_id"] == own["profile"]["patient_id"] for r in client.get("/api/portal/reports", headers=patient_headers).json())

    other_id = other["profile"]["patient_id"]
    assert client.get(f"/api/reports-export/patient/{other_id}", headers=patient_headers).status_code == 403
    own_pdf = client.get(f"/api/reports-export/patient/{own['profile']['patient_id']}", headers=patient_headers)
    assert own_pdf.status_code == 200
    assert own_pdf.headers["content-type"] == "application/pdf"

    report = client.post(
        "/api/portal/reports",
        headers=staff_headers,
        data={"patient_id": own["profile"]["patient_id"], "title": "Isolation Test Report", "status": "Report Ready"},
    )
    assert report.status_code == 201
    rid = report.json()["report_id"]
    assert client.get(f"/api/portal/reports/{rid}/download", headers=patient_headers).status_code == 404  # no file uploaded
    assert client.get("/api/portal/reports/999999/download", headers=patient_headers).status_code == 404


def test_notification_read_is_scoped_to_recipient(client, patient_headers, doctor_headers):
    own = client.get("/api/portal/notifications", headers=patient_headers).json()
    assert own
    nid = own[0]["notification_id"]
    assert client.post(f"/api/portal/notifications/{nid}/read", headers=patient_headers).status_code == 200
    # A doctor cannot mark a patient's notification as read.
    assert client.post(f"/api/portal/notifications/{nid}/read", headers=doctor_headers).status_code == 403


# -------------------- Issue 5/6: all four role dashboards + permissions --------------------

def test_all_four_role_dashboards_and_permissions(client, auth_headers, doctor_headers, staff_headers, patient_headers):
    assert client.get("/api/dashboard/stats", headers=auth_headers).status_code == 200
    assert client.get("/api/portal/admin/stats", headers=auth_headers).status_code == 200
    assert client.get("/api/portal/doctor/stats", headers=doctor_headers).status_code == 200
    assert client.get("/api/portal/staff/stats", headers=staff_headers).status_code == 200
    assert client.get("/api/portal/patient/dashboard", headers=patient_headers).status_code == 200

    assert client.get("/api/portal/admin/stats", headers=staff_headers).status_code == 403
    assert client.get("/api/portal/doctor/stats", headers=patient_headers).status_code == 403
    assert client.get("/api/portal/patient/dashboard", headers=doctor_headers).status_code == 403
    me = client.get("/api/auth/me", headers=patient_headers)
    assert me.status_code == 200
    assert me.json()["role"] == "patient"
    assert client.post("/api/auth/logout", headers=patient_headers).status_code == 200
