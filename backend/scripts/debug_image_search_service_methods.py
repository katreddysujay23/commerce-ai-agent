from __future__ import annotations

import inspect
import sys
from pathlib import Path

CURRENT_FILE = Path(__file__).resolve()
BACKEND_DIR = CURRENT_FILE.parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from app.services.image_search_service import get_image_search_service  # noqa: E402


def main() -> None:
    service = get_image_search_service()

    print("\n=== SERVICE TYPE ===")
    print(type(service))

    print("\n=== PUBLIC ATTRIBUTES ===")
    for name in dir(service):
        if name.startswith("_"):
            continue
        print(name)

    print("\n=== CALLABLE METHODS ===")
    for name in dir(service):
        if name.startswith("_"):
            continue

        value = getattr(service, name)
        if callable(value):
            print(f"\n{name}")
            try:
                print(inspect.signature(value))
            except Exception:
                print("(signature unavailable)")


if __name__ == "__main__":
    main()