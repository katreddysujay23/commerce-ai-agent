import json
from pathlib import Path

import numpy as np

from app.services.image_search_service import ImageSearchService


class StubClipService:
    def __init__(self, embedding: np.ndarray) -> None:
        self.embedding = embedding.astype(np.float32)

    def encode_image_path(self, image_path: str | Path) -> np.ndarray:
        return self.embedding


class StubImageIndexService:
    def load_embeddings_artifact(self) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        product_ids = np.array(["p1", "p2"])
        image_paths = np.array(["img1.jpg", "img2.jpg"])
        embeddings = np.array(
            [
                [1.0, 0.0, 0.0],
                [0.0, 1.0, 0.0],
            ],
            dtype=np.float32,
        )
        return product_ids, image_paths, embeddings


def test_search_similar_products_agent_ready_returns_structured_response(
    tmp_path: Path,
) -> None:
    catalog_path = tmp_path / "catalog.json"

    catalog = [
        {
            "id": "p1",
            "title": "Runner One",
            "brand": "BrandA",
            "category": "running_shoes",
            "price": 99.0,
            "currency": "USD",
            "description": "Lightweight running shoe",
            "attributes": ["lightweight"],
            "use_case_tags": ["running"],
            "color": "blue",
            "rating": 4.5,
            "review_count": 120,
            "inventory_status": "in_stock",
            "image_path": "data/product_images/p1.jpg",
        },
        {
            "id": "p2",
            "title": "Runner Two",
            "brand": "BrandB",
            "category": "running_shoes",
            "price": 129.0,
            "currency": "USD",
            "description": "Cushioned running shoe",
            "attributes": ["cushioned"],
            "use_case_tags": ["running"],
            "color": "black",
            "rating": 4.6,
            "review_count": 98,
            "inventory_status": "in_stock",
            "image_path": "data/product_images/p2.jpg",
        },
    ]

    with open(catalog_path, "w", encoding="utf-8") as file:
        json.dump(catalog, file)

    clip_service = StubClipService(np.array([1.0, 0.0, 0.0], dtype=np.float32))
    image_index_service = StubImageIndexService()

    search_service = ImageSearchService(
        clip_service=clip_service,
        image_index_service=image_index_service,
        catalog_path=catalog_path,
    )

    response = search_service.search_similar_products_agent_ready(
        image_path="query.jpg",
        top_k=2,
    )

    assert response.response_type == "image_search"
    assert response.total_results == 2
    assert response.results[0].product.id == "p1"
    assert response.results[0].rank == 1
    assert "visually similar catalog products" in response.assistant_message