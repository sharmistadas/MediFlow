def test_chat_answer_includes_sources(client):
    response = client.post("/api/chat", json={"message": "Where is the hospital located?"})
    assert response.status_code == 200
    body = response.json()
    assert body["session_key"]
    assert "Plot No. 251" in body["answer"]
    assert len(body["sources"]) >= 1
    assert body["sources"][0]["source"]


def test_chat_history_and_clear(client):
    first = client.post("/api/chat", json={"message": "Which departments are available?"}).json()
    key = first["session_key"]
    history = client.get("/api/chat/history", params={"session_key": key})
    assert history.status_code == 200
    assert len(history.json()) >= 2
    assert client.delete(f"/api/chat/history/{key}").status_code == 204
    assert client.get("/api/chat/history", params={"session_key": key}).json() == []


def test_chat_refuses_medical_advice(client):
    response = client.post("/api/chat", json={"message": "Can you diagnose my chest pain?"})
    assert "cannot provide medical advice" in response.json()["answer"].lower()


def test_chat_unknown_question(client):
    response = client.post("/api/chat", json={"message": "What is the price of quantum gardening?"})
    assert "do not have that information" in response.json()["answer"].lower()
