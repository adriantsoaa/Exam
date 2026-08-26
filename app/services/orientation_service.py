from app.schemas.orientation import (
    OrientationRequest,
    OrientationResponse,
)


class OrientationService:
    """
    Orchestration du processus d'orientation.
    """

    def recommend(
        self,
        request: OrientationRequest,
    ) -> OrientationResponse:
        """
        Génère une recommandation d'orientation.

        Les composants ML, règles, RAG et agent
        seront intégrés progressivement.
        """

        return OrientationResponse(
            recommendations=[],
            confidence=None,
            uncertainty=(
                "Le moteur de recommandation "
                "n'est pas encore activé."
            ),
            missing_information=[],
        )


orientation_service = OrientationService()