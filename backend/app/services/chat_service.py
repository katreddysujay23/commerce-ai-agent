from __future__ import annotations

import re
from typing import Any

from app.schemas.chat import ChatContext, ChatRequest, ChatResponse, ChatResponseMeta
from app.services.image_search_chat_adapter import ImageSearchChatAdapter
from app.services.llm_service import LLMService
from app.services.recommendation_chat_adapter import RecommendationChatAdapter


class ChatService:
    RECOMMENDATION_KEYWORDS = {
        "recommend",
        "suggest",
        "looking for",
        "need",
        "show me",
        "find me",
        "give me",
        "best",
        "budget",
        "under",
        "top",
        "good for",
    }

    REFINEMENT_KEYWORDS = {
        "only",
        "cheaper",
        "more expensive",
        "different color",
        "another color",
        "smaller",
        "larger",
        "better rating",
        "better rated",
        "less expensive",
        "similar",
        "something else",
        "refine",
        "narrow",
        "black",
        "white",
        "blue",
        "red",
        "green",
        "yellow",
        "grey",
        "gray",
        "brown",
        "pink",
        "purple",
        "orange",
        "beige",
        "gold",
        "silver",
        "under",
        "below",
        "above",
        "over",
        "less",
        "more",
        "rated",
        "rating",
        "color",
        "ones",
    }

    COMPARISON_KEYWORDS = {
        "compare",
        "comparison",
        "vs",
        "versus",
        "difference between",
        "which is better",
        "which one is better",
        "which should i pick",
        "better option",
    }

    GREETING_KEYWORDS = {
        "hi",
        "hello",
        "hey",
        "good morning",
        "good afternoon",
        "good evening",
    }

    SUPPORTED_CATALOG_TERMS = {
        "tshirt",
        "tshirts",
        "t-shirt",
        "t-shirts",
        "shirt",
        "shirts",
        "sports tshirt",
        "sports t-shirt",
        "casual tshirt",
        "casual t-shirt",
        "shoe",
        "shoes",
        "running shoe",
        "running shoes",
        "sneaker",
        "sneakers",
        "backpack",
        "backpacks",
        "bag",
        "bags",
        "headphone",
        "headphones",
        "smart watch",
        "smartwatch",
        "smart watches",
        "smartwatches",
        "watch",
        "watches",
        "water bottle",
        "water bottles",
        "bottle",
        "bottles",
    }

    UNSUPPORTED_PRODUCT_TERMS = {
        "refrigerator",
        "fridge",
        "microwave",
        "washing machine",
        "dishwasher",
        "television",
        "tv",
        "sofa",
        "couch",
        "bed",
        "mattress",
        "table",
        "chair",
        "car",
        "bike",
    }

    COLOR_TERMS = {
        "black",
        "white",
        "blue",
        "red",
        "green",
        "yellow",
        "grey",
        "gray",
        "brown",
        "pink",
        "purple",
        "orange",
        "beige",
        "gold",
        "silver",
        "navy",
        "charcoal",
        "olive",
    }

    USE_CASE_TERMS = {
        "running",
        "sports",
        "gym",
        "college",
        "travel",
        "office",
        "work",
        "casual",
        "outdoor",
        "commuting",
        "commute",
        "fitness",
        "daily use",
        "daily",
    }

    def __init__(self) -> None:
        self.recommendation_adapter = RecommendationChatAdapter()
        self.image_search_adapter = ImageSearchChatAdapter()
        self.llm_service = LLMService()

    def handle_text_message(self, request: ChatRequest) -> ChatResponse:
        existing_context = request.context or ChatContext()

        if request.image_path:
            return self._handle_image_search(
                image_path=request.image_path.strip(),
                message=(request.message or "").strip(),
                existing_context=existing_context,
            )

        message = (request.message or "").strip()
        normalized_message = self._normalize(message)

        intent = self._detect_intent(
            normalized_message=normalized_message,
            previous_context=existing_context,
        )

        if intent == "comparison":
            return self._handle_comparison(
                message=message,
                existing_context=existing_context,
            )

        if intent == "refinement":
            return self._handle_refinement(
                message=message,
                existing_context=existing_context,
            )

        if self._looks_like_out_of_catalog_request(normalized_message):
            return self._build_out_of_scope_response(
                message=message,
                existing_context=existing_context,
            )

        if self._looks_like_vague_shopping_request(normalized_message):
            return self._build_vague_shopping_response(
                message=message,
                existing_context=existing_context,
            )

        if intent == "text_recommendation":
            return self._handle_text_recommendation(
                message=message,
                existing_context=existing_context,
            )

        general_chat_message = self.llm_service.generate_general_chat_response(message)
        fallback_message = self._build_default_general_chat_message(message)

        return ChatResponse(
            response_type="general_chat",
            message=general_chat_message or fallback_message,
            products=[],
            context=ChatContext(
                last_intent="general_chat",
                last_query=message,
                last_category=existing_context.last_category,
                last_filters={},
                last_product_ids=existing_context.last_product_ids,
                last_source_type="text",
            ),
            meta=ChatResponseMeta(
                mode="general_chat",
                title="General shopping assistant response",
                category=existing_context.last_category,
                applied_filters=[],
                result_count=0,
                source_type="text",
                fallback_used=not bool(general_chat_message),
                fallback_reason=(
                    "OpenAI response generation unavailable. Used default assistant reply."
                    if not general_chat_message
                    else None
                ),
                based_on_previous_results=False,
            ),
        )

    def _handle_text_recommendation(
        self,
        message: str,
        existing_context: ChatContext,
    ) -> ChatResponse:
        inferred_filters = self._extract_filters_from_message(message)
        recommendation_payload = self.recommendation_adapter.get_recommendation_payload_for_chat(message)
        products = recommendation_payload["products"]

        if not products:
            return ChatResponse(
                response_type="clarification",
                message=(
                    "I could not find matching items in the current catalog for that request. "
                    "Try asking for running shoes, backpacks, headphones, smart watches, water bottles, or t-shirts."
                ),
                products=[],
                context=ChatContext(
                    last_intent="text_recommendation",
                    last_query=message,
                    last_category=None,
                    last_filters=inferred_filters,
                    last_product_ids=[],
                    last_source_type="text",
                ),
                meta=ChatResponseMeta(
                    mode="clarification",
                    title="No catalog recommendation results",
                    category=None,
                    applied_filters=self._format_filters_for_meta(inferred_filters),
                    result_count=0,
                    source_type="text",
                    fallback_used=False,
                    fallback_reason="No catalog-grounded products matched the request.",
                    based_on_previous_results=False,
                ),
            )

        category = products[0].category if products else None
        llm_message = self.llm_service.generate_grounded_product_response(
            mode="recommendation",
            user_message=message,
            products=products,
            applied_filters=inferred_filters,
            based_on_previous_results=False,
        )
        fallback_message = "Here are catalog-grounded recommendations based on your request."

        return ChatResponse(
            response_type="recommendation",
            message=llm_message or fallback_message,
            products=products,
            context=ChatContext(
                last_intent="text_recommendation",
                last_query=message,
                last_category=category,
                last_filters=inferred_filters,
                last_product_ids=[product.id for product in products],
                last_source_type="text",
            ),
            meta=ChatResponseMeta(
                mode="recommendation",
                title="Catalog recommendation results",
                category=category,
                applied_filters=self._format_filters_for_meta(inferred_filters),
                result_count=len(products),
                source_type="text",
                fallback_used=not bool(llm_message),
                fallback_reason=(
                    "OpenAI response generation unavailable. Used default recommendation summary."
                    if not llm_message
                    else None
                ),
                based_on_previous_results=False,
            ),
        )

    def _handle_refinement(
        self,
        message: str,
        existing_context: ChatContext,
    ) -> ChatResponse:
        if not existing_context.last_category:
            return ChatResponse(
                response_type="clarification",
                message=(
                    "I need an earlier recommendation or image-search context before I can refine results."
                ),
                products=[],
                context=ChatContext(
                    last_intent="refinement",
                    last_query=message,
                    last_category=existing_context.last_category,
                    last_filters=existing_context.last_filters,
                    last_product_ids=existing_context.last_product_ids,
                    last_source_type=existing_context.last_source_type,
                ),
                meta=ChatResponseMeta(
                    mode="clarification",
                    title="Refinement needs prior context",
                    category=existing_context.last_category,
                    applied_filters=self._format_filters_for_meta(existing_context.last_filters),
                    result_count=0,
                    source_type=existing_context.last_source_type,
                    fallback_used=False,
                    fallback_reason="No prior category context was available.",
                    based_on_previous_results=False,
                ),
            )

        category_text = existing_context.last_category.replace("_", " ")
        refinement_query = f"{category_text} {message}".strip()
        inferred_filters = self._extract_filters_from_message(message)
        merged_filters = self._merge_filters(existing_context.last_filters, inferred_filters)

        recommendation_payload = self.recommendation_adapter.get_recommendation_payload_for_chat(refinement_query)
        products = recommendation_payload["products"]

        if not products:
            return ChatResponse(
                response_type="clarification",
                message=(
                    f"I could not find refined matches within {category_text}. "
                    "Try changing the color, budget, or use case."
                ),
                products=[],
                context=ChatContext(
                    last_intent="refinement",
                    last_query=refinement_query,
                    last_category=existing_context.last_category,
                    last_filters=merged_filters,
                    last_product_ids=[],
                    last_source_type=existing_context.last_source_type,
                ),
                meta=ChatResponseMeta(
                    mode="clarification",
                    title="No refinement results",
                    category=existing_context.last_category,
                    applied_filters=self._format_filters_for_meta(merged_filters),
                    result_count=0,
                    source_type=existing_context.last_source_type,
                    fallback_used=False,
                    fallback_reason="No catalog-grounded products matched the refinement.",
                    based_on_previous_results=True,
                ),
            )

        category = products[0].category if products else existing_context.last_category
        llm_message = self.llm_service.generate_grounded_product_response(
            mode="refinement",
            user_message=message,
            products=products,
            applied_filters=merged_filters,
            based_on_previous_results=True,
        )
        fallback_message = f"I refined the results within {category_text} based on your follow-up."

        return ChatResponse(
            response_type="refinement",
            message=llm_message or fallback_message,
            products=products,
            context=ChatContext(
                last_intent="refinement",
                last_query=refinement_query,
                last_category=category,
                last_filters=merged_filters,
                last_product_ids=[product.id for product in products],
                last_source_type=existing_context.last_source_type or "text",
            ),
            meta=ChatResponseMeta(
                mode="refinement",
                title="Refined recommendation results",
                category=category,
                applied_filters=self._format_filters_for_meta(merged_filters),
                result_count=len(products),
                source_type=existing_context.last_source_type or "text",
                fallback_used=not bool(llm_message),
                fallback_reason=(
                    "OpenAI response generation unavailable. Used default refinement summary."
                    if not llm_message
                    else None
                ),
                based_on_previous_results=True,
            ),
        )

    def _handle_image_search(
        self,
        image_path: str,
        message: str,
        existing_context: ChatContext,
    ) -> ChatResponse:
        inferred_filters = self._extract_filters_from_message(message)
        image_search_payload = self.image_search_adapter.get_image_search_payload_for_chat(image_path)
        products = image_search_payload["products"]

        if not products:
            return ChatResponse(
                response_type="clarification",
                message="I could not find catalog-grounded image matches for that image.",
                products=[],
                context=ChatContext(
                    last_intent="image_search",
                    last_query=message or image_path,
                    last_category=existing_context.last_category,
                    last_filters=inferred_filters,
                    last_product_ids=[],
                    last_source_type="image",
                ),
                meta=ChatResponseMeta(
                    mode="clarification",
                    title="No image matches found",
                    category=existing_context.last_category,
                    applied_filters=self._format_filters_for_meta(inferred_filters),
                    result_count=0,
                    source_type="image",
                    fallback_used=False,
                    fallback_reason="No catalog-grounded visual matches were returned.",
                    based_on_previous_results=False,
                ),
            )

        category = products[0].category if products else existing_context.last_category
        llm_message = self.llm_service.generate_grounded_product_response(
            mode="image_search",
            user_message=message or "Find visually similar catalog items for this image.",
            products=products,
            applied_filters=inferred_filters,
            based_on_previous_results=False,
        )
        fallback_message = "I found catalog-grounded visual matches for your image."

        return ChatResponse(
            response_type="image_search",
            message=llm_message or fallback_message,
            products=products,
            context=ChatContext(
                last_intent="image_search",
                last_query=message or image_path,
                last_category=category,
                last_filters=inferred_filters,
                last_product_ids=[product.id for product in products],
                last_source_type="image",
            ),
            meta=ChatResponseMeta(
                mode="image_search",
                title="Visual catalog matches",
                category=category,
                applied_filters=self._format_filters_for_meta(inferred_filters),
                result_count=len(products),
                source_type="image",
                fallback_used=not bool(llm_message),
                fallback_reason=(
                    "OpenAI response generation unavailable. Used default image-search summary."
                    if not llm_message
                    else None
                ),
                based_on_previous_results=False,
            ),
        )

    def _handle_comparison(
        self,
        message: str,
        existing_context: ChatContext,
    ) -> ChatResponse:
        if not existing_context.last_product_ids:
            return ChatResponse(
                response_type="clarification",
                message=(
                    "I can compare products after I have shown you a result set. "
                    "Ask for recommendations first, then compare the first two."
                ),
                products=[],
                context=ChatContext(
                    last_intent="comparison",
                    last_query=message,
                    last_category=existing_context.last_category,
                    last_filters=existing_context.last_filters,
                    last_product_ids=existing_context.last_product_ids,
                    last_source_type=existing_context.last_source_type,
                ),
                meta=ChatResponseMeta(
                    mode="clarification",
                    title="Comparison needs prior results",
                    category=existing_context.last_category,
                    applied_filters=self._format_filters_for_meta(existing_context.last_filters),
                    result_count=0,
                    source_type=existing_context.last_source_type,
                    fallback_used=False,
                    fallback_reason="No prior result set was available for comparison.",
                    based_on_previous_results=False,
                ),
            )

        return ChatResponse(
            response_type="clarification",
            message=(
                "I understand this as a comparison request. "
                "Comparison handling is detected correctly, and the next step is to add the final grounded comparison summary."
            ),
            products=[],
            context=ChatContext(
                last_intent="comparison",
                last_query=message,
                last_category=existing_context.last_category,
                last_filters=existing_context.last_filters,
                last_product_ids=existing_context.last_product_ids,
                last_source_type=existing_context.last_source_type,
            ),
            meta=ChatResponseMeta(
                mode="clarification",
                title="Comparison request detected",
                category=existing_context.last_category,
                applied_filters=self._format_filters_for_meta(existing_context.last_filters),
                result_count=0,
                source_type=existing_context.last_source_type,
                fallback_used=False,
                fallback_reason=None,
                based_on_previous_results=True,
            ),
        )

    def _build_out_of_scope_response(
        self,
        message: str,
        existing_context: ChatContext,
    ) -> ChatResponse:
        llm_message = self.llm_service.generate_general_chat_response(
            (
                f"{message}\n\n"
                "Tell the user that this catalog currently supports only t-shirts, running shoes, "
                "backpacks, headphones, smart watches, and water bottles. "
                "Suggest one or two supported directions."
            )
        )
        fallback_message = (
            "I can only recommend items from the current catalog right now: t-shirts, running shoes, "
            "backpacks, headphones, smart watches, and water bottles. "
            "Ask for one of those categories and I’ll help you choose."
        )

        return ChatResponse(
            response_type="clarification",
            message=llm_message or fallback_message,
            products=[],
            context=ChatContext(
                last_intent="fallback",
                last_query=message,
                last_category=existing_context.last_category,
                last_filters={},
                last_product_ids=existing_context.last_product_ids,
                last_source_type="text",
            ),
            meta=ChatResponseMeta(
                mode="clarification",
                title="Request outside current catalog scope",
                category=None,
                applied_filters=[],
                result_count=0,
                source_type="text",
                fallback_used=not bool(llm_message),
                fallback_reason=(
                    "OpenAI response generation unavailable. Used default out-of-scope reply."
                    if not llm_message
                    else None
                ),
                based_on_previous_results=False,
            ),
        )

    def _build_vague_shopping_response(
        self,
        message: str,
        existing_context: ChatContext,
    ) -> ChatResponse:
        llm_message = self.llm_service.generate_general_chat_response(
            (
                f"{message}\n\n"
                "Guide the user to provide category, use case, or budget. "
                "Mention examples like running shoes under $100, travel headphones, or black backpacks for college."
            )
        )
        fallback_message = (
            "I can help with that. Tell me a category, use case, or budget—for example "
            "'running shoes under $100', 'travel headphones', or 'black backpacks for college'."
        )

        return ChatResponse(
            response_type="clarification",
            message=llm_message or fallback_message,
            products=[],
            context=ChatContext(
                last_intent="fallback",
                last_query=message,
                last_category=existing_context.last_category,
                last_filters={},
                last_product_ids=existing_context.last_product_ids,
                last_source_type="text",
            ),
            meta=ChatResponseMeta(
                mode="clarification",
                title="More detail needed",
                category=None,
                applied_filters=[],
                result_count=0,
                source_type="text",
                fallback_used=not bool(llm_message),
                fallback_reason=(
                    "OpenAI response generation unavailable. Used default clarification reply."
                    if not llm_message
                    else None
                ),
                based_on_previous_results=False,
            ),
        )

    def _detect_intent(
        self,
        normalized_message: str,
        previous_context: ChatContext,
    ) -> str:
        has_prior_results = bool(previous_context.last_product_ids)

        if self._looks_like_comparison(normalized_message, has_prior_results):
            return "comparison"

        if has_prior_results and self._looks_like_refinement(normalized_message):
            return "refinement"

        if self._looks_like_explicit_new_recommendation_request(
            normalized_message=normalized_message,
            previous_context=previous_context,
        ):
            return "text_recommendation"

        if self._contains_phrase(normalized_message, self.RECOMMENDATION_KEYWORDS):
            return "text_recommendation"

        if self._looks_like_price_filtered_shopping_query(normalized_message):
            return "text_recommendation"

        if self._is_greeting(normalized_message):
            return "general_chat"

        return "general_chat"

    @staticmethod
    def _normalize(message: str) -> str:
        return re.sub(r"\s+", " ", message.strip().lower())

    @staticmethod
    def _contains_phrase(message: str, phrases: set[str]) -> bool:
        return any(phrase in message for phrase in phrases)

    def _is_greeting(self, message: str) -> bool:
        return message in self.GREETING_KEYWORDS

    def _looks_like_comparison(self, message: str, has_prior_results: bool) -> bool:
        if self._contains_phrase(message, self.COMPARISON_KEYWORDS):
            return True

        if not has_prior_results:
            return False

        soft_comparison_patterns = [
            r"\bwhich one\b",
            r"\bwhich is better\b",
            r"\bwhich one is better\b",
            r"\bbetter one\b",
            r"\bfirst two\b",
            r"\bthese two\b",
        ]
        return any(re.search(pattern, message) for pattern in soft_comparison_patterns)

    def _looks_like_refinement(self, message: str) -> bool:
        if not message:
            return False

        if self._contains_phrase(message, self.REFINEMENT_KEYWORDS):
            return True

        tokens = set(re.findall(r"[a-z0-9$]+", message))

        if "only" in tokens:
            return True

        if "ones" in tokens:
            return True

        if tokens & self.COLOR_TERMS:
            return True

        if re.search(r"\b(under|below|over|above)\s+\$?\d+", message):
            return True

        if re.search(r"\b(more|less)\s+\w+", message):
            return True

        return False

    def _looks_like_explicit_new_recommendation_request(
        self,
        normalized_message: str,
        previous_context: ChatContext,
    ) -> bool:
        if not normalized_message:
            return False

        has_supported_catalog_target = self._message_mentions_supported_catalog_target(normalized_message)
        has_recommendation_phrase = self._contains_phrase(normalized_message, self.RECOMMENDATION_KEYWORDS)
        has_price_pattern = bool(re.search(r"\bunder\s+\$?\d+", normalized_message))

        if has_supported_catalog_target and (has_recommendation_phrase or has_price_pattern):
            return True

        previous_category = (previous_context.last_category or "").replace("_", " ").strip().lower()
        if previous_category and has_supported_catalog_target and previous_category not in normalized_message:
            return True

        return False

    def _message_mentions_supported_catalog_target(self, message: str) -> bool:
        return any(term in message for term in self.SUPPORTED_CATALOG_TERMS)

    def _looks_like_out_of_catalog_request(self, message: str) -> bool:
        has_recommendation_phrase = self._contains_phrase(message, self.RECOMMENDATION_KEYWORDS)
        has_unsupported_term = any(term in message for term in self.UNSUPPORTED_PRODUCT_TERMS)
        return has_recommendation_phrase and has_unsupported_term

    def _looks_like_vague_shopping_request(self, message: str) -> bool:
        if not message:
            return False

        vague_patterns = {
            "recommend something",
            "show me something",
            "i need something",
            "find something",
            "suggest something",
            "recommend anything",
        }

        if any(pattern in message for pattern in vague_patterns):
            return True

        has_recommendation_phrase = self._contains_phrase(message, self.RECOMMENDATION_KEYWORDS)
        has_supported_catalog_target = self._message_mentions_supported_catalog_target(message)
        has_use_case = any(term in message for term in self.USE_CASE_TERMS)
        has_price_pattern = bool(re.search(r"\b(?:under|below|over|above|less than|more than)\s+\$?\d+", message))

        return has_recommendation_phrase and not (
            has_supported_catalog_target or has_use_case or has_price_pattern
        )

    @staticmethod
    def _looks_like_price_filtered_shopping_query(message: str) -> bool:
        supported_terms = [
            "tshirt",
            "tshirts",
            "t-shirt",
            "t-shirts",
            "shirt",
            "shirts",
            "shoe",
            "shoes",
            "sneaker",
            "sneakers",
            "backpack",
            "backpacks",
            "bag",
            "bags",
            "headphone",
            "headphones",
            "watch",
            "watches",
            "smart watch",
            "smartwatch",
            "bottle",
            "bottles",
            "water bottle",
            "water bottles",
        ]
        has_under_pattern = bool(re.search(r"\bunder\s+\$?\d+", message))
        has_for_pattern = "for " in message
        has_supported_term = any(term in message for term in supported_terms)
        return has_supported_term and (has_under_pattern or has_for_pattern)

    def _extract_filters_from_message(self, message: str) -> dict[str, Any]:
        normalized_message = self._normalize(message)
        filters: dict[str, Any] = {}

        price_under_match = re.search(r"\b(?:under|below|less than)\s+\$?(\d+)", normalized_message)
        if price_under_match:
            filters["max_price"] = int(price_under_match.group(1))

        price_over_match = re.search(r"\b(?:over|above|more than)\s+\$?(\d+)", normalized_message)
        if price_over_match:
            filters["min_price"] = int(price_over_match.group(1))

        detected_colors = [
            color
            for color in self.COLOR_TERMS
            if re.search(rf"\b{re.escape(color)}\b", normalized_message)
        ]
        if detected_colors:
            filters["color"] = detected_colors[0]

        detected_use_cases = [
            use_case
            for use_case in self.USE_CASE_TERMS
            if re.search(rf"\b{re.escape(use_case)}\b", normalized_message)
        ]
        if detected_use_cases:
            filters["use_case"] = detected_use_cases[0]

        if "cheaper" in normalized_message or "less expensive" in normalized_message:
            filters["sort_preference"] = "lower_price"

        if "more expensive" in normalized_message:
            filters["sort_preference"] = "higher_price"

        if (
            "better rating" in normalized_message
            or "highest rated" in normalized_message
            or "better rated" in normalized_message
        ):
            filters["sort_preference"] = "higher_rating"

        return filters

    @staticmethod
    def _merge_filters(
        existing_filters: dict[str, Any],
        new_filters: dict[str, Any],
    ) -> dict[str, Any]:
        merged = dict(existing_filters)
        merged.update(new_filters)
        return merged

    def _format_filters_for_meta(self, filters: dict[str, Any]) -> list[str]:
        formatted_filters: list[str] = []

        if "max_price" in filters:
            formatted_filters.append(f"Under ${filters['max_price']}")

        if "min_price" in filters:
            formatted_filters.append(f"Over ${filters['min_price']}")

        if "color" in filters:
            formatted_filters.append(f"Color: {self._pretty_value(str(filters['color']))}")

        if "use_case" in filters:
            formatted_filters.append(f"Use case: {self._pretty_value(str(filters['use_case']))}")

        if "sort_preference" in filters:
            sort_map = {
                "lower_price": "Prioritized lower price",
                "higher_price": "Prioritized higher price",
                "higher_rating": "Prioritized higher rating",
            }
            formatted_filters.append(
                sort_map.get(
                    str(filters["sort_preference"]),
                    self._pretty_value(str(filters["sort_preference"])),
                )
            )

        return formatted_filters

    @staticmethod
    def _pretty_value(value: str) -> str:
        return value.replace("_", " ").strip().title()

    @staticmethod
    def _build_default_general_chat_message(message: str) -> str:
        normalized = message.strip().lower()

        if normalized in {"hi", "hello", "hey", "good morning", "good afternoon", "good evening"}:
            return (
                "Hi — I’m your commerce assistant. I can help you explore the catalog, "
                "recommend products, and find visually similar items from an uploaded image."
            )

        if "what can you do" in normalized or "what are you" in normalized:
            return (
                "I can help you shop from the catalog in three main ways: answer shopping questions, "
                "recommend products from text, and find visually similar items from an uploaded image."
            )

        if "gym" in normalized and "help me shop" in normalized:
            return (
                "Yes — I can help with gym-oriented shopping. "
                "You can ask for things like running shoes, sports t-shirts, headphones, smart watches, or water bottles."
            )

        return (
            "I can help with catalog-grounded product discovery, recommendations, "
            "and image-based product search. Tell me what you want to shop for."
        )