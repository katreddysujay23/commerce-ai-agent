from typing import List

from pydantic import BaseModel


class Product(BaseModel):
    id: str
    title: str
    brand: str
    category: str
    price: float
    currency: str
    description: str
    attributes: List[str]
    use_case_tags: List[str]
    color: str
    rating: float
    review_count: int
    inventory_status: str
    image_path: str