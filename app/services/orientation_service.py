from app.services.ml_service import ml_service


class OrientationService:

    def recommend(
        self,
        profile: dict,
        top_k: int = 3,
    ):
        ml_result = ml_service.predict_top_k(
            profile,
            top_k=top_k,
        )

        return {
            "recommendations": ml_result,
        }


orientation_service = OrientationService()