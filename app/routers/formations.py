from fastapi import APIRouter

from app.schemas.formation import (
    FormationDetail,
    FormationSummary,
)
from app.services.formation_service import (
    formation_service,
)


router = APIRouter(
    prefix="/formations",
    tags=["Formations"],
)


@router.get(
    "",
    response_model=list[FormationSummary],
)
def list_formations() -> list[FormationSummary]:

    return formation_service.list_formations()


@router.get(
    "/{formation_id}",
    response_model=FormationDetail,
)
def get_formation(
    formation_id: str,
) -> FormationDetail:

    return formation_service.get_formation(
        formation_id
    )