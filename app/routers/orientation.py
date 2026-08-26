from fastapi import APIRouter

from app.schemas.profile import ProfileRequest
from app.schemas.orientation import OrientationResponse
from app.services.orientation_service import orientation_service


router = APIRouter(
    prefix="/orientation",
    tags=["orientation"],
)


@router.post(
    "/recommend",
    response_model=OrientationResponse,
)
def recommend_orientation(
    profile: ProfileRequest,
):
    return orientation_service.recommend(
        profile.model_dump()
    )