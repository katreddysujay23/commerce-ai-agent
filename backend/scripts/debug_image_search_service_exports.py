from __future__ import annotations

import sys
from pathlib import Path

CURRENT_FILE = Path(__file__).resolve()
BACKEND_DIR = CURRENT_FILE.parent.parent
sys.path.insert(0, str(BACKEND_DIR))

import app.services.image_search_service as image_search_service  # noqa: E402


def main() -> None:
    print("\n=== MODULE EXPORTS ===")
    for name in dir(image_search_service):
        if name.startswith("_"):
            continue
        print(name)

    print("\n=== CALLABLE EXPORTS ===")
    for name in dir(image_search_service):
        if name.startswith("_"):
            continue
        value = getattr(image_search_service, name)
        if callable(value):
            print(f"{name}: {value}")


if __name__ == "__main__":
    main()