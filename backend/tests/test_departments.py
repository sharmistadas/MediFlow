def test_department_list_and_detail(client, auth_headers):
    rows = client.get("/api/departments", headers=auth_headers).json()
    assert len(rows) == 14
    detail = client.get("/api/departments/1", headers=auth_headers)
    assert detail.status_code == 200
    assert detail.json()["doctor_count"] >= 1


def test_department_doctors_endpoint(client, auth_headers):
    response = client.get("/api/departments/1/doctors", headers=auth_headers)
    assert response.status_code == 200
    assert all(row["department_id"] == 1 for row in response.json())


def test_department_crud(client, auth_headers):
    created = client.post("/api/departments", headers=auth_headers, json={
        "name": "Demo Test Dept", "description": "Temporary SQL test",
    })
    assert created.status_code == 201
    did = created.json()["department_id"]
    assert client.put(f"/api/departments/{did}", headers=auth_headers, json={"description": "Updated"}).json()["description"] == "Updated"
    assert client.delete(f"/api/departments/{did}", headers=auth_headers).status_code == 204


def test_duplicate_department_name(client, auth_headers):
    response = client.post("/api/departments", headers=auth_headers, json={"name": "Cardiology"})
    assert response.status_code == 409
