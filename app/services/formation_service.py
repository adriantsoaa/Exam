from app.schemas.formation import (
    FormationDetail,
    FormationSummary,
)


class FormationService:
    """
    Gestion des formations et parcours.
    """

    def list_formations(self) -> list[FormationSummary]:
        """
        Retourne les formations disponibles.

        La source de données sera branchée ultérieurement.
        """
        return []

    def get_formation(
        self,
        formation_id: str,
    ) -> FormationDetail:
        """
        Retourne le détail d'une formation.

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


formation_service = FormationService()