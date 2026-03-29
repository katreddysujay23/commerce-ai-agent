from __future__ import annotations

from app.schemas.product import Product
from app.schemas.recommendation import AppliedRecommendationFilters, ParsedRecommendationQuery


def filter_products(
    products: list[Product],
    parsed_query: ParsedRecommendationQuery,
) -> tuple[list[Product], AppliedRecommendationFilters]:
    filtered_products = products[:]

    if parsed_query.category:
        filtered_products = [
            product for product in filtered_products
            if product.category == parsed_query.category
        ]

    if parsed_query.color:
        filtered_products = [
            product for product in filtered_products
            if product.color.strip().lower() == parsed_query.color.strip().lower()
        ]

    if parsed_query.brand:
        filtered_products = [
            product for product in filtered_products
            if product.brand.strip().lower() == parsed_query.brand.strip().lower()
        ]

    if parsed_query.min_price is not None:
        filtered_products = [
            product for product in filtered_products
            if product.price >= parsed_query.min_price
        ]

    if parsed_query.max_price is not None:
        filtered_products = [
            product for product in filtered_products
            if product.price <= parsed_query.max_price
        ]

    if parsed_query.use_cases:
        filtered_products = [
            product for product in filtered_products
            if has_any_overlap(product.use_case_tags, parsed_query.use_cases)
        ]

    if parsed_query.attributes:
        filtered_products = [
            product for product in filtered_products
            if has_any_overlap(product.attributes, parsed_query.attributes)
        ]

    applied_filters = AppliedRecommendationFilters(
        category=parsed_query.category,
        color=parsed_query.color,
        brand=parsed_query.brand,
        min_price=parsed_query.min_price,
        max_price=parsed_query.max_price,
    )

    return filtered_products, applied_filters


def has_any_overlap(product_values: list[str], requested_values: list[str]) -> bool:
    normalized_product_values = {normalize_value(value) for value in product_values}
    normalized_requested_values = {normalize_value(value) for value in requested_values}

    return bool(normalized_product_values & normalized_requested_values)


def normalize_value(value: str) -> str:
    return value.strip().lower().replace("-", "_").replace(" ", "_")