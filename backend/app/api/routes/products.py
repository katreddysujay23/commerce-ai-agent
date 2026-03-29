from typing import List

from fastapi import APIRouter

from app.schemas.product import Product
from app.services.catalog_service import get_all_products

router = APIRouter(prefix="/api/products", tags=["products"])


@router.get("", response_model=List[Product])
def list_products() -> List[Product]:
    return get_all_products()