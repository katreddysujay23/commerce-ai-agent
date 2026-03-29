from __future__ import annotations

from app.schemas.product import Product
from app.schemas.recommendation import ParsedRecommendationQuery, RecommendedProduct


def rank_products(
    products: list[Product],
    parsed_query: ParsedRecommendationQuery,
) -> list[RecommendedProduct]:
    ranked_products: list[RecommendedProduct] = []

    for product in products:
        score = 0.0
        match_reasons: list[str] = []

        if parsed_query.category and product.category == parsed_query.category:
            score += 30.0
            match_reasons.append("Matches requested category")

        if parsed_query.color and product.color.strip().lower() == parsed_query.color.strip().lower():
            score += 10.0
            match_reasons.append(f"Matches requested color: {parsed_query.color}")

        if parsed_query.brand and product.brand.strip().lower() == parsed_query.brand.strip().lower():
            score += 12.0
            match_reasons.append(f"Matches requested brand: {parsed_query.brand}")

        use_case_matches = get_overlap(product.use_case_tags, parsed_query.use_cases)
        if use_case_matches:
            score += 8.0 * len(use_case_matches)
            match_reasons.append(
                f"Supports use case: {', '.join(use_case_matches)}"
            )

        attribute_matches = get_overlap(product.attributes, parsed_query.attributes)
        if attribute_matches:
            score += 6.0 * len(attribute_matches)
            match_reasons.append(
                f"Matches attributes: {', '.join(attribute_matches)}"
            )

        score += min(product.rating * 5.0, 25.0)
        score += min(product.review_count / 100.0, 10.0)

        if parsed_query.price_tier == "budget":
            if product.price <= 75:
                score += 12.0
                match_reasons.append("Fits budget-friendly preference")
            elif product.price <= 120:
                score += 6.0

        if parsed_query.price_tier == "premium":
            if product.price >= 120:
                score += 10.0
                match_reasons.append("Fits premium preference")

        ranked_products.append(
            RecommendedProduct(
                product=product,
                score=round(score, 2),
                match_reasons=match_reasons,
            )
        )

    return sort_ranked_products(ranked_products, parsed_query.sort_preference)


def sort_ranked_products(
    ranked_products: list[RecommendedProduct],
    sort_preference: str | None,
) -> list[RecommendedProduct]:
    if sort_preference == "price_low_to_high":
        return sorted(
            ranked_products,
            key=lambda item: (item.product.price, -item.score),
        )

    if sort_preference == "price_high_to_low":
        return sorted(
            ranked_products,
            key=lambda item: (-item.product.price, -item.score),
        )

    if sort_preference == "rating":
        return sorted(
            ranked_products,
            key=lambda item: (-item.product.rating, -item.product.review_count, -item.score),
        )

    return sorted(
        ranked_products,
        key=lambda item: (-item.score, -item.product.rating, -item.product.review_count),
    )


def get_overlap(product_values: list[str], requested_values: list[str]) -> list[str]:
    normalized_to_original = {
        normalize_value(value): value for value in product_values
    }
    requested_normalized = {normalize_value(value) for value in requested_values}

    overlap_keys = normalized_to_original.keys() & requested_normalized

    return [normalized_to_original[key] for key in overlap_keys]


def normalize_value(value: str) -> str:
    return value.strip().lower().replace("-", "_").replace(" ", "_")