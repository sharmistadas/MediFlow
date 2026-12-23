"""End-to-end API smoke tests for the redesigned role portals and existing workflows."""
from __future__ import annotations


def _auth(client, username: str, password: str, role: str | None = None) -> dict:
    body = {"username": username, "password": password}
    if role:
        body["role"] = role
    response = client.post("/api/auth/login", json=body)
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def test_role_portal_catalog_and_mutation_boundaries(client):
    admin = _auth(client, "ADM-0001", "admin123", "admin")
    staff = _auth(client, "EMP-0001", "staff123", "staff")
    doctor = _auth(client, "DOC-0001", "doctor123", "doctor")
    patient = _auth(client, "PAT-0001", "patient123", "patient")

    # Doctors and departments are readable by clinical/staff portals for dropdowns.
    assert len(client.get("/api/doctors", headers=staff).json()) >= 15
    assert len(client.get("/api/departments", headers=staff).json()) >= 14
    assert client.get("/api/doctors", headers=doctor).status_code == 200
    assert client.get("/api/departments", headers=admin).status_code == 200
    assert client.get("/api/doctors", headers=patient).status_code == 403
    assert client.get("/api/departments", headers=patient).status_code == 403

    # Mutations remain admin-only.
    assert client.post("/api/departments", headers=staff, json={"name": "Unauthorized"}).status_code == 403
    assert client.post("/api/doctors", headers=doctor, json={"full_name": "Unauthorized"}).status_code == 403


def test_portal_workflows_end_to_end(client):
    admin = _auth(client, "admin", "admin123")
    staff = _auth(client, "EMP-0001", "staff123", "staff")
    doctor = _auth(client, "DOC-0001", "doctor123", "doctor")

    doctors = client.get("/api/doctors", headers=staff).json()
    departments = client.get("/api/departments", headers=staff).json()
    department_id = departments[0]["department_id"]
    doctor_id = next((d["doctor_id"] for d in doctors if d["department_id"] == department_id), doctors[0]["doctor_id"])

    # 1. Patient registration from Employee Portal, then patient login with the new ID.
    registered = client.post("/api/portal/staff/patients", headers=staff, json={
        "full_name": "Smoke Test Patient", "age": 34, "gender": "Female",
        "phone": "9999000111", "city": "Bhubaneswar", "registration_fee": 250,
        "payment_status": "Completed",
    })
    assert registered.status_code == 201, registered.text
    patient = registered.json()
    patient_id = patient["patient_id"]
    patient_code = patient["patient_code"]
    patient_headers = _auth(client, patient_code, patient["temporary_password"], "patient")

    # 2. Appointment booking from Employee Portal, visible to doctor and patient.
    appointment = client.post("/api/appointments", headers=staff, json={
        "patient_id": patient_id, "doctor_id": doctor_id, "department_id": department_id,
        "appointment_date": "2026-12-30", "appointment_time": "10:30", "reason": "Follow-up",
    })
    assert appointment.status_code == 201, appointment.text
    appt_id = appointment.json()["appointment_id"]
    assert client.get(f"/api/appointments/{appt_id}", headers=admin).status_code == 200
    assert client.get("/api/appointments", headers=doctor).status_code == 403
    assert client.get("/api/portal/doctor/patients", headers=doctor, params={"search": patient_code}).status_code == 200
    assert client.get("/api/portal/patient/dashboard", headers=patient_headers).json()["appointments"][0]["appointment_id"] == appt_id

    # 3. Scanning appointment + status update + visibility to doctor/patient.
    scan = client.post("/api/portal/staff/scans", headers=staff, json={
        "patient_id": patient_id, "doctor_id": doctor_id, "department_id": department_id,
        "scan_type": "MRI", "scan_date": "2026-12-30", "scan_time": "11:00",
        "fee": 1200, "payment_status": "Completed",
    })
    assert scan.status_code == 201, scan.text
    scan_id = scan.json()["scan_id"]
    assert client.patch(f"/api/portal/staff/scans/{scan_id}", headers=doctor, json={"status": "Completed"}).status_code == 200
    assert any(s["scan_id"] == scan_id for s in client.get("/api/portal/patient/dashboard", headers=patient_headers).json()["scans"])

    # 4. Medical report upload, download and role-scoped access.
    created_report = client.post("/api/portal/reports", headers=staff, data={
        "patient_id": str(patient_id), "title": "MRI Findings", "report_type": "Scan",
        "status": "Report Ready", "doctor_id": str(doctor_id), "scan_id": str(scan_id),
        "notes": "Synthetic smoke test report",
    }, files={"file": ("mri-notes.txt", b"MediFlow synthetic test report", "text/plain")})
    assert created_report.status_code == 201, created_report.text
    report_id = created_report.json()["report_id"]
    downloaded = client.get(f"/api/portal/reports/{report_id}/download", headers=patient_headers)
    assert downloaded.status_code == 200
    assert downloaded.content == b"MediFlow synthetic test report"

    # 5. Revenue / payments + PDF & DOCX exports.
    payment = client.post("/api/portal/admin/payments", headers=admin, json={
        "patient_id": patient_id, "appointment_id": appt_id, "category": "Consultation",
        "amount": 500, "status": "Completed", "payment_method": "UPI",
    })
    assert payment.status_code == 201, payment.text
    assert any(p["payment_id"] == payment.json()["payment_id"] for p in client.get("/api/portal/admin/payments", headers=admin).json())

    for kind, headers in (("daily", staff), ("daily", admin), ("revenue", admin)):
        for fmt, magic in (("pdf", b"%PDF"), ("docx", b"PK")):
            exported = client.get(f"/api/reports-export/{kind}", headers=headers, params={"format": fmt})
            assert exported.status_code == 200, exported.text
            assert exported.content.startswith(magic)
    assert client.get("/api/reports-export/revenue", headers=staff).status_code == 403

    patient_export = client.get(f"/api/reports-export/patient/{patient_id}", headers=patient_headers, params={"format": "pdf"})
    assert patient_export.status_code == 200 and patient_export.content.startswith(b"%PDF")
    assert client.get("/api/reports-export/patient/1", headers=patient_headers).status_code == 403

    # 6. Emergency request lifecycle.
    emergency = client.post("/api/portal/emergencies", headers=staff, json={
        "patient_id": patient_id, "name": "Smoke Test Patient", "phone": "9999000111",
        "details": "Synthetic triage test",
    })
    assert emergency.status_code == 201, emergency.text
    emergency_id = emergency.json()["emergency_id"]
    updated = client.patch(f"/api/portal/emergencies/{emergency_id}", headers=doctor, json={"status": "In Progress"})
    assert updated.status_code == 200, updated.text
    assert updated.json()["status"] == "In Progress"
    assert updated.json()["assigned_doctor_id"] is not None
    assert any(e["emergency_id"] == emergency_id for e in client.get("/api/portal/emergencies", headers=admin).json())

    # 7. Online video consultation link creation and visibility.
    consultation = client.post("/api/portal/video-consultations", headers=staff, json={
        "patient_id": patient_id, "doctor_id": doctor_id, "appointment_id": appt_id,
        "scheduled_at": "2026-12-30 10:30",
    })
    assert consultation.status_code == 201, consultation.text
    join_url = consultation.json()["join_url"]
    assert join_url.startswith("https://meet.jit.si/")
    assert any(c["join_url"] == join_url for c in client.get("/api/portal/video-consultations", headers=patient_headers).json())
    assert any(c["join_url"] == join_url for c in client.get("/api/portal/video-consultations", headers=doctor).json())

    # 8. Patient dashboard remains functional with newly created records.
    dashboard = client.get("/api/portal/patient/dashboard", headers=patient_headers)
    assert dashboard.status_code == 200
    assert dashboard.json()["profile"]["patient_id"] == patient_id
