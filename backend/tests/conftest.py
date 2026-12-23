"""Isolated test database and deterministic offline AI settings for unit tests."""
from __future__ import annotations

import shutil
import time
import uuid
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.core.config import settings
from app.core.openai_client import reset_openai_client


@pytest.fixture(autouse=True)
def deterministic_offline_ai():
    """Keep the default pytest suite fast, free and independent of developer .env.

    Real OpenAI integration tests explicitly opt in via RUN_OPENAI_INTEGRATION=1.
    """
    original_key = settings.OPENAI_API_KEY
    original_provider = settings.EMBEDDING_PROVIDER
    settings.OPENAI_API_KEY = ""
    settings.EMBEDDING_PROVIDER = "hash"
    reset_openai_client()
    yield
    settings.OPENAI_API_KEY = original_key
    settings.EMBEDDING_PROVIDER = original_provider
    reset_openai_client()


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

    # Windows/OneDrive can briefly hold a handle on the directory, so avoid
    # rmdir() (which raises WinError 5) and clean up tolerantly instead.
    shutil.rmtree(uploads, ignore_errors=True)
    for _ in range(5):
        try:
            db_path.unlink(missing_ok=True)
            break
        except PermissionError:
            time.sleep(0.05)


@pytest.fixture()
def auth_headers(client):
    response = client.post("/api/auth/login", json={"username": "admin", "password": "admin123"})
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['access_token']}"}
