from app.schemas.product import Product
from app.schemas.recommendation import RecommendationRequest
from app.services.recommendation_service import get_recommendations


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


def test_get_recommendations_returns_ranked_results(monkeypatch) -> None:
    mock_catalog = [
        build_product(
            product_id="shoe-1",
            title="Black Runner Pro",
            brand="Nike",
            category="running_shoes",
            price=95.0,
            color="black",
            rating=4.7,
            review_count=400,
            attributes=["lightweight", "comfortable"],
            use_case_tags=["running"],
        ),
        build_product(
            product_id="shoe-2",
            title="Blue Runner",
            brand="Adidas",
            category="running_shoes",
            price=110.0,
            color="blue",
            rating=4.2,
            review_count=150,
            attributes=["comfortable"],
            use_case_tags=["running"],
        ),
    ]

    monkeypatch.setattr(
        "app.services.recommendation_service.load_catalog",
        lambda: mock_catalog,
    )

    request = RecommendationRequest(
        query="Recommend me black running shoes under $100",
        top_k=2,
    )

    response = get_recommendations(request)

    assert response.response_type == "recommendation"
    assert response.user_query == request.query
    assert response.total_candidates == 1
    assert len(response.products) == 1
    assert response.products[0].product.id == "shoe-1"
    assert "catalog" in response.assistant_message.lower()


def test_get_recommendations_returns_empty_result_cleanly(monkeypatch) -> None:
    mock_catalog = [
        build_product(
            product_id="bottle-1",
            title="Insulated Bottle",
            brand="Milton",
            category="water_bottles",
            price=30.0,
            color="blue",
            rating=4.1,
            review_count=90,
            attributes=["insulated"],
            use_case_tags=["hydration"],
        ),
    ]

    monkeypatch.setattr(
        "app.services.recommendation_service.load_catalog",
        lambda: mock_catalog,
    )

    request = RecommendationRequest(
        query="Show me black headphones under $50",
        top_k=3,
    )

    response = get_recommendations(request)

    assert response.total_candidates == 0
    assert len(response.products) == 0
    assert "could not find" in response.assistant_message.lower()