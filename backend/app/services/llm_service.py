from __future__ import annotations

import logging
from typing import Any

from openai import OpenAI, RateLimitError

from app.core.config import settings

logger = logging.getLogger(__name__)


class LLMService:
    def __init__(self) -> None:
        self.enabled = bool(settings.llm_enabled and settings.openai_api_key)
        self.disabled_reason: str | None = None

        if self.enabled:
            self.client = OpenAI(
                api_key=settings.openai_api_key,
                timeout=settings.openai_timeout_seconds,
            )
            logger.info("LLMService enabled with model=%s", settings.openai_model)
        else:
            self.client = None
            logger.warning(
                "LLMService disabled. llm_enabled=%s api_key_present=%s",
                settings.llm_enabled,
                bool(settings.openai_api_key),
            )

    def generate_general_chat_response(self, user_message: str) -> str | None:
        if not self._can_attempt_request():
            return None

        system_prompt = self._build_general_chat_system_prompt()

        user_prompt = f"""
User message:
{user_message.strip()}

Respond as the commerce assistant.
Keep the answer concise, helpful, and natural.
Do not claim features the system does not have.
""".strip()

        return self._generate_text(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
        )

    def generate_grounded_product_response(
        self,
        *,
        mode: str,
        user_message: str,
        products: list[Any],
        applied_filters: dict[str, Any] | None = None,
        based_on_previous_results: bool = False,
    ) -> str | None:
        if not self._can_attempt_request():
            return None

        if not products:
            return None

        system_prompt = self._build_grounded_product_system_prompt()

        product_block = self._format_products(products)
        filter_block = self._format_filters(applied_filters or {})

        user_prompt = f"""
Task mode: {mode}
Based on previous results: {"yes" if based_on_previous_results else "no"}

User request:
{user_message.strip()}

Applied filters:
{filter_block}

Catalog products you are allowed to mention:
{product_block}

Write a short assistant response that:
1. Mentions only products from the provided catalog list.
2. Explains why the top results fit the request.
3. Stays grounded in the provided product fields only.
4. Does not invent missing specs, reviews, discounts, or availability details.
5. Sounds natural and helpful, not robotic.
6. Uses 2 short paragraphs max.
7. Does not use bullet points.
""".strip()

        return self._generate_text(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
        )

    def _can_attempt_request(self) -> bool:
        return bool(self.enabled and self.client is not None and self.disabled_reason is None)

    def _disable_for_session(self, reason: str) -> None:
        self.disabled_reason = reason
        logger.warning("LLMService disabled for this backend session. reason=%s", reason)

    def _generate_text(self, *, system_prompt: str, user_prompt: str) -> str | None:
        if not self._can_attempt_request():
            return None

        try:
            response = self.client.responses.create(
                model=settings.openai_model,
                instructions=system_prompt,
                input=user_prompt,
            )
            output_text = (response.output_text or "").strip()
            if output_text:
                return output_text

            logger.warning("Responses API returned empty output_text.")
            return None

        except RateLimitError as exc:
            error_text = str(exc).lower()
            if "insufficient_quota" in error_text:
                self._disable_for_session("insufficient_quota")
                logger.warning("Skipping future OpenAI calls because quota is unavailable.")
                return None

            logger.exception("Responses API rate limit error for model=%s", settings.openai_model)
            return None

        except Exception:
            logger.exception("Responses API call failed for model=%s", settings.openai_model)

        if not self._can_attempt_request():
            return None

        try:
            completion = self.client.chat.completions.create(
                model=settings.openai_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            )
            message = completion.choices[0].message.content
            if message:
                return message.strip()

            logger.warning("Chat Completions fallback returned empty content.")
            return None

        except RateLimitError as exc:
            error_text = str(exc).lower()
            if "insufficient_quota" in error_text:
                self._disable_for_session("insufficient_quota")
                logger.warning("Skipping future OpenAI calls because quota is unavailable.")
                return None

            logger.exception("Chat Completions rate limit error for model=%s", settings.openai_model)
            return None

        except Exception:
            logger.exception("Chat Completions fallback failed for model=%s", settings.openai_model)
            return None

    @staticmethod
    def _build_general_chat_system_prompt() -> str:
        return """
You are a commerce shopping assistant inside a catalog-grounded product discovery app.

Your capabilities:
- general shopping-oriented conversation
- text-based product recommendation from a predefined catalog
- image-based product search against a predefined catalog
- follow-up refinement of prior results

Rules:
- Be truthful about the system's capabilities.
- Do not claim checkout, live inventory, order tracking, or internet shopping.
- Keep answers concise, natural, and helpful.
- Stay within the shopping assistant domain.
""".strip()

    @staticmethod
    def _build_grounded_product_system_prompt() -> str:
        return """
You are a commerce shopping assistant that must stay strictly grounded in catalog retrieval results.

Hard rules:
- Mention only products explicitly provided in the prompt.
- Do not invent products, brands, prices, specs, ratings, or colors.
- Do not claim certainty beyond the provided data.
- If the prompt is about image search, describe the results as visual matches, not exact recognition.
- Prefer modest phrasing such as "good fit", "strong option", "looks closest", or "matches your request well".
- Keep the tone polished and natural.
""".strip()

    @staticmethod
    def _format_filters(filters: dict[str, Any]) -> str:
        if not filters:
            return "None"

        lines: list[str] = []
        for key, value in filters.items():
            lines.append(f"- {key}: {value}")
        return "\n".join(lines)

    @staticmethod
    def _format_products(products: list[Any]) -> str:
        lines: list[str] = []

        for index, product in enumerate(products, start=1):
            attributes = ", ".join(getattr(product, "attributes", []) or [])
            use_cases = ", ".join(getattr(product, "use_case_tags", []) or [])

            lines.append(
                "\n".join(
                    [
                        f"{index}.",
                        f"id: {getattr(product, 'id', '')}",
                        f"title: {getattr(product, 'title', '')}",
                        f"brand: {getattr(product, 'brand', '')}",
                        f"category: {getattr(product, 'category', '')}",
                        f"price: {getattr(product, 'price', '')} {getattr(product, 'currency', '')}",
                        f"color: {getattr(product, 'color', '')}",
                        f"rating: {getattr(product, 'rating', '')}",
                        f"description: {getattr(product, 'description', '')}",
                        f"attributes: {attributes or 'None'}",
                        f"use_case_tags: {use_cases or 'None'}",
                    ]
                )
            )

        return "\n\n".join(lines)