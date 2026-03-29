from __future__ import annotations

import json
from pathlib import Path

from app.schemas.product import Product

BASE_DIR = Path(__file__).resolve().parents[2]
CATALOG_PATH = BASE_DIR / "data" / "catalog.json"


def load_catalog() -> list[Product]:
    with CATALOG_PATH.open("r", encoding="utf-8") as file:
        raw_products = json.load(file)

    return [Product.model_validate(product) for product in raw_products]


def get_all_products() -> list[Product]:
    return load_catalog()