from pathlib import Path

import faiss
import numpy as np

from app.core.config import settings


class ImageIndexService:
    def __init__(
        self,
        embeddings_path: str | Path | None = None,
        index_path: str | Path | None = None,
    ) -> None:
        self.embeddings_path = Path(
            embeddings_path or settings.catalog_image_embeddings_path
        )
        self.index_path = Path(index_path or settings.catalog_image_faiss_index_path)

    def load_embeddings_artifact(self) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        if not self.embeddings_path.exists():
            raise FileNotFoundError(
                f"Embeddings artifact not found: {self.embeddings_path}"
            )

        data = np.load(self.embeddings_path, allow_pickle=True)

        product_ids = data["product_ids"]
        image_paths = data["image_paths"]
        embeddings = data["embeddings"].astype(np.float32)

        return product_ids, image_paths, embeddings

    def build_index(self, embeddings: np.ndarray) -> faiss.IndexFlatIP:
        if embeddings.ndim != 2:
            raise ValueError("Embeddings must be a 2D matrix.")

        normalized_embeddings = embeddings.astype(np.float32)
        faiss.normalize_L2(normalized_embeddings)

        index = faiss.IndexFlatIP(normalized_embeddings.shape[1])
        index.add(normalized_embeddings)

        return index

    def save_index(self, index: faiss.IndexFlatIP) -> None:
        self.index_path.parent.mkdir(parents=True, exist_ok=True)
        faiss.write_index(index, str(self.index_path))

    def load_index(self) -> faiss.Index:
        if not self.index_path.exists():
            raise FileNotFoundError(f"FAISS index not found: {self.index_path}")

        return faiss.read_index(str(self.index_path))

    def build_and_persist_index(self) -> dict[str, int]:
        product_ids, _, embeddings = self.load_embeddings_artifact()
        index = self.build_index(embeddings)
        self.save_index(index)

        return {
            "total_products": len(product_ids),
            "embedding_dimension": embeddings.shape[1],
        }


def get_image_index_service() -> ImageIndexService:
    return ImageIndexService()