from __future__ import annotations

from typing import Any

from app.schemas.chat import ChatProductResult
from app.services.image_search_service import get_image_search_service


class ImageSearchChatAdapter:
    def get_image_search_payload_for_chat(self, image_path: str) -> dict[str, Any]:
        image_search_service = get_image_search_service()
        image_search_result = image_search_service.search_similar_products_agent_ready(
            image_path=image_path,
            top_k=5,
        )

        raw_products = self._extract_products(image_search_result)
        assistant_message = self._extract_assistant_message(image_search_result)

        chat_products: list[ChatProductResult] = []
        for raw_product in raw_products[:5]:
            normalized = self._normalize_product(raw_product)
            if normalized is not None:
                chat_products.append(normalized)

        return {
            "assistant_message": assistant_message,
            "products": chat_products,
        }

    def _extract_assistant_message(self, image_search_result: Any) -> str | None:
        if image_search_result is None:
            return None

        if hasattr(image_search_result, "assistant_message"):
            value = getattr(image_search_result, "assistant_message")
            if isinstance(value, str) and value.strip():
                return value.strip()

        if hasattr(image_search_result, "model_dump"):
            image_search_result = image_search_result.model_dump()

        if isinstance(image_search_result, dict):
            value = image_search_result.get("assistant_message")
            if isinstance(value, str) and value.strip():
                return value.strip()

        return None

    def _extract_products(self, image_search_result: Any) -> list[Any]:
        if image_search_result is None:
            return []

        if hasattr(image_search_result, "products"):
            return list(getattr(image_search_result, "products") or [])

        if hasattr(image_search_result, "matches"):
            return list(getattr(image_search_result, "matches") or [])

        if hasattr(image_search_result, "model_dump"):
            image_search_result = image_search_result.model_dump()

        if isinstance(image_search_result, dict):
            for key in ["products", "matches", "results", "items"]:
                value = image_search_result.get(key)
                if isinstance(value, list):
                    return value

        if isinstance(image_search_result, list):
            return image_search_result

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

        product_id = self._first_present_value(raw_product, ["id", "product_id", "sku"])
        title = self._first_present_value(raw_product, ["title", "name", "product_title"])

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