from app.schemas.product import Product
from app.schemas.recommendation import ParsedRecommendationQuery
from app.services.recommendation_ranking_service import rank_products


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


def test_rank_products_prefers_stronger_matches() -> None:
    products = [
        build_product(
            product_id="shoe-1",
            title="Black Running Shoe",
            brand="Nike",
            category="running_shoes",
            price=90.0,
            color="black",
            rating=4.7,
            review_count=420,
            attributes=["lightweight", "comfortable"],
            use_case_tags=["running"],
        ),
        build_product(
            product_id="shoe-2",
            title="Blue Running Shoe",
            brand="Adidas",
            category="running_shoes",
            price=95.0,
            color="blue",
            rating=4.2,
            review_count=180,
            attributes=["comfortable"],
            use_case_tags=["running"],
        ),
    ]

    parsed_query = ParsedRecommendationQuery(
        category="running_shoes",
        color="black",
        attributes=["lightweight"],
        use_cases=["running"],
        sort_preference="relevance",
    )

    ranked = rank_products(products, parsed_query)

    assert len(ranked) == 2
    assert ranked[0].product.id == "shoe-1"
    assert ranked[0].score > ranked[1].score
    assert len(ranked[0].match_reasons) > 0


def test_rank_products_supports_price_sorting() -> None:
    products = [
        build_product(
            product_id="bottle-1",
            title="Bottle A",
            brand="Milton",
            category="water_bottles",
            price=35.0,
            color="black",
            rating=4.3,
            review_count=100,
            attributes=["insulated"],
            use_case_tags=["hydration"],
        ),
        build_product(
            product_id="bottle-2",
            title="Bottle B",
            brand="Cello",
            category="water_bottles",
            price=25.0,
            color="blue",
            rating=4.1,
            review_count=90,
            attributes=["durable"],
            use_case_tags=["hydration"],
        ),
    ]

    parsed_query = ParsedRecommendationQuery(
        category="water_bottles",
        sort_preference="price_low_to_high",
    )

    ranked = rank_products(products, parsed_query)

    assert ranked[0].product.id == "bottle-2"
    assert ranked[1].product.id == "bottle-1"