from __future__ import annotations

import importlib
import inspect
import re
from typing import Any

from app.schemas.chat import ChatProductResult


class _RecommendationRequestShim:
    def __init__(self, query: str) -> None:
        self.query = query
        self.top_k = 10
        self.category = None
        self.brand = None
        self.color = None
        self.min_price = None
        self.max_price = None
        self.min_rating = None
        self.sort_by = None

    def __getattr__(self, name: str) -> Any:
        return None


class RecommendationChatAdapter:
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
        "teal",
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
        "daily",
    }

    CATEGORY_HINTS = {
        "running shoes": "running_shoes",
        "running shoe": "running_shoes",
        "shoes": "running_shoes",
        "shoe": "running_shoes",
        "sneakers": "running_shoes",
        "sneaker": "running_shoes",
        "backpacks": "backpacks",
        "backpack": "backpacks",
        "bags": "backpacks",
        "bag": "backpacks",
        "headphones": "headphones",
        "headphone": "headphones",
        "smart watches": "smart_watches",
        "smart watch": "smart_watches",
        "smartwatch": "smart_watches",
        "watch": "smart_watches",
        "watches": "smart_watches",
        "water bottles": "water_bottles",
        "water bottle": "water_bottles",
        "bottles": "water_bottles",
        "bottle": "water_bottles",
        "t-shirts": "sports_tshirts",
        "t-shirt": "sports_tshirts",
        "tshirts": "sports_tshirts",
        "tshirt": "sports_tshirts",
        "shirts": "sports_tshirts",
        "shirt": "sports_tshirts",
    }

    def get_recommendation_payload_for_chat(self, user_message: str) -> dict[str, Any]:
        parsed_preferences = self._extract_preferences(user_message)

        recommendation_result = self._call_recommendation_service(user_message)
        raw_products = self._extract_products(recommendation_result)

        chat_products: list[ChatProductResult] = []
        for raw_product in raw_products:
            normalized = self._normalize_product(raw_product)
            if normalized is not None:
                chat_products.append(normalized)

        filtered_products = self._apply_chat_level_filters(
            products=chat_products,
            preferences=parsed_preferences,
        )
        ranked_products = self._apply_chat_level_sorting(
            products=filtered_products,
            preferences=parsed_preferences,
        )[:5]

        assistant_message = self._build_assistant_message(
            user_message=user_message,
            products=ranked_products,
        )

        return {
            "assistant_message": assistant_message,
            "products": ranked_products,
        }

    def _call_recommendation_service(self, user_message: str) -> Any:
        module = importlib.import_module("app.services.recommendation_service")

        candidate_services = [
            ("RecommendationService", ["get_recommendations_for_agent", "get_recommendations", "recommend"]),
            ("RecommendationAgentReadyService", ["get_recommendations_for_agent", "get_recommendations", "recommend"]),
        ]

        for class_name, method_names in candidate_services:
            service_class = getattr(module, class_name, None)
            if service_class is None:
                continue

            service_instance = service_class()
            for method_name in method_names:
                method = getattr(service_instance, method_name, None)
                if method is None:
                    continue
                return self._invoke_callable(method, user_message)

        candidate_functions = [
            "get_recommendations_for_agent",
            "get_recommendations",
            "recommend",
        ]

        for function_name in candidate_functions:
            function = getattr(module, function_name, None)
            if function is None:
                continue
            return self._invoke_callable(function, user_message)

        raise RuntimeError(
            "Could not find a supported recommendation service entrypoint in app.services.recommendation_service"
        )

    def _invoke_callable(self, target: Any, user_message: str) -> Any:
        signature = inspect.signature(target)
        parameters = signature.parameters

        if not parameters:
            return target()

        if "query" in parameters:
            return target(query=user_message)

        if "user_query" in parameters:
            return target(user_query=user_message)

        if "request" in parameters:
            request_object = self._build_request_object(user_message)
            return target(request=request_object)

        first_parameter_name = next(iter(parameters))

        if first_parameter_name == "self":
            remaining_parameter_names = [name for name in parameters if name != "self"]
            if not remaining_parameter_names:
                return target()
            first_parameter_name = remaining_parameter_names[0]

        if first_parameter_name in {"request", "recommendation_request"}:
            request_object = self._build_request_object(user_message)
            return target(**{first_parameter_name: request_object})

        return target(**{first_parameter_name: user_message})

    @staticmethod
    def _build_request_object(user_message: str) -> _RecommendationRequestShim:
        return _RecommendationRequestShim(query=user_message)

    def _extract_products(self, recommendation_result: Any) -> list[Any]:
        if recommendation_result is None:
            return []

        if hasattr(recommendation_result, "model_dump"):
            recommendation_result = recommendation_result.model_dump()

        if isinstance(recommendation_result, list):
            return recommendation_result

        if isinstance(recommendation_result, dict):
            direct_keys = [
                "products",
                "recommendations",
                "results",
                "items",
                "matches",
            ]
            for key in direct_keys:
                value = recommendation_result.get(key)
                if isinstance(value, list):
                    return value

            nested_keys = [
                "data",
                "response",
                "payload",
            ]
            for nested_key in nested_keys:
                nested_value = recommendation_result.get(nested_key)
                if isinstance(nested_value, dict):
                    for key in direct_keys:
                        value = nested_value.get(key)
                        if isinstance(value, list):
                            return value

            return []

        attribute_names = [
            "products",
            "recommendations",
            "results",
            "items",
            "matches",
        ]
        for attribute_name in attribute_names:
            if not hasattr(recommendation_result, attribute_name):
                continue

            value = getattr(recommendation_result, attribute_name)

            if callable(value):
                continue

            if isinstance(value, list):
                return value

        return []

    def _normalize_product(self, raw_product: Any) -> ChatProductResult | None:
        if hasattr(raw_product, "model_dump"):
            raw_product = raw_product.model_dump()

        if not isinstance(raw_product, dict):
            raw_product = self._object_to_dict(raw_product)

        if not isinstance(raw_product, dict):
            return None

        if isinstance(raw_product.get("product"), dict):
            raw_product = raw_product["product"]

        product_id = self._first_present_value(
            raw_product,
            ["id", "product_id", "sku"],
        )
        title = self._first_present_value(
            raw_product,
            ["title", "name", "product_title"],
        )

        if not product_id or not title:
            return None

        price_value = self._first_present_value(raw_product, ["price", "current_price"], default=0.0)
        rating_value = self._first_present_value(raw_product, ["rating", "score"], default=0.0)

        return ChatProductResult(
            id=str(product_id).strip(),
            title=str(title).strip(),
            brand=str(self._first_present_value(raw_product, ["brand"], default="")).strip(),
            category=str(self._first_present_value(raw_product, ["category"], default="")).strip(),
            price=float(price_value or 0.0),
            currency=str(self._first_present_value(raw_product, ["currency"], default="USD")).strip(),
            color=str(self._first_present_value(raw_product, ["color"], default="")).strip(),
            rating=float(rating_value or 0.0),
            image_path=str(
                self._first_present_value(
                    raw_product,
                    ["image_path", "image", "image_url"],
                    default="",
                )
            ).strip(),
        )

    def _extract_preferences(self, user_message: str) -> dict[str, Any]:
        normalized_query = user_message.strip().lower()
        preferences: dict[str, Any] = {}

        max_price_match = re.search(r"\b(?:under|below|less than)\s+\$?(\d+)", normalized_query)
        if max_price_match:
            preferences["max_price"] = float(max_price_match.group(1))

        min_price_match = re.search(r"\b(?:over|above|more than)\s+\$?(\d+)", normalized_query)
        if min_price_match:
            preferences["min_price"] = float(min_price_match.group(1))

        for color in self.COLOR_TERMS:
            if re.search(rf"\b{re.escape(color)}\b", normalized_query):
                preferences["color"] = color
                break

        for use_case in self.USE_CASE_TERMS:
            if re.search(rf"\b{re.escape(use_case)}\b", normalized_query):
                preferences["use_case"] = use_case
                break

        for phrase, category in sorted(self.CATEGORY_HINTS.items(), key=lambda item: len(item[0]), reverse=True):
            if phrase in normalized_query:
                preferences["category"] = category
                break

        if "cheaper" in normalized_query or "less expensive" in normalized_query:
            preferences["sort_preference"] = "lower_price"
        elif "more expensive" in normalized_query:
            preferences["sort_preference"] = "higher_price"
        elif "better rating" in normalized_query or "highest rated" in normalized_query or "better rated" in normalized_query:
            preferences["sort_preference"] = "higher_rating"

        return preferences

    def _apply_chat_level_filters(
        self,
        *,
        products: list[ChatProductResult],
        preferences: dict[str, Any],
    ) -> list[ChatProductResult]:
        filtered = list(products)

        category = preferences.get("category")
        if category:
            category_filtered = [product for product in filtered if product.category == category]
            if category_filtered:
                filtered = category_filtered

        color = preferences.get("color")
        if color:
            color_filtered = [product for product in filtered if product.color.strip().lower() == color]
            if color_filtered:
                filtered = color_filtered

        max_price = preferences.get("max_price")
        if max_price is not None:
            max_price_filtered = [product for product in filtered if product.price <= float(max_price)]
            if max_price_filtered:
                filtered = max_price_filtered

        min_price = preferences.get("min_price")
        if min_price is not None:
            min_price_filtered = [product for product in filtered if product.price >= float(min_price)]
            if min_price_filtered:
                filtered = min_price_filtered

        return filtered

    def _apply_chat_level_sorting(
        self,
        *,
        products: list[ChatProductResult],
        preferences: dict[str, Any],
    ) -> list[ChatProductResult]:
        sort_preference = preferences.get("sort_preference")

        if sort_preference == "lower_price":
            return sorted(products, key=lambda product: (product.price, -product.rating))

        if sort_preference == "higher_price":
            return sorted(products, key=lambda product: (-product.price, -product.rating))

        if sort_preference == "higher_rating":
            return sorted(products, key=lambda product: (-product.rating, product.price))

        return sorted(products, key=lambda product: (-product.rating, product.price))

    def _build_assistant_message(
        self,
        user_message: str,
        products: list[ChatProductResult],
    ) -> str:
        if not products:
            return "I couldn’t find exact matches, but try adjusting your budget, color, or category slightly."

        category_text = products[0].category.replace("_", " ").strip() if products[0].category else "product"
        normalized_query = user_message.strip().lower()

        if self._looks_like_refinement_query(normalized_query):
            return f"Here are refined {category_text} options based on your updated preferences."

        return (
            f"I found {len(products)} strong {category_text} options that fit your request. "
            f"These are grounded in the catalog and ranked for relevance."
        )

    @staticmethod
    def _looks_like_refinement_query(query: str) -> bool:
        refinement_signals = {
            "only",
            "black",
            "white",
            "blue",
            "red",
            "green",
            "cheaper",
            "less",
            "more",
            "smaller",
            "larger",
            "rating",
            "rated",
            "better rated",
            "better rating",
            "color",
            "ones",
        }
        return any(signal in query for signal in refinement_signals)

    @staticmethod
    def _object_to_dict(raw_product: Any) -> dict[str, Any] | None:
        candidate_fields = [
            "id",
            "product_id",
            "sku",
            "title",
            "name",
            "product_title",
            "brand",
            "category",
            "price",
            "current_price",
            "currency",
            "color",
            "rating",
            "score",
            "image_path",
            "image",
            "image_url",
            "product",
        ]

        extracted: dict[str, Any] = {}
        for field in candidate_fields:
            if hasattr(raw_product, field):
                extracted[field] = getattr(raw_product, field)

        return extracted if extracted else None

    @staticmethod
    def _first_present_value(
        raw_product: dict[str, Any],
        field_names: list[str],
        default: Any = None,
    ) -> Any:
        for field_name in field_names:
            value = raw_product.get(field_name)
            if value is not None and value != "":
                return value
        return default