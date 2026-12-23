"""Real OpenAI / RAG integration tests (opt-in, no mocks, no fake success).

Run ONLY with a genuine key in backend/.env:
    $env:RUN_OPENAI_INTEGRATION="1"
    uv run python -m pytest -q tests/test_openai_real.py

These tests make real OpenAI API calls and may incur small charges.
"""
from __future__ import annotations

import os

import pytest

from app.core.config import Settings, settings
from app.core.openai_client import reset_openai_client, verify_openai_connection
from app.rag import embedding_service, rag_pipeline

pytestmark = pytest.mark.skipif(
    os.getenv("RUN_OPENAI_INTEGRATION") != "1",
    reason="Set RUN_OPENAI_INTEGRATION=1 to run live OpenAI integration tests",
)


@pytest.fixture()
def real_openai_settings():
    cfg = Settings()
    if cfg.openai_key_status != "configured":
        pytest.skip(f"Live OpenAI test requires a configured key: {cfg.openai_status_message}")
    original_key, original_provider = settings.OPENAI_API_KEY, settings.EMBEDDING_PROVIDER
    settings.OPENAI_API_KEY = cfg.OPENAI_API_KEY
    settings.EMBEDDING_PROVIDER = cfg.EMBEDDING_PROVIDER
    reset_openai_client()
    yield cfg
    settings.OPENAI_API_KEY, settings.EMBEDDING_PROVIDER = original_key, original_provider
    reset_openai_client()


def test_real_openai_authentication(real_openai_settings):
    result = verify_openai_connection(real_openai_settings)
    assert result["ok"] is True
    assert result["mode"] == "openai"
    assert result["models_accessible"] >= 0


def test_real_embedding_generation(real_openai_settings):
    vectors = embedding_service.embed_texts(["hospital departments", "appointment booking"])
    assert len(vectors) == 2
    assert len(vectors[0]) >= 256
    assert vectors[0] != vectors[1]


def test_real_rag_answer_from_retrieved_documents(client, real_openai_settings):
    response = client.post(
        "/api/chat",
        json={"message": "Which departments are available and how do I book an appointment?"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["mode"] == "openai"
    assert body["sources"]
    assert len(body["answer"]) > 20
    assert "do not have that information" not in body["answer"].lower()
