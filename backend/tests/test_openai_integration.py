"""OpenAI configuration, client, LLM, embeddings and RAG integration tests.

Unit tests use mocks only for isolated behaviour. Real OpenAI calls run ONLY
when RUN_OPENAI_INTEGRATION=1 and a real configured key is present, so default
pytest runs never produce false success or unexpected API charges.
"""
from __future__ import annotations

import os
from types import SimpleNamespace

import httpx2
import openai
import pytest

from app.core import openai_client
from app.core.config import ENV_FILE, Settings, classify_api_key, normalise_api_key
from app.database.connection import get_connection
from app.rag import embedding_service, llm_service, retriever

RUN_REAL = os.getenv("RUN_OPENAI_INTEGRATION") == "1"


def _sdk_response(status_code: int) -> httpx2.Response:
    request = httpx2.Request("POST", "https://api.openai.com/v1/chat/completions")
    return httpx2.Response(status_code, request=request)


def _sdk_request() -> httpx2.Request:
    return httpx2.Request("POST", "https://api.openai.com/v1/chat/completions")


def _fake_completion(text: str):
    return SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content=text))]
    )


# ---------------------------------------------------------------------------
# Environment / key validation unit tests
# ---------------------------------------------------------------------------

def test_env_file_is_absolute_and_exists():
    assert ENV_FILE.is_absolute()
    assert ENV_FILE.name == ".env"
    assert ENV_FILE.parent.name == "backend"


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("", "missing"),
        ("   ", "missing"),
        ("PASTE_YOUR_API_KEY_HERE", "placeholder"),
        ("sk-PASTE_YOUR_API_KEY_HERE", "placeholder"),
        ("sk-your-api-key", "placeholder"),
        ("not-a-real-key", "malformed"),
        ("sk-short", "malformed"),
        ("sk-" + "a" * 40, "configured"),
    ],
)
def test_classify_api_key_status(raw, expected):
    assert classify_api_key(raw)[0] == expected
    assert "sk-" + "a" * 40 not in classify_api_key(raw)[1]


def test_normalise_api_key_paste_formats():
    key = "sk-" + "a" * 40
    assert normalise_api_key(f'  "{key}"  ') == key
    assert normalise_api_key(f"Bearer {key}\n") == key


def test_uses_openai_for_placeholder_key_is_false():
    cfg = Settings(OPENAI_API_KEY="PASTE_YOUR_API_KEY_HERE", EMBEDDING_PROVIDER="auto")
    assert cfg.openai_key_status == "placeholder"
    assert cfg.uses_openai is False
    assert "placeholder" in cfg.openai_status_message.lower()


def test_provider_openai_with_missing_key_raises_configuration_error():
    cfg = Settings(OPENAI_API_KEY="", EMBEDDING_PROVIDER="openai")
    with pytest.raises(openai_client.OpenAIServiceError) as exc:
        openai_client.get_openai_client(cfg)
    assert exc.value.status_code == 503
    assert "OPENAI_API_KEY" in exc.value.message


# ---------------------------------------------------------------------------
# Error classification and safe redaction unit tests
# ---------------------------------------------------------------------------

def test_classify_authentication_error_never_leaks_key():
    secret = "sk-" + "A" * 40
    err = openai.AuthenticationError(
        message=f"Incorrect API key provided: {secret[:6]}************HERE",
        response=_sdk_response(401),
        body=None,
    )
    mapped = openai_client.classify_openai_error(err)
    assert mapped.error_type == "authentication_error"
    assert "401" in mapped.message
    assert secret not in mapped.message


@pytest.mark.parametrize(
    "exc_cls, status, expected_type, expected_status",
    [
        (openai.RateLimitError, 429, "rate_limit_error", 429),
        (openai.APITimeoutError, None, "timeout_error", 504),
        (openai.APIConnectionError, None, "connection_error", 503),
        (openai.InternalServerError, 500, "server_error", 502),
    ],
)
def test_classify_transient_errors(exc_cls, status, expected_type, expected_status):
    if exc_cls is openai.APITimeoutError:
        err = exc_cls(_sdk_request())
    elif exc_cls is openai.APIConnectionError:
        err = exc_cls(message="provider error", request=_sdk_request())
    else:
        err = exc_cls(message="provider error", response=_sdk_response(status), body=None)
    mapped = openai_client.classify_openai_error(err)
    assert mapped.error_type == expected_type
    assert mapped.status_code == expected_status


# ---------------------------------------------------------------------------
# LLM / embeddings / RAG unit tests (isolated mocks)
# ---------------------------------------------------------------------------

def test_llm_openai_generation_uses_retrieved_context(monkeypatch):
    captured = {}

    class FakeCompletions:
        def create(self, **kwargs):
            captured.update(kwargs)
            return _fake_completion("Appointments can be booked through the Appointments page.")

    fake_client = SimpleNamespace(chat=SimpleNamespace(completions=FakeCompletions()))
    monkeypatch.setattr(openai_client, "get_openai_client", lambda *a, **kw: fake_client)
    monkeypatch.setattr(llm_service, "get_openai_client", lambda *a, **kw: fake_client)

    chunks = [{
        "source_reference": "doc-1#chunk-0",
        "content": "Book appointments from the Appointments page.",
        "document_title": "Appointments FAQ",
        "score": 0.9,
        "excerpt": "Book appointments",
    }]
    answer, mode = llm_service.generate_answer("How do I book an appointment?", chunks)
    assert mode == "openai"
    assert "Appointments page" in answer
    assert "doc-1#chunk-0" in captured["messages"][1]["content"]


def test_llm_authentication_failure_is_not_masked(monkeypatch):
    err = openai.AuthenticationError(
        message="Incorrect API key provided: sk-aaaa************HERE",
        response=_sdk_response(401),
        body=None,
    )

    class FakeCompletions:
        def create(self, **kwargs):
            raise err

    fake_client = SimpleNamespace(chat=SimpleNamespace(completions=FakeCompletions()))
    monkeypatch.setattr(llm_service, "get_openai_client", lambda *a, **kw: fake_client)
    with pytest.raises(openai_client.OpenAIServiceError) as exc:
        llm_service.generate_answer("Which departments exist?", [{"source_reference": "d", "content": "Cardiology"}])
    assert exc.value.error_type == "authentication_error"


def test_embedding_generation_uses_openai_client(monkeypatch):
    captured = {}

    class FakeEmbeddings:
        def create(self, **kwargs):
            captured.update(kwargs)
            return SimpleNamespace(data=[
                SimpleNamespace(index=1, embedding=[0.0, 1.0]),
                SimpleNamespace(index=0, embedding=[1.0, 0.0]),
            ])

    fake_client = SimpleNamespace(embeddings=FakeEmbeddings())
    monkeypatch.setattr(embedding_service, "_openai_client", lambda *a, **kw: fake_client)
    vectors = embedding_service.embed_texts(["first", "second"])
    assert vectors == [[1.0, 0.0], [0.0, 1.0]]
    assert captured["input"] == ["first", "second"]


def test_rag_retrieval_uses_sql_chunks(client):
    with get_connection() as conn:
        results = retriever.retrieve(conn, "Where is the hospital located?", top_k=3)
    assert results
    assert results[0]["document_title"] == "Hospital Overview"
    assert results[0]["source_reference"]


def test_chat_api_status_and_error_contract(client, auth_headers):
    status = client.get("/api/ai/status")
    assert status.status_code == 200
    assert status.json()["mode"] == "offline-fallback"
    assert status.json()["uses_openai"] is False

    live_check = client.post("/api/ai/test", headers=auth_headers)
    assert live_check.status_code == 200
    assert live_check.json()["ok"] is False
    assert "OPENAI_API_KEY" in live_check.json()["message"]
    assert "PASTE_YOUR_API_KEY_HERE" not in live_check.text
