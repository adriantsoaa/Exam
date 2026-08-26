from fastapi import APIRouter

from app.schemas.formation import (
    FormationDetail,
    FormationSummary,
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
    """
    Retourne la liste des formations disponibles.

    Les données réelles seront branchées au repository
    dans une prochaine étape.
    """

    return []


@router.get(
    "/{formation_id}",
    response_model=FormationDetail,
)
def get_formation(
    formation_id: str,
) -> FormationDetail:
    """
    Retourne les informations détaillées d'une formation.

    Implémentation temporaire.
    """

    return FormationDetail(
        id=formation_id,
        name="Formation non encore chargée",
        mention=None,
        level=None,
        diploma=None,
        subjects=[],
        skills=[],
        prerequisites=[],
        career_opportunities=[],
        sources=[],
    )