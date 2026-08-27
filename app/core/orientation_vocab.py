"""
Vocabulaire et normalisation des valeurs reçues par l'API
pour le système d'orientation ML.

IMPORTANT :
- Le frontend peut utiliser des valeurs simples et stables.
- Le modèle ML possède son propre vocabulaire.
- La conversion API -> vocabulaire ML est effectuée ici.
- Une valeur inconnue n'est jamais inventée : elle devient None
  pour les variables catégorielles ou est ignorée pour les
  variables multi-label.
"""

from __future__ import annotations

import re
import unicodedata
from typing import Any


# ============================================================
# NORMALISATION GENERALE
# ============================================================

def normalize_text(value: Any) -> str:
    """
    Normalise une chaîne pour faciliter les comparaisons.

    Exemples :
        "Résolution de problèmes"
        -> "resolution de problemes"

        "  Informatique  "
        -> "informatique"
    """

    if value is None:
        return ""

    text = str(value).strip().lower()

    # Suppression des accents
    text = unicodedata.normalize("NFD", text)

    text = "".join(
        char
        for char in text
        if unicodedata.category(char) != "Mn"
    )

    # Uniformisation des séparateurs
    text = text.replace("_", " ")
    text = text.replace("-", " ")

    # Suppression des caractères non alphanumériques
    text = re.sub(
        r"[^a-z0-9\s]",
        " ",
        text,
    )

    # Espaces multiples
    text = re.sub(
        r"\s+",
        " ",
        text,
    )

    return text.strip()


# ============================================================
# ALIAS DES SERIES BAC
# ============================================================

BAC_SERIES_ALIASES = {
    "a2": "A2",
    "serie a2": "A2",

    "c": "C",
    "serie c": "C",

    "d": "D",
    "serie d": "D",

    "s": "S",
    "serie s": "S",

    "techniques agricoles": "Techniques_agricoles",
    "technique agricole": "Techniques_agricoles",
    "technique": "Techniques_agricoles",

    "toute serie": "Toute_serie",
    "toutes series": "Toute_serie",
    "toutes les series": "Toute_serie",
    "toutes serie": "Toute_serie",
}


# ============================================================
# ALIAS DES MATIERES
# ============================================================

SUBJECT_ALIASES = {
    "mathematiques": "Mathematiques",
    "mathematique": "Mathematiques",
    "maths": "Mathematiques",
    "math": "Mathematiques",

    "physique": "Physique_Chimie",
    "chimie": "Physique_Chimie",
    "physique chimie": "Physique_Chimie",

    "svt": "SVT_Biologie",
    "svt biologie": "SVT_Biologie",
    "biologie": "SVT_Biologie",

    "francais": "Francais",
    "francais langue": "Francais",

    "anglais": "Anglais",

    "histoire geo": "Histoire_Geo",
    "histoire geographie": "Histoire_Geo",

    "economie": "Economie_Gestion",
    "gestion": "Economie_Gestion",
    "economie gestion": "Economie_Gestion",

    "informatique": "Informatique_NSI",
    "nsi": "Informatique_NSI",
    "informatique nsi": "Informatique_NSI",
}


# ============================================================
# ALIAS DES COMPETENCES
# ============================================================

SKILL_ALIASES = {
    "programmation": "programmation",

    "analyse": "analyse_de_donnees",
    "analyse de donnees": "analyse_de_donnees",
    "analyse donnees": "analyse_de_donnees",
    "data analyse": "analyse_de_donnees",
    "data analysis": "analyse_de_donnees",

    "communication": "communication",

    "creativite": "creativite",

    "dessin technique": "dessin_technique",

    "esprit analyse financiere": (
        "esprit_d_analyse_financiere"
    ),
    "esprit d analyse financiere": (
        "esprit_d_analyse_financiere"
    ),

    "expression orale": "expression_orale",

    "gestion de projet": "gestion_de_projet",

    "gout du terrain": "gout_du_terrain",

    "langues etrangeres": "langues_etrangeres",

    "leadership": "leadership",

    "manipulation laboratoire": (
        "manipulation_de_laboratoire"
    ),
    "manipulation de laboratoire": (
        "manipulation_de_laboratoire"
    ),

    "negociation": "negociation",

    "resolution de problemes": (
        "resolution_de_problemes"
    ),
    "resolution problemes": (
        "resolution_de_problemes"
    ),
    "resoudre des problemes": (
        "resolution_de_problemes"
    ),

    "rigueur scientifique": "rigueur_scientifique",

    "sens commercial": "sens_commercial",

    "sens organisation": "sens_de_l_organisation",
    "sens de organisation": "sens_de_l_organisation",

    "sensibilite environnementale": (
        "sensibilite_environnementale"
    ),

    "service client": "service_client",

    "travail equipe": "travail_d_equipe",
    "travail en equipe": "travail_d_equipe",
}


# ============================================================
# ALIAS DES CENTRES D'INTERET
# ============================================================

INTEREST_ALIASES = {
    "actualite economique": "actualite_economique",

    "agriculture": "agriculture",

    "architecture design": "architecture_design",

    "art creation": "art_et_creation",
    "art et creation": "art_et_creation",

    "cuisine": "cuisine",

    "droit justice": "droit_justice",

    "electronique": "electronique",

    "entrepreneuriat": "entrepreneuriat",
    "entreprise": "entrepreneuriat",

    "finance": "finance",

    "intelligence artificielle": (
        "intelligence_artificielle"
    ),
    "ia": "intelligence_artificielle",

    "jeux video": "jeux_video",

    "mecanique bricolage": (
        "mecanique_bricolage"
    ),

    "nature environnement": (
        "nature_environnement"
    ),

    "informatique": "nouvelles_technologies",
    "technologie": "nouvelles_technologies",
    "technologies": "nouvelles_technologies",
    "nouvelles technologies": (
        "nouvelles_technologies"
    ),

    "reseaux sociaux": "reseaux_sociaux",

    "sante": "sante",

    "sciences": "sciences",

    "sport": "sport",

    "tourisme culture": "tourisme_culture",

    "voyage": "voyage",
}


# ============================================================
# ALIAS DES ACTIVITES / PROJETS
# ============================================================

PROJECT_ALIASES = {
    "aucune activite extrascolaire notable":
        "Aucune activite extrascolaire notable",

    "aucune activite":
        "Aucune activite extrascolaire notable",

    "benevolat associatif":
        "Benevolat associatif",

    "club robotique electronique":
        "Club de robotique ou d'electronique",

    "club de robotique ou d electronique":
        "Club de robotique ou d'electronique",

    "concours scientifique olympiade":
        "Concours scientifique ou olympiade",

    "creation petite activite commerciale":
        "Creation d'une petite activite commerciale",

    "creation d une petite activite commerciale":
        "Creation d'une petite activite commerciale",

    "job ete restauration hotellerie":
        "Job d'ete en restauration ou hotellerie",

    "job d ete en restauration ou hotellerie":
        "Job d'ete en restauration ou hotellerie",

    "participation club debat droit":
        "Participation a un club de debat ou de droit",

    "participation a un club de debat ou de droit":
        "Participation a un club de debat ou de droit",

    "hackathon":
        "Participation a un hackathon",

    "participation hackathon":
        "Participation a un hackathon",

    "participation a un hackathon":
        "Participation a un hackathon",

    "projet construction maquette":
        "Projet de construction ou maquette",

    "projet informatique":
        "Projet informatique personnel",

    "projet informatique personnel":
        "Projet informatique personnel",

    "projet personnel":
        "Projet informatique personnel",

    "stage entreprise":
        "Stage en entreprise",

    "stage en exploitation agricole":
        "Stage en exploitation agricole",

    "stage laboratoire":
        "Stage en laboratoire",

    "voyage linguistique":
        "Voyage linguistique",
}


# ============================================================
# ALIAS DES PREFERENCES PROFESSIONNELLES
# ============================================================

PROFESSIONAL_PREFERENCE_ALIASES = {
    "grande entreprise":
        "Travailler dans une grande entreprise",

    "entreprise":
        "Travailler dans une grande entreprise",

    "creer sa propre entreprise":
        "Creer sa propre entreprise",

    "creer entreprise":
        "Creer sa propre entreprise",

    "entrepreneuriat":
        "Creer sa propre entreprise",

    "fonction publique":
        "Travailler dans la fonction publique",

    "public":
        "Travailler dans la fonction publique",

    "international":
        "Travailler a l'international",

    "travailler international":
        "Travailler a l'international",

    "ong":
        "Travailler dans une ONG ou une structure a impact social",

    "impact social":
        "Travailler dans une ONG ou une structure a impact social",

    "recherche":
        "Poursuivre en recherche ou en doctorat",

    "doctorat":
        "Poursuivre en recherche ou en doctorat",

    "recherche doctorat":
        "Poursuivre en recherche ou en doctorat",

    "pas encore de preference claire":
        "Pas encore de preference claire",

    "aucune preference":
        "Pas encore de preference claire",

    "pas de preference":
        "Pas encore de preference claire",
}


# ============================================================
# ALIAS ENVIRONNEMENT DE TRAVAIL
# ============================================================

WORK_ENVIRONMENT_ALIASES = {
    "bureau": "bureau",

    "laboratoire": "laboratoire",
    "lab": "laboratoire",

    "terrain": "terrain",

    "atelier": "atelier_chantier",
    "chantier": "atelier_chantier",
    "atelier chantier": "atelier_chantier",

    "contact client": "contact_client",
    "contact avec les clients": "contact_client",
    "clients": "contact_client",

    "mixte": "mixte",
    "environnement mixte": "mixte",
}


# ============================================================
# REGISTRES GLOBAUX
# ============================================================

MULTILABEL_ALIASES = {
    "matieres_preferees": SUBJECT_ALIASES,
    "competences_declarees": SKILL_ALIASES,
    "centres_interet": INTEREST_ALIASES,
    "activites_projets": PROJECT_ALIASES,
}


CATEGORICAL_ALIASES = {
    "serie_bac": BAC_SERIES_ALIASES,
    "preference_professionnelle":
        PROFESSIONAL_PREFERENCE_ALIASES,
    "environnement_travail_souhaite":
        WORK_ENVIRONMENT_ALIASES,
}


# ============================================================
# RESOLUTION CONTRE LES CLASSES DU MODELE
# ============================================================

def resolve_model_class(
    value: str,
    model_classes: list[str] | tuple[str, ...],
) -> str | None:
    """
    Cherche une classe réelle du modèle correspondant
    à une valeur.

    Ordre :
    1. correspondance exacte ;
    2. correspondance normalisée ;
    3. None.
    """

    if value is None:
        return None

    value_str = str(value).strip()

    if not value_str:
        return None

    classes = [
        str(item)
        for item in model_classes
    ]

    # Correspondance exacte
    if value_str in classes:
        return value_str

    # Correspondance normalisée
    normalized_value = normalize_text(
        value_str
    )

    for model_class in classes:
        if normalize_text(
            model_class
        ) == normalized_value:
            return model_class

    return None


# ============================================================
# NORMALISATION CATEGORIELLE
# ============================================================

def normalize_categorical_value(
    field: str,
    value: str | None,
    model_classes: list[str] | tuple[str, ...],
) -> str | None:
    """
    Convertit une valeur API en valeur réellement connue
    par le modèle.
    """

    if value is None:
        return None

    value = str(value).strip()

    if not value:
        return None

    # Valeur déjà connue
    resolved = resolve_model_class(
        value,
        model_classes,
    )

    if resolved is not None:
        return resolved

    # Alias
    aliases = CATEGORICAL_ALIASES.get(
        field,
        {},
    )

    alias_key = normalize_text(
        value
    )

    mapped_value = aliases.get(
        alias_key
    )

    if mapped_value is None:
        return None

    return resolve_model_class(
        mapped_value,
        model_classes,
    )


# ============================================================
# NORMALISATION MULTI-LABEL
# ============================================================

def normalize_multilabel_values(
    field: str,
    values: list[str] | None,
    model_classes: list[str] | tuple[str, ...],
) -> list[str]:
    """
    Convertit une liste de valeurs API vers les classes
    connues par le MultiLabelBinarizer.

    Les doublons sont supprimés.
    Les valeurs inconnues sont ignorées.
    """

    if not values:
        return []

    aliases = MULTILABEL_ALIASES.get(
        field,
        {},
    )

    normalized_values = []

    for value in values:

        if value is None:
            continue

        value = str(value).strip()

        if not value:
            continue

        # Valeur déjà connue
        resolved = resolve_model_class(
            value,
            model_classes,
        )

        if resolved is not None:
            if resolved not in normalized_values:
                normalized_values.append(
                    resolved
                )

            continue

        # Recherche par alias
        alias_key = normalize_text(
            value
        )

        mapped_value = aliases.get(
            alias_key
        )

        if mapped_value is None:
            continue

        resolved = resolve_model_class(
            mapped_value,
            model_classes,
        )

        if resolved is not None:
            if resolved not in normalized_values:
                normalized_values.append(
                    resolved
                )

    return normalized_values