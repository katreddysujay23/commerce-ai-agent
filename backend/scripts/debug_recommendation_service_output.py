from __future__ import annotations

import sys
from pathlib import Path
from pprint import pprint

CURRENT_FILE = Path(__file__).resolve()
BACKEND_DIR = CURRENT_FILE.parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from app.services.recommendation_service import get_recommendations  # noqa: E402


class DebugRecommendationRequest:
    def __init__(self, query: str) -> None:
        self.query = query
        self.top_k = 5
        self.category = None
        self.brand = None
        self.color = None
        self.min_price = None
        self.max_price = None
        self.min_rating = None
        self.sort_by = None

    def __getattr__(self, name: str):
        return None


def main() -> None:
    request = DebugRecommendationRequest(
        query="I need running shoes under 120 dollars"
    )
    result = get_recommendations(request=request)

    print("\n=== RESULT TYPE ===")
    print(type(result))

    print("\n=== RESULT REPR ===")
    print(result)

    if hasattr(result, "model_dump"):
        print("\n=== RESULT MODEL_DUMP ===")
        pprint(result.model_dump())

    if hasattr(result, "__dict__"):
        print("\n=== RESULT __DICT__ ===")
        pprint(result.__dict__)


if __name__ == "__main__":
    main()