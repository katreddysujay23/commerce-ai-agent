from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.product import Product


class RecommendationRequest(BaseModel):
    query: str = Field(
        ...,
        min_length=1,
        description="Natural-language shopping query from the user.",
        examples=[
            "Recommend me running shoes under $100",
            "Show me black sports t-shirts for gym use",
        ],
    )
    top_k: int = Field(
        default=4,
        ge=1,
        le=5,
        description="Maximum number of recommendations to return.",
    )


class ParsedRecommendationQuery(BaseModel):
    intent_type: Literal["recommendation", "refinement", "comparison"] = "recommendation"
    category: str | None = None
    use_cases: list[str] = Field(default_factory=list)
    attributes: list[str] = Field(default_factory=list)
    color: str | None = None
    brand: str | None = None
    min_price: float | None = None
    max_price: float | None = None
    price_tier: Literal["budget", "premium"] | None = None
    sort_preference: Literal[
        "relevance",
        "price_low_to_high",
        "price_high_to_low",
        "rating",
    ] | None = None


class AppliedRecommendationFilters(BaseModel):
    category: str | None = None
    color: str | None = None
    brand: str | None = None
    min_price: float | None = None
    max_price: float | None = None


class RecommendedProduct(BaseModel):
    product: Product
    score: float = Field(..., description="Deterministic ranking score assigned by the backend.")
    match_reasons: list[str] = Field(
        default_factory=list,
        description="Human-readable reasons this product was recommended.",
    )


class RecommendationResponse(BaseModel):
    response_type: Literal["recommendation"] = "recommendation"
    user_query: str
    parsed_query: ParsedRecommendationQuery
    applied_filters: AppliedRecommendationFilters
    total_candidates: int = Field(
        ...,
        ge=0,
        description="Number of products remaining after filtering, before final top-k selection.",
    )
    products: list[RecommendedProduct] = Field(default_factory=list)
    assistant_message: str