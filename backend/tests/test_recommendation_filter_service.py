from app.schemas.product import Product
from app.schemas.recommendation import ParsedRecommendationQuery
from app.services.recommendation_filter_service import filter_products


def build_product(
    *,
    product_id: str,
    title: str,
    brand: str,
    category: str,
    price: float,
    color: str,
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
        rating=4.4,
        review_count=120,
        inventory_status="in_stock",
        image_path=f"backend/data/product_images/{product_id}.jpg",
    )


def test_filter_products_by_category_color_and_price() -> None:
    products = [
        build_product(
            product_id="shoe-1",
            title="Black Runner",
            brand="Nike",
            category="running_shoes",
            price=90.0,
            color="black",
            attributes=["lightweight", "comfortable"],
            use_case_tags=["running"],
        ),
        build_product(
            product_id="shoe-2",
            title="Blue Runner",
            brand="Adidas",
            category="running_shoes",
            price=120.0,
            color="blue",
            attributes=["comfortable"],
            use_case_tags=["running"],
        ),
        build_product(
            product_id="bag-1",
            title="Travel Backpack",
            brand="Wildcraft",
            category="backpacks",
            price=80.0,
            color="black",
            attributes=["durable"],
            use_case_tags=["travel"],
        ),
    ]

    parsed_query = ParsedRecommendationQuery(
        category="running_shoes",
        color="black",
        max_price=100.0,
    )

    filtered_products, applied_filters = filter_products(products, parsed_query)

    assert len(filtered_products) == 1
    assert filtered_products[0].id == "shoe-1"
    assert applied_filters.category == "running_shoes"
    assert applied_filters.color == "black"
    assert applied_filters.max_price == 100.0


def test_filter_products_by_use_case_and_attribute() -> None:
    products = [
        build_product(
            product_id="headphone-1",
            title="Wireless ANC Headphones",
            brand="Sony",
            category="headphones",
            price=150.0,
            color="black",
            attributes=["wireless", "noise_cancelling"],
            use_case_tags=["travel"],
        ),
        build_product(
            product_id="headphone-2",
            title="Basic Wired Headphones",
            brand="JBL",
            category="headphones",
            price=60.0,
            color="white",
            attributes=["durable"],
            use_case_tags=["office"],
        ),
    ]

    parsed_query = ParsedRecommendationQuery(
        category="headphones",
        attributes=["wireless"],
        use_cases=["travel"],
    )

    filtered_products, _ = filter_products(products, parsed_query)

    assert len(filtered_products) == 1
    assert filtered_products[0].id == "headphone-1"