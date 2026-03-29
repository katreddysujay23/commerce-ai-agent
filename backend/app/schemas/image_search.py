from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.product import Product


class ImageSearchResponseProduct(BaseModel):
    product: Product
    similarity_score: float = Field(
        ...,
        ge=0.0,
        description="Normalized similarity score for the matched catalog product.",
    )
    rank: int = Field(
        ...,
        ge=1,
        description="Rank position of the matched product in the image search results.",
    )


class ImageSearchResponse(BaseModel):
    message: str = Field(
        ...,
        description="User-facing explanation for the returned visual matches.",
    )
    results: list[ImageSearchResponseProduct] = Field(
        default_factory=list,
        description="Top visually similar catalog products.",
    )
    total_results: int = Field(
        ...,
        ge=0,
        description="Number of matched products returned.",
    )


class ImageSearchAgentResponse(BaseModel):
    response_type: Literal["image_search"] = "image_search"
    total_results: int = Field(
        ...,
        ge=0,
        description="Number of matched products returned.",
    )
    results: list[ImageSearchResponseProduct] = Field(
        default_factory=list,
        description="Top visually similar catalog products.",
    )
    assistant_message: str = Field(
        ...,
        description="Agent-friendly natural language summary of the image search result.",
    )