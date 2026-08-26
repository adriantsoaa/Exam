from fastapi import APIRouter

from app.core.config import get_settings
from app.schemas.common import HealthResponse


router = APIRouter(
    prefix="/health",
    tags=["Health"],
)


@router.get(
    "",
    response_model=HealthResponse,
)
def health() -> HealthResponse:
    settings = get_settings()

    return HealthResponse(
        status="ok",
        version=settings.app_version,
    )