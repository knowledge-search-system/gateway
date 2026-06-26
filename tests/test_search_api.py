def test_search(client):
    response = client.get("/api/v1/search", params={"q": "hello", "page": 1, "page_size": 10})
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert body["results"][0]["text"] == "hello"
    assert body["page_size"] == 10
