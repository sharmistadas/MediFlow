def test_document_list_and_upload(client, auth_headers):
    initial = client.get("/api/documents", headers=auth_headers).json()
    assert len(initial) == 5

    uploaded = client.post(
        "/api/documents/upload",
        headers=auth_headers,
        files={"file": ("demo_notes.txt", b"MediFlow demo knowledge. Hospital address: Plot No. 251, Sainik School Road, Bhubaneswar.", "text/plain")},
    )
    assert uploaded.status_code == 201, uploaded.text
    body = uploaded.json()
    assert body["processing_status"] == "ready"
    assert body["chunk_count"] >= 1

    listed = client.get("/api/documents", headers=auth_headers).json()
    assert len(listed) == 6

    reprocessed = client.post(f"/api/documents/{body['document_id']}/reprocess", headers=auth_headers)
    assert reprocessed.status_code == 200

    assert client.delete(f"/api/documents/{body['document_id']}", headers=auth_headers).status_code == 204
    assert len(client.get("/api/documents", headers=auth_headers).json()) == 5


def test_reject_unsupported_file(client, auth_headers):
    response = client.post(
        "/api/documents/upload",
        headers=auth_headers,
        files={"file": ("malware.exe", b"MZ", "application/octet-stream")},
    )
    assert response.status_code == 400


def test_documents_require_auth(client):
    assert client.get("/api/documents").status_code == 401
