from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field, model_validator


ChatResponseType = Literal[
    "general_chat",
    "recommendation",
    "image_search",
    "refinement",
    "comparison",
    "clarification",
    "error",
]


ChatIntentType = Literal[
    "general_chat",
    "text_recommendation",
    "image_search",
    "refinement",
    "comparison",
    "fallback",
]


class ChatContext(BaseModel):
    last_intent: ChatIntentType | None = None
    last_query: str | None = None
    last_category: str | None = None
    last_filters: dict[str, Any] = Field(default_factory=dict)
    last_product_ids: list[str] = Field(default_factory=list)
    last_source_type: Literal["text", "image"] | None = None


class ChatRequest(BaseModel):
    message: str | None = Field(
        default=None,
        description="User message for the commerce assistant.",
    )
    image_path: str | None = Field(
        default=None,
        description="Optional local image path for unified image-search requests.",
    )
    context: ChatContext | None = Field(
        default=None,
        description="Lightweight session context from the previous assistant turn.",
    )

    @model_validator(mode="after")
    def validate_input(self) -> "ChatRequest":
        has_message = bool(self.message and self.message.strip())
        has_image_path = bool(self.image_path and self.image_path.strip())

        if not has_message and not has_image_path:
            raise ValueError("Either message or image_path must be provided.")

        return self


class ChatProductResult(BaseModel):
    id: str
    title: str
    brand: str
    category: str
    price: float
    currency: str
    color: str
    rating: float
    image_path: str


class ChatResponseMeta(BaseModel):
    mode: Literal[
        "general_chat",
        "recommendation",
        "image_search",
        "refinement",
        "comparison",
        "clarification",
        "error",
    ]
    title: str
    category: str | None = None
    applied_filters: list[str] = Field(default_factory=list)
    result_count: int = 0
    source_type: Literal["text", "image"] | None = None
    fallback_used: bool = False
    fallback_reason: str | None = None
    based_on_previous_results: bool = False


class ChatResponse(BaseModel):
    response_type: ChatResponseType
    message: str
    products: list[ChatProductResult] = Field(default_factory=list)
    context: ChatContext = Field(default_factory=ChatContext)
    meta: ChatResponseMeta | None = None