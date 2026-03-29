import json
from pathlib import Path

import numpy as np

from app.services.clip_service import get_clip_service

BACKEND_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BACKEND_DIR / "data"
CATALOG_PATH = DATA_DIR / "catalog.json"
EMBEDDINGS_DIR = DATA_DIR / "embeddings"
OUTPUT_PATH = EMBEDDINGS_DIR / "catalog_image_embeddings.npz"


def load_catalog() -> list[dict]:
    with open(CATALOG_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def resolve_image_path(image_path_value: str) -> Path:
    raw_path = Path(image_path_value)

    candidate_paths = [
        raw_path,
        BACKEND_DIR / raw_path,
        DATA_DIR / raw_path,
        DATA_DIR / "product_images" / raw_path.name,
    ]

    for candidate in candidate_paths:
        resolved_candidate = candidate.resolve()
        if resolved_candidate.exists():
            return resolved_candidate

    raise FileNotFoundError(
        f"Could not resolve image path '{image_path_value}'. "
        f"Tried: {[str(path) for path in candidate_paths]}"
    )


def generate_catalog_image_embeddings() -> None:
    catalog = load_catalog()
    clip_service = get_clip_service()

    EMBEDDINGS_DIR.mkdir(parents=True, exist_ok=True)

    product_ids: list[str] = []
    image_paths: list[str] = []
    embeddings: list[np.ndarray] = []

    for product in catalog:
        product_id = product["id"]
        image_path_value = product["image_path"]
        resolved_image_path = resolve_image_path(image_path_value)

        embedding = clip_service.encode_image_path(resolved_image_path)

        product_ids.append(product_id)
        image_paths.append(str(resolved_image_path))
        embeddings.append(embedding)

        print(f"Embedded product: {product_id}")

    embedding_matrix = np.vstack(embeddings).astype(np.float32)

    np.savez(
        OUTPUT_PATH,
        product_ids=np.array(product_ids),
        image_paths=np.array(image_paths),
        embeddings=embedding_matrix,
    )

    print(f"Saved image embeddings to: {OUTPUT_PATH}")
    print(f"Total embedded products: {len(product_ids)}")
    print(f"Embedding shape: {embedding_matrix.shape}")


if __name__ == "__main__":
    generate_catalog_image_embeddings()