from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd


# ============================================================
# CHEMINS
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

MODEL_PATH = (
    BASE_DIR
    / "models"
    / "orientation"
    / "modele_orientation.joblib"
)

ENCODERS_PATH = (
    BASE_DIR
    / "models"
    / "orientation"
    / "encodeurs_multilabel.joblib"
)


# ============================================================
# FEATURES ATTENDUES PAR LE MODELE
# ============================================================

FEATURES_NUM = [
    "note_mathematiques",
    "note_physique_chimie",
    "note_svt_biologie",
    "note_francais",
    "note_anglais",
    "note_histoire_geo",
    "note_economie_gestion",
    "note_informatique_nsi",
]

FEATURES_CAT = [
    "serie_bac",
    "preference_professionnelle",
    "environnement_travail_souhaite",
]

FEATURES_MULTI = [
    "matieres_preferees",
    "competences_declarees",
    "centres_interet",
    "activites_projets",
]


# ============================================================
# SERVICE ML
# ============================================================

class MLService:

    def __init__(self):

        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                f"Modèle ML introuvable : {MODEL_PATH}"
            )

        if not ENCODERS_PATH.exists():
            raise FileNotFoundError(
                f"Encodeurs ML introuvables : {ENCODERS_PATH}"
            )

        print(f"Chargement du modèle : {MODEL_PATH}")
        self.model = joblib.load(MODEL_PATH)

        print(f"Chargement des encodeurs : {ENCODERS_PATH}")
        self.mlbs = joblib.load(ENCODERS_PATH)

        print("Modèle ML chargé avec succès.")


    # ========================================================
    # ADAPTATION DU PROFIL API -> FORMAT MODELE
    # ========================================================

    def _profile_to_model_format(
        self,
        profile: dict
    ) -> dict:
        """
        Transforme le profil reçu depuis l'API
        au format exact attendu par le modèle ML.
        """

        model_profile = {}

        # ----------------------------------------------------
        # NOTES
        # ----------------------------------------------------

        academic_results = profile.get(
            "academic_results",
            []
        )

        # Initialisation des notes à NaN
        for column in FEATURES_NUM:
            model_profile[column] = np.nan

        # Conversion :
        # subject + grade -> note_xxx

        subject_mapping = {
            "Mathematiques": "note_mathematiques",
            "Physique_Chimie": "note_physique_chimie",
            "SVT_Biologie": "note_svt_biologie",
            "Francais": "note_francais",
            "Anglais": "note_anglais",
            "Histoire_Geo": "note_histoire_geo",
            "Economie_Gestion": "note_economie_gestion",
            "Informatique_NSI": "note_informatique_nsi",
        }

        for result in academic_results:

            subject = result.get("subject")
            grade = result.get("grade")

            if (
                subject in subject_mapping
                and grade is not None
            ):
                model_profile[
                    subject_mapping[subject]
                ] = grade


        # ----------------------------------------------------
        # VARIABLES CATEGORIELLES
        # ----------------------------------------------------

        model_profile["serie_bac"] = profile.get(
            "bac_series",
            None
        )

        career_preferences = profile.get(
            "career_preferences",
            []
        )

        model_profile[
            "preference_professionnelle"
        ] = (
            career_preferences[0]
            if career_preferences
            else None
        )

        work_environment = profile.get(
            "work_environment",
            []
        )

        model_profile[
            "environnement_travail_souhaite"
        ] = (
            work_environment[0]
            if work_environment
            else None
        )


        # ----------------------------------------------------
        # VARIABLES MULTI-LABEL
        # ----------------------------------------------------

        model_profile[
            "matieres_preferees"
        ] = profile.get(
            "preferred_subjects",
            []
        )

        model_profile[
            "competences_declarees"
        ] = profile.get(
            "skills",
            []
        )

        model_profile[
            "centres_interet"
        ] = profile.get(
            "interests",
            []
        )

        model_profile[
            "activites_projets"
        ] = profile.get(
            "projects",
            []
        )

        return model_profile


    # ========================================================
    # CREATION DU DATAFRAME
    # ========================================================

    def _profile_to_dataframe(
        self,
        profile: dict
    ) -> pd.DataFrame:

        """
        Transforme le profil API en DataFrame
        exactement compatible avec le pipeline ML.
        """

        profile = self._profile_to_model_format(
            profile
        )

        row = {}

        # ----------------------------------------------------
        # Numériques
        # ----------------------------------------------------

        for column in FEATURES_NUM:
            row[column] = profile.get(
                column,
                np.nan
            )

        # ----------------------------------------------------
        # Catégorielles
        # ----------------------------------------------------

        for column in FEATURES_CAT:
            row[column] = profile.get(
                column,
                None
            )

        df_row = pd.DataFrame([row])


        # ----------------------------------------------------
        # Multi-label
        # ----------------------------------------------------

        multi_parts = []

        for column in FEATURES_MULTI:

            values = profile.get(
                column,
                []
            )

            if values is None:
                values = []

            mlb = self.mlbs[column]

            encoded = mlb.transform(
                [values]
            )

            encoded_df = pd.DataFrame(
                encoded,
                columns=[
                    f"{column}__{value}"
                    for value in mlb.classes_
                ]
            )

            multi_parts.append(
                encoded_df
            )

        df_multi = pd.concat(
            multi_parts,
            axis=1
        )

        return pd.concat(
            [
                df_row,
                df_multi
            ],
            axis=1
        )


    # ========================================================
    # PREDICTION
    # ========================================================

    def predict(
        self,
        profile: dict
    ) -> dict:

        """
        Retourne le classement complet
        des parcours avec leurs probabilités.
        """

        X = self._profile_to_dataframe(
            profile
        )

        probabilities = (
            self.model.predict_proba(X)[0]
        )

        classes = self.model.classes_

        order = np.argsort(
            probabilities
        )[::-1]

        results = []

        for index in order:

            results.append({
                "parcours": str(
                    classes[index]
                ),
                "probabilite": round(
                    float(
                        probabilities[index]
                    ),
                    3
                ),
            })

        return {
            "source": "modele_ml",
            "modele": self._get_model_name(),
            "resultats": results,
        }


    # ========================================================
    # TOP K
    # ========================================================

    def predict_top_k(
        self,
        profile: dict,
        top_k: int = 3
    ) -> dict:

        result = self.predict(
            profile
        )

        result["resultats"] = (
            result["resultats"][:top_k]
        )

        return result


    # ========================================================
    # NOM DU MODELE
    # ========================================================

    def _get_model_name(self) -> str:

        try:
            return type(
                self.model[-1]
            ).__name__

        except Exception:
            return type(
                self.model
            ).__name__


# ============================================================
# INSTANCE GLOBALE
# ============================================================

ml_service = MLService()