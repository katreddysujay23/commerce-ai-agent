import json
from pathlib import Path

import numpy as np

from app.core.config import settings
from app.schemas.image_search import ImageSearchAgentResponse, ImageSearchResponseProduct
from app.schemas.product import Product
from app.services.clip_service import ClipService, get_clip_service
from app.services.image_index_service import ImageIndexService, get_image_index_service


class ImageSearchService:
    def __init__(
        self,
        clip_service: ClipService | None = None,
        image_index_service: ImageIndexService | None = None,
        catalog_path: str | Path | None = None,
    ) -> None:
        self.clip_service = clip_service or get_clip_service()
        self.image_index_service = image_index_service or get_image_index_service()
        self.catalog_path = Path(catalog_path or settings.catalog_path)

    def _load_catalog_by_id(self) -> dict[str, Product]:
        if not self.catalog_path.exists():
            raise FileNotFoundError(f"Catalog file not found: {self.catalog_path}")

        with open(self.catalog_path, "r", encoding="utf-8") as file:
            catalog = json.load(file)

        return {
            product_data["id"]: Product(**product_data)
            for product_data in catalog
        }

    def search_similar_products(
        self,
        image_path: str | Path,
        top_k: int = 5,
    ) -> list[ImageSearchResponseProduct]:
        if top_k <= 0:
            raise ValueError("top_k must be greater than 0.")

        catalog_by_id = self._load_catalog_by_id()
        product_ids, _, embeddings = self.image_index_service.load_embeddings_artifact()

        query_embedding = self.clip_service.encode_image_path(image_path).astype(np.float32)
        query_embedding = query_embedding / np.linalg.norm(query_embedding)

        catalog_embeddings = embeddings.astype(np.float32)
        catalog_norms = np.linalg.norm(catalog_embeddings, axis=1, keepdims=True)
        catalog_norms[catalog_norms == 0] = 1.0
        normalized_catalog_embeddings = catalog_embeddings / catalog_norms

        similarity_scores = normalized_catalog_embeddings @ query_embedding
        ranked_indices = np.argsort(-similarity_scores)[:top_k]

        results: list[ImageSearchResponseProduct] = []

        for rank, idx in enumerate(ranked_indices, start=1):
            product_id = str(product_ids[idx])

            if product_id not in catalog_by_id:
                continue

            results.append(
                ImageSearchResponseProduct(
                    product=catalog_by_id[product_id],
                    similarity_score=float(similarity_scores[idx]),
                    rank=rank,
                )
            )

        return results

    def search_similar_products_agent_ready(
        self,
        image_path: str | Path,
        top_k: int = 5,
    ) -> ImageSearchAgentResponse:
        results = self.search_similar_products(
            image_path=image_path,
            top_k=top_k,
        )

        return ImageSearchAgentResponse(
            total_results=len(results),
            results=results,
            assistant_message=f"I found {len(results)} visually similar catalog products from the uploaded image.",
        )


def get_image_search_service() -> ImageSearchService:
    return ImageSearchService()