def test_patient_crud(client, auth_headers):
    created = client.post("/api/patients", headers=auth_headers, json={
        "full_name": "Demo Test Patient", "age": 30, "gender": "Female",
        "phone": "91999999999", "email": "test.patient.demo@example.com",
        "address": "1 Test Road", "city": "Cuttack",
    })
    assert created.status_code == 201, created.text
    pid = created.json()["patient_id"]

    assert client.get(f"/api/patients/{pid}", headers=auth_headers).status_code == 200
    listed = client.get("/api/patients", headers=auth_headers, params={"search": "Test Patient"})
    assert any(row["patient_id"] == pid for row in listed.json())

    updated = client.put(f"/api/patients/{pid}", headers=auth_headers, json={"city": "Puri"})
    assert updated.json()["city"] == "Puri"

    assert client.delete(f"/api/patients/{pid}", headers=auth_headers).status_code == 204
    assert client.get(f"/api/patients/{pid}", headers=auth_headers).status_code == 404


def test_duplicate_phone_conflict(client, auth_headers):
    payload = {
        "full_name": "Demo Duplicate", "age": 25, "gender": "Male",
        "phone": "91700000001", "email": "unique.demo@example.com", "city": "Puri",
    }
    assert client.post("/api/patients", headers=auth_headers, json=payload).status_code == 409


def test_invalid_patient_payload(client, auth_headers):
    response = client.post("/api/patients", headers=auth_headers, json={
        "full_name": "X", "age": 200, "gender": "Unknown", "phone": "1", "email": "bad",
    })
    assert response.status_code == 422


def test_delete_patient_cascades_appointments(client, auth_headers):
    appointments = client.get("/api/appointments", headers=auth_headers).json()
    target = appointments[0]["patient_id"]
    before = len([a for a in appointments if a["patient_id"] == target])
    assert before > 0
    assert client.delete(f"/api/patients/{target}", headers=auth_headers).status_code == 204
    after = client.get("/api/appointments", headers=auth_headers).json()
    assert all(a["patient_id"] != target for a in after)
