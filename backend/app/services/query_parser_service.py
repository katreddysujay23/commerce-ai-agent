from __future__ import annotations

import re

from app.schemas.recommendation import ParsedRecommendationQuery


CATEGORY_KEYWORDS: dict[str, list[str]] = {
    "sports_tshirts": [
        "sports t-shirt",
        "sports tshirt",
        "sports tee",
        "gym t-shirt",
        "gym tshirt",
        "workout t-shirt",
        "training t-shirt",
        "athletic t-shirt",
    ],
    "casual_tshirts": [
        "casual t-shirt",
        "casual tshirt",
        "casual tee",
        "everyday t-shirt",
        "daily wear t-shirt",
        "lifestyle t-shirt",
        "regular t-shirt",
    ],
    "running_shoes": [
        "running shoes",
        "running shoe",
        "shoes",
        "sneakers",
        "trainers",
        "jogging shoes",
    ],
    "backpacks": [
        "backpack",
        "bag",
        "rucksack",
        "daypack",
    ],
    "headphones": [
        "headphones",
        "headphone",
        "earphones",
        "wireless headphones",
        "bluetooth headphones",
        "over-ear headphones",
    ],
    "smart_watches": [
        "smartwatch",
        "smart watch",
        "watch",
        "fitness watch",
    ],
    "water_bottles": [
        "water bottle",
        "bottle",
        "flask",
        "hydration bottle",
    ],
}

USE_CASE_KEYWORDS: dict[str, list[str]] = {
    "running": ["running", "jogging", "marathon"],
    "gym": ["gym", "workout", "training", "exercise", "fitness"],
    "travel": ["travel", "trip", "commute", "commuting"],
    "office": ["office", "work", "professional"],
    "casual": ["casual", "everyday", "daily wear", "lifestyle"],
    "outdoor": ["outdoor", "hiking", "camping", "trekking"],
    "hydration": ["hydration", "hydrating"],
}

ATTRIBUTE_KEYWORDS: dict[str, list[str]] = {
    "lightweight": ["lightweight", "light"],
    "wireless": ["wireless", "bluetooth"],
    "noise_cancelling": ["noise cancelling", "noise-cancelling", "anc"],
    "water_resistant": ["water resistant", "waterproof", "splash proof", "splashproof"],
    "insulated": ["insulated", "thermal"],
    "breathable": ["breathable", "airy"],
    "durable": ["durable", "sturdy", "rugged"],
    "comfortable": ["comfortable", "comfort", "cushioned"],
}

COLOR_KEYWORDS: list[str] = [
    "black",
    "white",
    "blue",
    "red",
    "green",
    "grey",
    "gray",
    "yellow",
    "orange",
    "pink",
    "purple",
    "silver",
    "gold",
    "brown",
]

BRAND_KEYWORDS: list[str] = [
    "nike",
    "adidas",
    "puma",
    "under armour",
    "jbl",
    "sony",
    "boat",
    "samsung",
    "fastrack",
    "wildcraft",
    "american tourister",
    "skybags",
    "milton",
    "cello",
]

REFINEMENT_KEYWORDS = [
    "cheaper",
    "less expensive",
    "lighter",
    "better",
    "more affordable",
]

COMPARISON_KEYWORDS = [
    "compare",
    "comparison",
    "vs",
    "versus",
]


def parse_recommendation_query(query: str) -> ParsedRecommendationQuery:
    normalized_query = normalize_text(query)

    return ParsedRecommendationQuery(
        intent_type=detect_intent_type(normalized_query),
        category=extract_category(normalized_query),
        use_cases=extract_matches(normalized_query, USE_CASE_KEYWORDS),
        attributes=extract_matches(normalized_query, ATTRIBUTE_KEYWORDS),
        color=extract_color(normalized_query),
        brand=extract_brand(normalized_query),
        min_price=extract_min_price(normalized_query),
        max_price=extract_max_price(normalized_query),
        price_tier=extract_price_tier(normalized_query),
        sort_preference=extract_sort_preference(normalized_query),
    )


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def detect_intent_type(query: str) -> str:
    if contains_any(query, COMPARISON_KEYWORDS):
        return "comparison"

    if contains_any(query, REFINEMENT_KEYWORDS):
        return "refinement"

    return "recommendation"


def extract_category(query: str) -> str | None:
    for category, keywords in CATEGORY_KEYWORDS.items():
        if contains_any(query, keywords):
            return category

    return None


def extract_matches(query: str, keyword_map: dict[str, list[str]]) -> list[str]:
    matches: list[str] = []

    for normalized_value, keywords in keyword_map.items():
        if contains_any(query, keywords):
            matches.append(normalized_value)

    return matches


def extract_color(query: str) -> str | None:
    for color in COLOR_KEYWORDS:
        if re.search(rf"\b{re.escape(color)}\b", query):
            if color == "gray":
                return "grey"
            return color

    return None


def extract_brand(query: str) -> str | None:
    for brand in BRAND_KEYWORDS:
        if re.search(rf"\b{re.escape(brand)}\b", query):
            return brand.title()

    return None


def extract_min_price(query: str) -> float | None:
    match = re.search(r"(?:above|over|more than)\s*\$?\s*(\d+(?:\.\d+)?)", query)
    if match:
        return float(match.group(1))

    return None


def extract_max_price(query: str) -> float | None:
    match = re.search(r"(?:under|below|less than)\s*\$?\s*(\d+(?:\.\d+)?)", query)
    if match:
        return float(match.group(1))

    return None


def extract_price_tier(query: str) -> str | None:
    if contains_any(query, ["budget", "affordable", "cheap"]):
        return "budget"

    if contains_any(query, ["premium", "high-end", "best quality"]):
        return "premium"

    return None


def extract_sort_preference(query: str) -> str | None:
    if contains_any(query, ["highest rated", "best rated", "top rated"]):
        return "rating"

    if contains_any(query, ["cheapest", "lowest price", "low to high"]):
        return "price_low_to_high"

    if contains_any(query, ["most expensive", "high to low"]):
        return "price_high_to_low"

    return "relevance"


def contains_any(query: str, phrases: list[str]) -> bool:
    return any(phrase in query for phrase in phrases)