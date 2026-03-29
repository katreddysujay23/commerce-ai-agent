from app.services.query_parser_service import parse_recommendation_query


def test_parse_running_shoes_budget_query() -> None:
    parsed = parse_recommendation_query("Recommend me running shoes under $100 in black")

    assert parsed.intent_type == "recommendation"
    assert parsed.category == "running_shoes"
    assert parsed.color == "black"
    assert parsed.max_price == 100.0
    assert parsed.sort_preference == "relevance"


def test_parse_headphones_rating_query() -> None:
    parsed = parse_recommendation_query("Show me top rated wireless headphones")

    assert parsed.category == "headphones"
    assert "wireless" in parsed.attributes
    assert parsed.sort_preference == "rating"


def test_parse_refinement_query() -> None:
    parsed = parse_recommendation_query("I want a cheaper backpack for travel")

    assert parsed.intent_type == "refinement"
    assert parsed.category == "backpacks"
    assert "travel" in parsed.use_cases