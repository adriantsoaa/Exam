from fastapi import APIRouter


router = APIRouter(
    prefix="/evaluation",
    tags=["Evaluation"],
)


@router.get("/status")
def evaluation_status() -> dict:
    """
    Retourne l'état du système d'évaluation.
    """

    return {
        "status": "not_configured",
        "message": (
            "Le protocole d'évaluation sera intégré "
            "après la mise en place du ML, du RAG et de l'agent."
        ),
    }