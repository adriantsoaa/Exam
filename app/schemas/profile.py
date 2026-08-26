from pydantic import BaseModel, Field, field_validator


class ProfileRequest(BaseModel):
    """
    Profil candidat utilisé par le système d'orientation.

    Les valeurs qualitatives utilisent le vocabulaire de l'API.
    Le backend se charge ensuite de les convertir vers le
    vocabulaire interne du modèle ML.
    """

    # ========================================================
    # INFORMATIONS GENERALES
    # ========================================================

    serie_bac: str | None = None

    # ========================================================
    # NOTES
    # ========================================================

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

    # ========================================================
    # VARIABLES MULTI-LABEL
    # ========================================================

    matieres_preferees: list[str] = Field(
        default_factory=list,
    )

    competences_declarees: list[str] = Field(
        default_factory=list,
    )

    centres_interet: list[str] = Field(
        default_factory=list,
    )

    activites_projets: list[str] = Field(
        default_factory=list,
    )

    # ========================================================
    # VARIABLES CATEGORIELLES
    # ========================================================

    preference_professionnelle: str | None = None

    environnement_travail_souhaite: str | None = None

    # ========================================================
    # VALIDATION
    # ========================================================

    @field_validator(
        "serie_bac",
        "preference_professionnelle",
        "environnement_travail_souhaite",
        mode="before",
    )
    @classmethod
    def clean_optional_string(
        cls,
        value,
    ):
        if value is None:
            return None

        value = str(value).strip()

        return value if value else None


    @field_validator(
        "matieres_preferees",
        "competences_declarees",
        "centres_interet",
        "activites_projets",
        mode="before",
    )
    @classmethod
    def clean_string_list(
        cls,
        value,
    ):
        if value is None:
            return []

        if not isinstance(
            value,
            list,
        ):
            raise ValueError(
                "Cette valeur doit être une liste."
            )

        cleaned = []

        for item in value:

            if item is None:
                continue

            item = str(item).strip()

            if item:
                cleaned.append(item)

        return cleaned