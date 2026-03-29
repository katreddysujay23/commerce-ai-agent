from pathlib import Path
from tempfile import NamedTemporaryFile

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status

from app.schemas.image_search import ImageSearchResponse
from app.services.image_search_service import ImageSearchService, get_image_search_service

router = APIRouter()


@router.post(
    "/image-search",
    response_model=ImageSearchResponse,
    summary="Search catalog products by uploaded image",
)
async def image_search(
    file: UploadFile = File(...),
    top_k: int = Query(5, ge=1, le=10),
    image_search_service: ImageSearchService = Depends(get_image_search_service),
) -> ImageSearchResponse:
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file must be an image.",
        )

    temp_file_path: Path | None = None

    try:
        suffix = Path(file.filename or "upload.jpg").suffix or ".jpg"

        with NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
            temp_file.write(await file.read())
            temp_file_path = Path(temp_file.name)

        results = image_search_service.search_similar_products(
            image_path=temp_file_path,
            top_k=top_k,
        )

        return ImageSearchResponse(
            message="Found visually similar catalog products.",
            results=results,
            total_results=len(results),
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Image search failed: {str(exc)}",
        ) from exc
    finally:
        if temp_file_path and temp_file_path.exists():
            temp_file_path.unlink(missing_ok=True)