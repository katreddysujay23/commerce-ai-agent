from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_recommendations_route_returns_catalog_results() -> None:
    response = client.post(
        "/api/recommendations",
        json={
            "query": "Recommend me black running shoes under $100",
            "top_k": 3,
        },
    )

    assert response.status_code == 200

    body = response.json()

    assert body["response_type"] == "recommendation"
    assert body["user_query"] == "Recommend me black running shoes under $100"
    assert "products" in body
    assert "assistant_message" in body
    assert "total_candidates" in body


def test_recommendations_route_validates_request() -> None:
    response = client.post(
        "/api/recommendations",
        json={
            "query": "",
            "top_k": 3,
        },
    )

    assert response.status_code == 422