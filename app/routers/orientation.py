from fastapi import APIRouter

from app.schemas.orientation import (
    OrientationRequest,
    OrientationResponse,
)
from app.services.orientation_service import (
    orientation_service,
)


router = APIRouter(
    prefix="/orientation",
    tags=["Orientation"],
)


@router.post(
    "/recommend",
    response_model=OrientationResponse,
)
def recommend(
    request: OrientationRequest,
) -> OrientationResponse:

    return orientation_service.recommend(request)