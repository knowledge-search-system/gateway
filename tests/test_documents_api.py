def test_list_documents(client):
    response = client.get("/api/v1/documents", params={"page": 1, "page_size": 10})
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert body["documents"][0]["id"] == "doc-1"


def test_get_document(client):
    response = client.get("/api/v1/documents/doc-1")
    assert response.status_code == 200
    assert response.json()["file_name"] == "a.pdf"


def test_get_missing_document_returns_404(client):
    response = client.get("/api/v1/documents/missing")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"


def test_upload_document(client, fake_document_processor):
    response = client.post(
        "/api/v1/documents",
        files={"file": ("b.pdf", b"%PDF-content", "application/pdf")},
    )
    assert response.status_code == 200
    assert response.json() == {"id": "doc-2", "status": "uploading"}
    assert fake_document_processor.upload_calls == [("b.pdf", b"%PDF-content")]
