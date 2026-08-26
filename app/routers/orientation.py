from fastapi import APIRouter

from app.schemas.orientation import (
    OrientationRequest,
    OrientationResponse,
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
    """
    Endpoint de recommandation d'orientation.

    Le modèle ML et les règles d'orientation
    seront intégrés ultérieurement.
    """

    return OrientationResponse(
        recommendations=[],
        confidence=None,
        uncertainty=(
            "La recommandation automatique n'est pas encore "
            "activée. Le modèle ML sera intégré ultérieurement."
        ),
        missing_information=[],
    )