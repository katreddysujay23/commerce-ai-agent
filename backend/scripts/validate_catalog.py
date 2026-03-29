import json
import re
import sys
from pathlib import Path

# Make backend/app importable when this script is run from the project root:
# python backend/scripts/validate_catalog.py
BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.core.catalog_constants import (  # noqa: E402
    ALLOWED_CATEGORIES,
    ALLOWED_INVENTORY_STATUSES,
    REQUIRED_PRODUCT_FIELDS,
)

CATALOG_PATH = BACKEND_ROOT / "data" / "catalog.json"
DATA_DIR = BACKEND_ROOT / "data"

ID_PATTERN = re.compile(
    r"^(sports_tshirts|casual_tshirts|running_shoes|backpacks|headphones|smart_watches|water_bottles)_(\d{3})$"
)


def validate_non_empty_string(value, field_name: str, prefix: str, errors: list[str]) -> None:
    if not isinstance(value, str) or not value.strip():
        errors.append(f"{prefix}: {field_name} must be a non-empty string")


def validate_string_list(
    value,
    field_name: str,
    prefix: str,
    errors: list[str],
) -> None:
    if not isinstance(value, list) or len(value) == 0:
        errors.append(f"{prefix}: {field_name} must be a non-empty list")
        return

    for item in value:
        if not isinstance(item, str) or not item.strip():
            errors.append(f"{prefix}: every {field_name[:-1]} must be a non-empty string")


def main() -> int:
    errors: list[str] = []

    if not CATALOG_PATH.exists():
        print(f"ERROR: catalog file not found: {CATALOG_PATH}")
        return 1

    try:
        with CATALOG_PATH.open("r", encoding="utf-8") as f:
            products = json.load(f)
    except Exception as e:
        print(f"ERROR: failed to load JSON: {e}")
        return 1

    if not isinstance(products, list):
        print("ERROR: catalog.json must contain a JSON list")
        return 1

    if not products:
        print("ERROR: catalog is empty")
        return 1

    seen_ids: set[str] = set()

    for index, product in enumerate(products, start=1):
        prefix = f"Product #{index}"

        if not isinstance(product, dict):
            errors.append(f"{prefix}: entry must be a JSON object")
            continue

        missing = REQUIRED_PRODUCT_FIELDS - product.keys()
        if missing:
            errors.append(f"{prefix}: missing required fields: {sorted(missing)}")
            continue

        product_id = product["id"]
        category = product["category"]
        image_path_value = product["image_path"]

        # Basic string fields
        validate_non_empty_string(product_id, "id", prefix, errors)
        validate_non_empty_string(product["title"], "title", prefix, errors)
        validate_non_empty_string(product["brand"], "brand", prefix, errors)
        validate_non_empty_string(product["description"], "description", prefix, errors)
        validate_non_empty_string(product["color"], "color", prefix, errors)
        validate_non_empty_string(image_path_value, "image_path", prefix, errors)

        # Stop early for broken id/image_path
        if not isinstance(product_id, str) or not product_id.strip():
            continue

        if product_id in seen_ids:
            errors.append(f"{prefix}: duplicate id '{product_id}'")
        seen_ids.add(product_id)

        # Category validation
        if category not in ALLOWED_CATEGORIES:
            errors.append(f"{prefix}: invalid category '{category}'")

        # ID format and category-prefix check
        match = ID_PATTERN.match(product_id)
        if not match:
            errors.append(
                f"{prefix}: id '{product_id}' must follow '<category>_NNN' format"
            )
        else:
            id_category = match.group(1)
            if id_category != category:
                errors.append(
                    f"{prefix}: id category '{id_category}' does not match category '{category}'"
                )

        # Currency
        if product["currency"] != "USD":
            errors.append(f"{prefix}: currency must be 'USD'")

        # Numeric checks
        if not isinstance(product["price"], (int, float)) or product["price"] <= 0:
            errors.append(f"{prefix}: price must be a positive number")

        if not isinstance(product["rating"], (int, float)) or not (0 <= product["rating"] <= 5):
            errors.append(f"{prefix}: rating must be between 0 and 5")

        if not isinstance(product["review_count"], int) or product["review_count"] < 0:
            errors.append(f"{prefix}: review_count must be a non-negative integer")

        # Inventory
        if product["inventory_status"] not in ALLOWED_INVENTORY_STATUSES:
            errors.append(
                f"{prefix}: inventory_status must be one of {sorted(ALLOWED_INVENTORY_STATUSES)}"
            )

        # List validations
        validate_string_list(product["attributes"], "attributes", prefix, errors)
        validate_string_list(product["use_case_tags"], "use_case_tags", prefix, errors)

        # Image path + existence validation
        if isinstance(image_path_value, str) and image_path_value.strip():
            expected_image_path = f"product_images/{product_id}.jpg"

            if image_path_value != expected_image_path:
                errors.append(
                    f"{prefix}: image_path should be '{expected_image_path}', got '{image_path_value}'"
                )

            image_file = DATA_DIR / image_path_value
            if not image_file.exists():
                errors.append(f"{prefix}: image file not found at '{image_file}'")

    if errors:
        print("\nCatalog validation failed:\n")
        for error in errors:
            print(f"- {error}")
        print(f"\nTotal errors: {len(errors)}")
        return 1

    print(f"Catalog validation passed successfully for {len(products)} products.")
    return 0


if __name__ == "__main__":
    sys.exit(main())