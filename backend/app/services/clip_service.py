from functools import lru_cache
from pathlib import Path

import numpy as np
import torch
from PIL import Image
from transformers import CLIPProcessor, CLIPVisionModelWithProjection

from app.core.config import settings


class ClipService:
    def __init__(self) -> None:
        self.device = settings.clip_device
        self.model_name = settings.clip_model_name
        self.local_files_only = settings.clip_local_files_only

        self.processor = CLIPProcessor.from_pretrained(
            self.model_name,
            local_files_only=self.local_files_only,
        )
        self.model = CLIPVisionModelWithProjection.from_pretrained(
            self.model_name,
            local_files_only=self.local_files_only,
        )
        self.model.to(self.device)
        self.model.eval()

    def get_processor(self) -> CLIPProcessor:
        return self.processor

    def get_model(self) -> CLIPVisionModelWithProjection:
        return self.model

    def get_device(self) -> str:
        return self.device

    def encode_image(self, image: Image.Image) -> np.ndarray:
        rgb_image = image.convert("RGB")

        inputs = self.processor(images=rgb_image, return_tensors="pt")
        pixel_values = inputs["pixel_values"].to(self.device)

        with torch.no_grad():
            model_output = self.model(pixel_values=pixel_values)
            image_features = model_output.image_embeds

        image_features = image_features / image_features.norm(dim=-1, keepdim=True)
        embedding = image_features[0].detach().cpu().numpy().astype(np.float32)

        return embedding

    def encode_image_path(self, image_path: str | Path) -> np.ndarray:
        resolved_path = Path(image_path)

        if not resolved_path.exists():
            raise FileNotFoundError(f"Image file not found: {resolved_path}")

        with Image.open(resolved_path) as image:
            return self.encode_image(image)


@lru_cache(maxsize=1)
def get_clip_service() -> ClipService:
    return ClipService()