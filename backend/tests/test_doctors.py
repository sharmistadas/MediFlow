def test_doctor_crud_and_filter(client, auth_headers):
    created = client.post("/api/doctors", headers=auth_headers, json={
        "full_name": "Dr. Demo Test Doctor", "department_id": 1,
        "qualification": "MD Test", "experience_years": 2,
        "contact": "demo-contact", "availability_status": "available", "is_demo": True,
    })
    assert created.status_code == 201, created.text
    did = created.json()["doctor_id"]

    filtered = client.get("/api/doctors", headers=auth_headers, params={"department_id": 1})
    assert all(row["department_id"] == 1 for row in filtered.json())

    updated = client.put(f"/api/doctors/{did}", headers=auth_headers, json={"availability_status": "busy"})
    assert updated.json()["availability_status"] == "busy"

    detail = client.get(f"/api/doctors/{did}", headers=auth_headers)
    assert detail.json()["department_name"] == "Cardiology"

    assert client.delete(f"/api/doctors/{did}", headers=auth_headers).status_code == 204


def test_doctor_with_appointments_cannot_be_deleted(client, auth_headers):
    appointments = client.get("/api/appointments", headers=auth_headers).json()
    doctor_id = appointments[0]["doctor_id"]
    response = client.delete(f"/api/doctors/{doctor_id}", headers=auth_headers)
    assert response.status_code == 409
