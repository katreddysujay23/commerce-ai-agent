from app.schemas.product import Product
from app.services.recommendation_service import get_recommendations_from_text


def build_product(
    *,
    product_id: str,
    title: str,
    brand: str,
    category: str,
    price: float,
    color: str,
    rating: float,
    review_count: int,
    attributes: list[str],
    use_case_tags: list[str],
) -> Product:
    return Product(
        id=product_id,
        title=title,
        brand=brand,
        category=category,
        price=price,
        currency="USD",
        description=f"{title} description",
        attributes=attributes,
        use_case_tags=use_case_tags,
        color=color,
        rating=rating,
        review_count=review_count,
        inventory_status="in_stock",
        image_path=f"backend/data/product_images/{product_id}.jpg",
    )


def test_get_recommendations_from_text_is_agent_ready(monkeypatch) -> None:
    mock_catalog = [
        build_product(
            product_id="watch-1",
            title="FitTrack Runner Watch",
            brand="FitTrack",
            category="smart_watches",
            price=119.99,
            color="black",
            rating=4.6,
            review_count=210,
            attributes=["gps", "water_resistant"],
            use_case_tags=["running", "fitness"],
        ),
    ]

    monkeypatch.setattr(
        "app.services.recommendation_service.load_catalog",
        lambda: mock_catalog,
    )

    response = get_recommendations_from_text(
        query="Show me black smart watches for running",
        top_k=3,
    )

    assert response.response_type == "recommendation"
    assert response.user_query == "Show me black smart watches for running"
    assert response.parsed_query.category == "smart_watches"
    assert response.parsed_query.color == "black"
    assert len(response.products) == 1
    assert response.products[0].product.id == "watch-1"