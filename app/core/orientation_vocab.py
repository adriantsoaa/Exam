"""
Vocabulaire et normalisation des valeurs reçues par l'API
pour le système d'orientation ML.

IMPORTANT :
- Le frontend utilise des valeurs simples et stables.
- Le modèle ML utilise son propre vocabulaire interne.
- La conversion API -> vocabulaire ML est effectuée côté backend.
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

    Exemple :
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
    text = re.sub(r"[^a-z0-9\s]", " ", text)

    # Espaces multiples
    text = re.sub(r"\s+", " ", text)

    return text.strip()


# ============================================================
# ALIAS DES MATIERES
# ============================================================

SUBJECT_ALIASES = {
    "mathematiques": "Mathematiques",
    "maths": "Mathematiques",
    "mathematique": "Mathematiques",

    "physique": "Physique_Chimie",
    "physique chimie": "Physique_Chimie",
    "physique chimie": "Physique_Chimie",

    "svt": "SVT_Biologie",
    "svt biologie": "SVT_Biologie",
    "biologie": "SVT_Biologie",

    "francais": "Francais",
    "francais langue": "Francais",

    "anglais": "Anglais",

    "histoire geo": "Histoire_Geo",
    "histoire geographie": "Histoire_Geo",
    "histoire géographie": "Histoire_Geo",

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

    "resolution de problemes": "resolution_de_problemes",
    "resolution problemes": "resolution_de_problemes",
    "resoudre des problemes": "resolution_de_problemes",

    "communication": "communication",

    "travail equipe": "travail_d_equipe",
    "travail en equipe": "travail_d_equipe",

    "creativite": "creativite",
}


# ============================================================
# ALIAS DES CENTRES D'INTERET
# ============================================================

INTEREST_ALIASES = {
    "informatique": "nouvelles_technologies",

    "technologie": "nouvelles_technologies",
    "technologies": "nouvelles_technologies",
    "nouvelles technologies": "nouvelles_technologies",

    "intelligence artificielle": "intelligence_artificielle",
    "ia": "intelligence_artificielle",

    "programmation": "programmation",

    "entrepreneuriat": "entrepreneuriat",

    "sciences": "sciences",

    "mathematiques": "mathematiques",
    "mathematiques": "mathematiques",
}


# ============================================================
# ALIAS DES ACTIVITES / PROJETS
# ============================================================

PROJECT_ALIASES = {
    "developpement application": "Projet informatique personnel",
    "developpement d application": "Projet informatique personnel",
    "developpement application informatique": "Projet informatique personnel",
    "projet informatique": "Projet informatique personnel",
    "projet informatique personnel": "Projet informatique personnel",

    "hackathon": "Participation a un hackathon",
    "participation a un hackathon": "Participation a un hackathon",

    "projet personnel": "Projet informatique personnel",
}


# ============================================================
# ALIAS DES PREFERENCES PROFESSIONNELLES
# ============================================================

# ATTENTION :
# Ces valeurs sont des alias métier/API.
#
# Elles ne seront utilisées que si la valeur cible existe
# réellement dans les classes du modèle.
#
# Pour "informatique", nous ne faisons volontairement PAS
# d'invention du type :
#
#     informatique -> "Poursuivre en recherche ou en doctorat"
#
# car ce serait une correspondance arbitraire.

PROFESSIONAL_PREFERENCE_ALIASES = {
    "recherche": "Poursuivre en recherche ou en doctorat",
    "doctorat": "Poursuivre en recherche ou en doctorat",
    "recherche doctorat": "Poursuivre en recherche ou en doctorat",

    "grande entreprise": "Travailler dans une grande entreprise",

    "entreprise": "Travailler dans une grande entreprise",
}


# ============================================================
# ALIAS ENVIRONNEMENT DE TRAVAIL
# ============================================================

WORK_ENVIRONMENT_ALIASES = {
    "atelier": "atelier_chantier",
    "atelier chantier": "atelier_chantier",
    "chantier": "atelier_chantier",

    "bureau": "bureau",

    "contact client": "contact_client",
    "client": "contact_client",

    "laboratoire": "laboratoire",
    "lab": "laboratoire",

    "terrain": "terrain",

    "mixte": "mixte",
}


# ============================================================
# REGISTRE GLOBAL
# ============================================================

MULTILABEL_ALIASES = {
    "matieres_preferees": SUBJECT_ALIASES,
    "competences_declarees": SKILL_ALIASES,
    "centres_interet": INTEREST_ALIASES,
    "activites_projets": PROJECT_ALIASES,
}

BAC_SERIES_ALIASES = {
    "a2": "A2",
    "c": "C",
    "d": "D",
    "s": "S",
    "techniques agricoles": "Techniques_agricoles",
    "techniques agricoles": "Techniques_agricoles",
    "toute serie": "Toute_serie",
    "toutes series": "Toute_serie",
}

CATEGORICAL_ALIASES = {
    "serie_bac": BAC_SERIES_ALIASES,
    "preference_professionnelle": PROFESSIONAL_PREFERENCE_ALIASES,
    "environnement_travail_souhaite": WORK_ENVIRONMENT_ALIASES,
}


# ============================================================
# RESOLUTION CONTRE LES CLASSES DU MODELE
# ============================================================

def resolve_model_class(
    value: str,
    model_classes: list[str] | tuple[str, ...],
) -> str | None:
    """
    Cherche une classe réelle du modèle correspondant à une valeur.

    Ordre :
    1. correspondance exacte ;
    2. correspondance normalisée ;
    3. None si aucune classe ne correspond.

    Cette fonction évite d'envoyer au MultiLabelBinarizer
    des valeurs qu'il ne connaît pas.
    """

    if value is None:
        return None

    value_str = str(value).strip()

    if not value_str:
        return None

    classes = [str(item) for item in model_classes]

    # --------------------------------------------------------
    # 1. Correspondance exacte
    # --------------------------------------------------------

    if value_str in classes:
        return value_str

    # --------------------------------------------------------
    # 2. Correspondance normalisée
    # --------------------------------------------------------

    normalized_value = normalize_text(value_str)

    for model_class in classes:
        if normalize_text(model_class) == normalized_value:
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

    Une valeur inconnue devient None plutôt que d'être
    silencieusement envoyée au modèle.
    """

    if value is None:
        return None

    value = str(value).strip()

    if not value:
        return None

    # Première tentative : valeur déjà compatible
    resolved = resolve_model_class(
        value,
        model_classes,
    )

    if resolved is not None:
        return resolved

    # Deuxième tentative : alias
    aliases = CATEGORICAL_ALIASES.get(
        field,
        {},
    )

    alias_key = normalize_text(value)

    mapped_value = aliases.get(alias_key)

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
    Convertit une liste de valeurs API en valeurs connues
    par le MultiLabelBinarizer.

    Les doublons sont supprimés.

    Les valeurs qui ne peuvent pas être résolues sont ignorées.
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

        # ----------------------------------------------------
        # Valeur déjà connue du modèle
        # ----------------------------------------------------

        resolved = resolve_model_class(
            value,
            model_classes,
        )

        if resolved is not None:
            if resolved not in normalized_values:
                normalized_values.append(resolved)

            continue

        # ----------------------------------------------------
        # Alias API -> vocabulaire ML
        # ----------------------------------------------------

        alias_key = normalize_text(value)

        mapped_value = aliases.get(
            alias_key
        )

        if mapped_value is None:
            # On ignore les valeurs inconnues.
            #
            # Elles seront signalées par les logs du MLService.
            continue

        resolved = resolve_model_class(
            mapped_value,
            model_classes,
        )

        if resolved is not None:
            if resolved not in normalized_values:
                normalized_values.append(resolved)

    return normalized_values