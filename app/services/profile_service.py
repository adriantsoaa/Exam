from app.schemas.profile import ProfileRequest


class ProfileService:
    """
    Gestion de la logique métier liée au profil étudiant.
    """

    def validate_profile(
        self,
        profile: ProfileRequest,
    ) -> ProfileRequest:
        """
        Valide et normalise le profil utilisateur.

        La logique avancée sera ajoutée ultérieurement.
        """
        return profile


profile_service = ProfileService()