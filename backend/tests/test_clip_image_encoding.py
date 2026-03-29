from pathlib import Path

import numpy as np
from PIL import Image

from app.services.clip_service import get_clip_service


def test_encode_image_path_returns_normalized_embedding(tmp_path: Path) -> None:
    image_path = tmp_path / "sample.png"
    image = Image.new("RGB", (224, 224), color="white")
    image.save(image_path)

    clip_service = get_clip_service()
    embedding = clip_service.encode_image_path(image_path)

    assert isinstance(embedding, np.ndarray)
    assert embedding.ndim == 1
    assert embedding.shape[0] > 0
    assert embedding.dtype == np.float32
    assert np.isclose(np.linalg.norm(embedding), 1.0, atol=1e-3)