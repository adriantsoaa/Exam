from app.schemas.profile import StudentProfile


class ProfileService:
    """
    Gestion de la logique métier liée au profil étudiant.
    """

    def validate_profile(
        self,
        profile: StudentProfile,
    ) -> StudentProfile:
        """
        Valide et normalise le profil utilisateur.

        La logique avancée sera ajoutée ultérieurement.
        """
        return profile


profile_service = ProfileService()