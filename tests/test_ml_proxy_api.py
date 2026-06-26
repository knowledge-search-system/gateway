from app.clients.ml_service import ProxyResponse


def test_ask_passes_through_body(client):
    response = client.post("/api/v1/ml/ask", json={"question": "?"})
    assert response.status_code == 200
    assert response.json() == {"answer": "42", "sources": []}


def test_ask_passes_through_upstream_error(client, fake_ml_service):
    fake_ml_service.response = ProxyResponse(
        status_code=400, body={"error": {"code": "VALIDATION", "message": "empty question"}}
    )
    response = client.post("/api/v1/ml/ask", json={"question": ""})
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "VALIDATION"


def test_ml_upload_passes_through_body(client, fake_ml_service):
    fake_ml_service.response = ProxyResponse(status_code=200, body={"id": "m1", "chunks": 3})
    response = client.post(
        "/api/v1/ml/documents",
        files={"file": ("a.txt", b"hello", "text/plain")},
    )
    assert response.status_code == 200
    assert response.json() == {"id": "m1", "chunks": 3}


def test_ml_unavailable_returns_503(client, fake_ml_service):
    fake_ml_service.unavailable = True
    response = client.post("/api/v1/ml/ask", json={"question": "?"})
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "UPSTREAM_UNAVAILABLE"
