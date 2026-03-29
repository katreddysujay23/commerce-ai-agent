from __future__ import annotations

from app.schemas.recommendation import (
    RecommendationRequest,
    RecommendationResponse,
)
from app.services.catalog_service import load_catalog
from app.services.query_parser_service import parse_recommendation_query
from app.services.recommendation_filter_service import filter_products
from app.services.recommendation_ranking_service import rank_products


def get_recommendations(request: RecommendationRequest) -> RecommendationResponse:
    return get_recommendations_from_text(
        query=request.query,
        top_k=request.top_k,
    )


def get_recommendations_from_text(
    query: str,
    top_k: int = 4,
) -> RecommendationResponse:
    catalog = load_catalog()
    parsed_query = parse_recommendation_query(query)

    filtered_products, applied_filters = filter_products(catalog, parsed_query)
    ranked_products = rank_products(filtered_products, parsed_query)
    top_products = ranked_products[:top_k]

    assistant_message = build_assistant_message(
        user_query=query,
        result_count=len(top_products),
    )

    return RecommendationResponse(
        user_query=query,
        parsed_query=parsed_query,
        applied_filters=applied_filters,
        total_candidates=len(filtered_products),
        products=top_products,
        assistant_message=assistant_message,
    )


def build_assistant_message(user_query: str, result_count: int) -> str:
    if result_count == 0:
        return (
            f"I could not find any catalog products matching '{user_query}'. "
            "Try changing the category, price range, color, or brand."
        )

    if result_count == 1:
        return f"I found 1 strong catalog match for '{user_query}'."

    return f"I found {result_count} catalog-backed recommendations for '{user_query}'."