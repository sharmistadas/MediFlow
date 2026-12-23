from app.core.security import decode_access_token


def _login(client, username, password, role, remember_me=False):
    return client.post(
        "/api/auth/login",
        json={
            "username": username,
            "password": password,
            "role": role,
            "remember_me": remember_me,
        },
    )


def test_login_success(client):
    response = client.post("/api/auth/login", json={"username": "admin", "password": "admin123"})
    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["role"] == "admin"
    assert body["access_token"]


def test_login_wrong_password(client):
    response = client.post("/api/auth/login", json={"username": "admin", "password": "wrong"})
    assert response.status_code == 401


def test_protected_route_requires_token(client):
    assert client.get("/api/patients").status_code == 401


def test_me_and_logout(client, auth_headers):
    me = client.get("/api/auth/me", headers=auth_headers)
    assert me.status_code == 200
    assert me.json()["username"] == "admin"
    assert client.post("/api/auth/logout", headers=auth_headers).status_code == 200


def test_invalid_token(client):
    response = client.get("/api/patients", headers={"Authorization": "Bearer not-a-token"})
    assert response.status_code == 401


def test_admin_portal_accepts_email_and_admin_id(client):
    for identifier in ("admin@mediflow.local", "ADM-0001", "1"):
        response = _login(client, identifier, "admin123", "admin")
        assert response.status_code == 200
        assert response.json()["role"] == "admin"
        assert response.json()["username"] == "admin"


def test_doctor_and_employee_portals_accept_id_and_email(client):
    doctor = _login(client, "doctor1@mediflow.local", "doctor123", "doctor")
    assert doctor.status_code == 200
    assert doctor.json()["role"] == "doctor"
    assert doctor.json()["username"] == "doctor1"

    doctor_by_code = _login(client, "DOC-0001", "doctor123", "doctor")
    assert doctor_by_code.status_code == 200
    assert doctor_by_code.json()["username"] == "doctor1"

    employee = _login(client, "staff@mediflow.local", "staff123", "staff")
    assert employee.status_code == 200
    assert employee.json()["role"] == "staff"

    employee_by_code = _login(client, "EMP-0001", "staff123", "staff")
    assert employee_by_code.status_code == 200
    assert employee_by_code.json()["username"] == "staff"


def test_wrong_portal_and_remember_me(client):
    wrong_portal = _login(client, "doctor1@mediflow.local", "doctor123", "admin")
    assert wrong_portal.status_code == 401
    assert "Admin" in wrong_portal.json()["detail"]

    normal = _login(client, "admin", "admin123", "admin")
    remembered = _login(client, "admin", "admin123", "admin", remember_me=True)
    assert normal.status_code == remembered.status_code == 200
    normal_exp = decode_access_token(normal.json()["access_token"])["exp"]
    remembered_exp = decode_access_token(remembered.json()["access_token"])["exp"]
    # Normal tokens expire in 60 minutes; Remember Me adds 14 days from issue time.
    assert remembered_exp - normal_exp >= 14 * 24 * 3600 - 60 * 60 - 120


def test_role_based_api_access_is_enforced(client):
    staff = _login(client, "staff", "staff123", "staff").json()["access_token"]
    doctor = _login(client, "doctor1", "doctor123", "doctor").json()["access_token"]
    staff_headers = {"Authorization": f"Bearer {staff}"}
    doctor_headers = {"Authorization": f"Bearer {doctor}"}

    assert client.get("/api/portal/admin/staff", headers=staff_headers).status_code == 403
    assert client.get("/api/portal/doctor/stats", headers=staff_headers).status_code == 403
    assert client.get("/api/portal/admin/staff", headers=doctor_headers).status_code == 403
    assert client.get("/api/portal/staff/stats", headers=doctor_headers).status_code == 403
