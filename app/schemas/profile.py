from pydantic import BaseModel, Field


class ProfileRequest(BaseModel):
    """
    Profil candidat correspondant exactement
    aux variables attendues par le modèle ML.
    """

    serie_bac: str | None = None

    note_mathematiques: float | None = Field(
        default=None,
        ge=0,
        le=20,
    )

    note_physique_chimie: float | None = Field(
        default=None,
        ge=0,
        le=20,
    )

    note_svt_biologie: float | None = Field(
        default=None,
        ge=0,
        le=20,
    )

    note_francais: float | None = Field(
        default=None,
        ge=0,
        le=20,
    )

    note_anglais: float | None = Field(
        default=None,
        ge=0,
        le=20,
    )

    note_histoire_geo: float | None = Field(
        default=None,
        ge=0,
        le=20,
    )

    note_economie_gestion: float | None = Field(
        default=None,
        ge=0,
        le=20,
    )

    note_informatique_nsi: float | None = Field(
        default=None,
        ge=0,
        le=20,
    )

    matieres_preferees: list[str] = Field(
        default_factory=list
    )

    competences_declarees: list[str] = Field(
        default_factory=list
    )

    centres_interet: list[str] = Field(
        default_factory=list
    )

    activites_projets: list[str] = Field(
        default_factory=list
    )

    preference_professionnelle: str | None = None

    environnement_travail_souhaite: str | None = None