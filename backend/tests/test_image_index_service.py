from pathlib import Path

import numpy as np

from app.services.image_index_service import ImageIndexService


def test_build_and_load_index(tmp_path: Path) -> None:
    embeddings_path = tmp_path / "catalog_image_embeddings.npz"
    index_path = tmp_path / "catalog_image_faiss.index"

    product_ids = np.array(["p1", "p2"])
    image_paths = np.array(["img1.jpg", "img2.jpg"])
    embeddings = np.array(
        [
            [1.0, 0.0, 0.0],
            [0.0, 1.0, 0.0],
        ],
        dtype=np.float32,
    )

    np.savez(
        embeddings_path,
        product_ids=product_ids,
        image_paths=image_paths,
        embeddings=embeddings,
    )

    service = ImageIndexService(
        embeddings_path=embeddings_path,
        index_path=index_path,
    )

    summary = service.build_and_persist_index()

    assert summary["total_products"] == 2
    assert summary["embedding_dimension"] == 3
    assert index_path.exists()

    index = service.load_index()
    assert index.ntotal == 2