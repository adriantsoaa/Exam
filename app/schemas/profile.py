from pydantic import BaseModel, Field


class AcademicResult(BaseModel):
    subject: str
    grade: float | None = Field(
        default=None,
        ge=0,
        le=20,
    )


class StudentProfile(BaseModel):
    """
    Profil déclaré explicitement par l'utilisateur.

    Aucune caractéristique psychologique n'est déduite
    automatiquement à partir des messages.
    """

    preferred_subjects: list[str] = Field(default_factory=list)

    academic_results: list[AcademicResult] = Field(
        default_factory=list
    )

    skills: list[str] = Field(
        default_factory=list
    )

    interests: list[str] = Field(
        default_factory=list
    )

    projects: list[str] = Field(
        default_factory=list
    )

    career_preferences: list[str] = Field(
        default_factory=list
    )

    work_environment: list[str] = Field(
        default_factory=list
    )

    additional_constraints: list[str] = Field(
        default_factory=list
    )