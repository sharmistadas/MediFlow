def test_appointment_list_and_detail(client, auth_headers):
    rows = client.get("/api/appointments", headers=auth_headers).json()
    assert len(rows) == 50
    detail = client.get(f"/api/appointments/{rows[0]['appointment_id']}", headers=auth_headers)
    assert detail.status_code == 200
    assert detail.json()["patient_name"]


def test_appointment_filters(client, auth_headers):
    rows = client.get("/api/appointments", headers=auth_headers, params={"status": "pending"}).json()
    assert rows and all(row["status"] == "pending" for row in rows)


def test_appointment_duplicate_slot_blocked(client, auth_headers):
    payload = {
        "patient_id": 1, "doctor_id": 1, "department_id": 1,
        "appointment_date": "2027-02-01", "appointment_time": "09:30",
        "reason": "First demo slot", "status": "pending",
    }
    assert client.post("/api/appointments", headers=auth_headers, json=payload).status_code == 201
    conflict = client.post("/api/appointments", headers=auth_headers, json=payload)
    assert conflict.status_code == 409


def test_appointment_update_and_delete(client, auth_headers):
    created = client.post("/api/appointments", headers=auth_headers, json={
        "patient_id": 2, "doctor_id": 11, "department_id": 11,
        "appointment_date": "2027-03-01", "appointment_time": "10:15",
        "reason": "Demo", "status": "pending",
    }).json()
    aid = created["appointment_id"]
    updated = client.put(f"/api/appointments/{aid}", headers=auth_headers, json={"status": "cancelled"})
    assert updated.json()["status"] == "cancelled"
    assert client.delete(f"/api/appointments/{aid}", headers=auth_headers).status_code == 204
    assert client.get(f"/api/appointments/{aid}", headers=auth_headers).status_code == 404


def test_invalid_appointment_date(client, auth_headers):
    response = client.post("/api/appointments", headers=auth_headers, json={
        "patient_id": 1, "doctor_id": 1, "department_id": 1,
        "appointment_date": "01-02-2027", "appointment_time": "09:30",
    })
    assert response.status_code == 422
