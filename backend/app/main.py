from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.routes.chat import router as chat_router
from app.api.routes.health import router as health_router
from app.api.routes.image_search import router as image_search_router
from app.api.routes.recommendations import router as recommendations_router
from app.core.config import settings

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router, prefix=settings.api_prefix, tags=["health"])
app.include_router(recommendations_router, prefix=settings.api_prefix, tags=["recommendations"])
app.include_router(image_search_router, prefix=settings.api_prefix, tags=["image-search"])
app.include_router(chat_router, prefix=settings.api_prefix, tags=["chat"])

backend_root = Path(__file__).resolve().parents[1]
product_images_dir = backend_root / "data" / "product_images"

app.mount(
    "/static/product-images",
    StaticFiles(directory=str(product_images_dir)),
    name="product-images",
)


@app.get("/")
def root() -> dict[str, str]:
    return {"message": f"{settings.app_name} backend is running"}