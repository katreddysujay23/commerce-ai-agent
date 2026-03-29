from fastapi import APIRouter

from app.schemas.recommendation import RecommendationRequest, RecommendationResponse
from app.services.recommendation_service import get_recommendations

router = APIRouter()


@router.post(
    "/recommendations",
    response_model=RecommendationResponse,
    summary="Get grounded product recommendations from the local catalog",
)
def recommend_products(request: RecommendationRequest) -> RecommendationResponse:
    return get_recommendations(request)