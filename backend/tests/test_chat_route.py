from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_chat_route_general_chat() -> None:
    response = client.post(
        "/api/chat",
        json={
            "message": "Hi",
        },
    )

    assert response.status_code == 200

    payload = response.json()
    assert payload["response_type"] == "general_chat"
    assert payload["products"] == []
    assert payload["context"]["last_intent"] == "general_chat"
    assert payload["context"]["last_source_type"] == "text"


def test_chat_route_text_recommendation() -> None:
    response = client.post(
        "/api/chat",
        json={
            "message": "I need running shoes under 120 dollars",
        },
    )

    assert response.status_code == 200

    payload = response.json()
    assert payload["response_type"] == "recommendation"
    assert len(payload["products"]) > 0
    assert payload["context"]["last_intent"] == "text_recommendation"
    assert payload["context"]["last_source_type"] == "text"
    assert payload["context"]["last_category"] == "running_shoes"
    assert len(payload["context"]["last_product_ids"]) > 0


def test_chat_route_image_search() -> None:
    image_path = Path("data/product_images/running_shoes_005.jpg")
    assert image_path.exists(), f"Expected test image at {image_path}"

    response = client.post(
        "/api/chat",
        json={
            "image_path": str(image_path),
            "message": "Find visually similar items",
        },
    )

    assert response.status_code == 200

    payload = response.json()
    assert payload["response_type"] == "image_search"
    assert len(payload["products"]) > 0
    assert payload["context"]["last_intent"] == "image_search"
    assert payload["context"]["last_source_type"] == "image"
    assert payload["context"]["last_category"] == "running_shoes"
    assert len(payload["context"]["last_product_ids"]) > 0


def test_chat_route_refinement_after_recommendation_context() -> None:
    response = client.post(
        "/api/chat",
        json={
            "message": "show me cheaper ones",
            "context": {
                "last_intent": "text_recommendation",
                "last_query": "I need running shoes under 120 dollars",
                "last_category": "running_shoes",
                "last_filters": {},
                "last_product_ids": [
                    "running_shoes_005",
                    "running_shoes_012",
                    "running_shoes_009",
                ],
                "last_source_type": "text",
            },
        },
    )

    assert response.status_code == 200

    payload = response.json()
    assert payload["response_type"] == "refinement"
    assert len(payload["products"]) > 0
    assert payload["context"]["last_intent"] == "refinement"
    assert payload["context"]["last_category"] == "running_shoes"
    assert len(payload["context"]["last_product_ids"]) > 0