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
