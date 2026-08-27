from typing import Any

from app.services.ml_service import ml_service


class OrientationService:
    """
    Service métier d'orientation.

    Il fait le lien entre le contrat API du profil
    et le moteur ML.
    """

    def recommend(
        self,
        profile: dict[str, Any],
        top_k: int = 3,
    ) -> dict[str, Any]:

        if top_k < 1:
            top_k = 1

        if top_k > 10:
            top_k = 10

        ml_result = (
            ml_service.predict_top_k(
                profile,
                top_k=top_k,
            )
        )

        return {
            "recommendations": ml_result,
        }


# ============================================================
# INSTANCE GLOBALE
# ============================================================

orientation_service = OrientationService()