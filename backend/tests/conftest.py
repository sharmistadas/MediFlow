"""Isolated test database for every test function."""
from __future__ import annotations

import uuid
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.core.config import settings


@pytest.fixture()
def client():
    test_dir = Path(__file__).resolve().parents[1] / "data" / "test_runs"
    test_dir.mkdir(parents=True, exist_ok=True)
    db_path = test_dir / f"test_{uuid.uuid4().hex}.db"
    uploads = test_dir / f"uploads_{uuid.uuid4().hex}"
    uploads.mkdir(parents=True, exist_ok=True)

    settings.DB_PATH = str(db_path)
    settings.UPLOAD_DIR = str(uploads)
    settings.RATE_LIMIT_PER_MINUTE = 10000

    from app.main import app

    with TestClient(app) as test_client:
        yield test_client

    db_path.unlink(missing_ok=True)
    for file in uploads.glob("*"):
        file.unlink(missing_ok=True)
    uploads.rmdir()


@pytest.fixture()
def auth_headers(client):
    response = client.post("/api/auth/login", json={"username": "admin", "password": "admin123"})
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['access_token']}"}
