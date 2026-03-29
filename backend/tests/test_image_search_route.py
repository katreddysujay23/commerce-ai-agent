from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app
from app.schemas.image_search import ImageSearchResponseProduct
from app.schemas.product import Product
from app.services.image_search_service import get_image_search_service


class StubImageSearchService:
    def search_similar_products(self, image_path: str | Path, top_k: int = 5):
        product = Product(
            id="sports_tshirts_001",
            title="AeroFit AeroDry Training Tee",
            brand="AeroFit",
            category="sports_tshirts",
            price=29.99,
            currency="USD",
            description="Lightweight training t-shirt",
            attributes=["breathable", "lightweight"],
            use_case_tags=["gym", "training"],
            color="blue",
            rating=4.5,
            review_count=120,
            inventory_status="in_stock",
            image_path="data/product_images/sports_tshirts_001.jpg",
        )

        return [
            ImageSearchResponseProduct(
                product=product,
                similarity_score=0.98,
                rank=1,
            )
        ]


def override_image_search_service():
    return StubImageSearchService()


client = TestClient(app)


def test_image_search_route_returns_catalog_matches() -> None:
    app.dependency_overrides[get_image_search_service] = override_image_search_service

    try:
        response = client.post(
            "/api/image-search?top_k=3",
            files={"file": ("test.jpg", b"fake-image-bytes", "image/jpeg")},
        )

        assert response.status_code == 200
        payload = response.json()

        assert payload["message"] == "Found visually similar catalog products."
        assert payload["total_results"] == 1
        assert payload["results"][0]["product"]["id"] == "sports_tshirts_001"
        assert payload["results"][0]["rank"] == 1
    finally:
        app.dependency_overrides.clear()


def test_image_search_route_rejects_non_image_upload() -> None:
    app.dependency_overrides[get_image_search_service] = override_image_search_service

    try:
        response = client.post(
            "/api/image-search",
            files={"file": ("test.txt", b"not-an-image", "text/plain")},
        )

        assert response.status_code == 400
        assert response.json()["detail"] == "Uploaded file must be an image."
    finally:
        app.dependency_overrides.clear()
        