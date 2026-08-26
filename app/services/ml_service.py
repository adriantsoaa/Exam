from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd

from app.core.orientation_vocab import (
    normalize_categorical_value,
    normalize_multilabel_values,
)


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

        # ----------------------------------------------------
        # Vérification du modèle
        # ----------------------------------------------------

        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                f"Modèle ML introuvable : {MODEL_PATH}"
            )

        # ----------------------------------------------------
        # Vérification des encodeurs
        # ----------------------------------------------------

        if not ENCODERS_PATH.exists():
            raise FileNotFoundError(
                f"Encodeurs ML introuvables : {ENCODERS_PATH}"
            )

        # ----------------------------------------------------
        # Chargement du modèle
        # ----------------------------------------------------

        print(
            f"Chargement du modèle : {MODEL_PATH}"
        )

        self.model = joblib.load(
            MODEL_PATH
        )

        # ----------------------------------------------------
        # Chargement des encodeurs
        # ----------------------------------------------------

        print(
            f"Chargement des encodeurs : {ENCODERS_PATH}"
        )

        self.mlbs = joblib.load(
            ENCODERS_PATH
        )

        print(
            "Modèle ML chargé avec succès."
        )

        # ----------------------------------------------------
        # Vérification des encodeurs
        # ----------------------------------------------------

        self._validate_encoders()

        # ----------------------------------------------------
        # Affichage du vocabulaire ML
        # ----------------------------------------------------

        self._print_model_vocabularies()


    # ========================================================
    # VALIDATION DES ENCODEURS
    # ========================================================

    def _validate_encoders(self):
        """
        Vérifie que les encodeurs nécessaires sont présents.
        """

        for column in FEATURES_MULTI:

            if column not in self.mlbs:
                raise KeyError(
                    "Encodeur MultiLabelBinarizer manquant "
                    f"pour la variable '{column}'."
                )

            mlb = self.mlbs[column]

            if not hasattr(mlb, "classes_"):
                raise TypeError(
                    "L'encodeur associé à "
                    f"'{column}' ne possède pas classes_."
                )


    # ========================================================
    # AFFICHAGE DU VOCABULAIRE
    # ========================================================

    def _print_model_vocabularies(self):
        """
        Affiche les classes réellement apprises par les
        MultiLabelBinarizer.

        Utile pour diagnostiquer les problèmes de vocabulaire.
        """

        print()
        print("=" * 60)
        print("VOCABULAIRE DU MODELE ML")
        print("=" * 60)

        for column in FEATURES_MULTI:

            classes = [
                str(value)
                for value
                in self.mlbs[column].classes_
            ]

            print()
            print(f"{column}:")
            print(classes)

        print()
        print("=" * 60)


    # ========================================================
    # ADAPTATION DU PROFIL API -> FORMAT MODELE
    # ========================================================

    def _profile_to_model_format(
        self,
        profile: dict,
    ) -> dict:
        """
        Transforme directement le nouveau contrat API
        vers le format attendu par le modèle ML.

        IMPORTANT :
        Le nouveau ProfileRequest contient déjà les notes
        sous la forme note_mathematiques, etc.

        Nous ne cherchons donc plus academic_results.
        """

        model_profile = {}

        # ====================================================
        # NOTES
        # ====================================================

        for column in FEATURES_NUM:

            value = profile.get(
                column,
                None,
            )

            if value is None:
                model_profile[column] = np.nan

            else:
                try:
                    model_profile[column] = float(
                        value
                    )

                except (
                    TypeError,
                    ValueError,
                ):
                    model_profile[column] = np.nan

        # ====================================================
        # SERIE DU BAC
        # ====================================================

        serie_bac = profile.get(
            "serie_bac",
            None,
        )

        model_profile[
            "serie_bac"
        ] = self._normalize_categorical(
            "serie_bac",
            serie_bac,
        )

        # ====================================================
        # PREFERENCE PROFESSIONNELLE
        # ====================================================

        preference = profile.get(
            "preference_professionnelle",
            None,
        )

        model_profile[
            "preference_professionnelle"
        ] = self._normalize_categorical(
            "preference_professionnelle",
            preference,
        )

        # ====================================================
        # ENVIRONNEMENT DE TRAVAIL
        # ====================================================

        environment = profile.get(
            "environnement_travail_souhaite",
            None,
        )

        model_profile[
            "environnement_travail_souhaite"
        ] = self._normalize_categorical(
            "environnement_travail_souhaite",
            environment,
        )

        # ====================================================
        # MATIERES PREFEREES
        # ====================================================

        model_profile[
            "matieres_preferees"
        ] = self._normalize_multilabel(
            "matieres_preferees",
            profile.get(
                "matieres_preferees",
                [],
            ),
        )

        # ====================================================
        # COMPETENCES
        # ====================================================

        model_profile[
            "competences_declarees"
        ] = self._normalize_multilabel(
            "competences_declarees",
            profile.get(
                "competences_declarees",
                [],
            ),
        )

        # ====================================================
        # CENTRES D'INTERET
        # ====================================================

        model_profile[
            "centres_interet"
        ] = self._normalize_multilabel(
            "centres_interet",
            profile.get(
                "centres_interet",
                [],
            ),
        )

        # ====================================================
        # ACTIVITES / PROJETS
        # ====================================================

        model_profile[
            "activites_projets"
        ] = self._normalize_multilabel(
            "activites_projets",
            profile.get(
                "activites_projets",
                [],
            ),
        )

        return model_profile


    # ========================================================
    # OBTENIR MODELE CATEGORIEL
    # ========================================================
    
    def _get_categorical_model_classes(self, field: str) -> list[str]:
        """
        Récupère les classes réellement apprises par le OneHotEncoder
        pour une variable catégorielle.
        """
        encoder = (
            self.model
            .named_steps["prep"]
            .named_transformers_["cat"]
            .named_steps["onehot"]
        )

        fields = FEATURES_CAT

        try:
            index = fields.index(field)
        except ValueError:
            raise KeyError(
                f"Variable catégorielle inconnue : {field}"
            )

        return [
            str(value)
            for value in encoder.categories_[index]
        ]

    # ========================================================
    # NORMALISATION CATEGORIELLE
    # ========================================================

    def _normalize_categorical(
        self,
        field: str,
        value: str | None,
    ) -> str | None:
        """
        Normalise une variable catégorielle en fonction
        des classes réellement apprises par le modèle.
        """
        if value is None:
            return None

        model_classes = self._get_categorical_model_classes(
            field
        )

        return normalize_categorical_value(
            field=field,
            value=value,
            model_classes=model_classes,
        )

    # ========================================================
    # NORMALISATION MULTI-LABEL
    # ========================================================

    def _normalize_multilabel(
        self,
        field: str,
        values: list[str] | None,
    ) -> list[str]:
        """
        Convertit les valeurs API vers les classes réellement
        apprises par le MultiLabelBinarizer.

        Les valeurs non reconnues sont ignorées mais affichées
        dans les logs afin d'éviter les pertes silencieuses.
        """

        if not values:
            return []

        mlb = self.mlbs[field]

        model_classes = [
            str(value)
            for value
            in mlb.classes_
        ]

        normalized = normalize_multilabel_values(
            field=field,
            values=values,
            model_classes=model_classes,
        )

        # ----------------------------------------------------
        # Diagnostic des valeurs non reconnues
        # ----------------------------------------------------

        if len(normalized) < len(
            [
                value
                for value in values
                if value is not None
                and str(value).strip()
            ]
        ):

            print()
            print(
                f"[ML WARNING] Certaines valeurs de "
                f"'{field}' n'ont pas pu être reconnues."
            )

            print(
                "Valeurs reçues :",
                values,
            )

            print(
                "Valeurs reconnues :",
                normalized,
            )

            print(
                "Classes du modèle :",
                model_classes,
            )

        return normalized


    # ========================================================
    # CREATION DU DATAFRAME
    # ========================================================

    def _profile_to_dataframe(
        self,
        profile: dict,
    ) -> pd.DataFrame:
        """
        Transforme le profil API en DataFrame exactement
        compatible avec le modèle ML.
        """

        profile = self._profile_to_model_format(
            profile
        )

        # ====================================================
        # VARIABLES SIMPLES
        # ====================================================

        row = {}

        for column in FEATURES_NUM:

            row[column] = profile.get(
                column,
                np.nan,
            )

        for column in FEATURES_CAT:

            row[column] = profile.get(
                column,
                None,
            )

        df_row = pd.DataFrame(
            [row]
        )

        # ====================================================
        # VARIABLES MULTI-LABEL
        # ====================================================

        multi_parts = []

        for column in FEATURES_MULTI:

            values = profile.get(
                column,
                [],
            )

            if values is None:
                values = []

            mlb = self.mlbs[column]

            # ------------------------------------------------
            # Sécurité supplémentaire :
            # le MultiLabelBinarizer ne doit recevoir que des
            # classes qu'il connaît.
            # ------------------------------------------------

            allowed_classes = set(
                str(value)
                for value
                in mlb.classes_
            )

            safe_values = [
                value
                for value in values
                if value in allowed_classes
            ]

            encoded = mlb.transform(
                [safe_values]
            )

            encoded_df = pd.DataFrame(
                encoded,
                columns=[
                    f"{column}__{value}"
                    for value in mlb.classes_
                ],
            )

            multi_parts.append(
                encoded_df
            )

        # ----------------------------------------------------
        # Assemblage final
        # ----------------------------------------------------

        df_multi = pd.concat(
            multi_parts,
            axis=1,
        )

        final_df = pd.concat(
            [
                df_row,
                df_multi,
            ],
            axis=1,
        )

        return final_df


    # ========================================================
    # PREDICTION
    # ========================================================

    def predict(
        self,
        profile: dict,
    ) -> dict:
        """
        Retourne le classement complet des parcours
        avec leurs probabilités.
        """

        X = self._profile_to_dataframe(
            profile
        )

        # ----------------------------------------------------
        # Diagnostic temporaire
        # ----------------------------------------------------

        print()
        print("=" * 60)
        print("FEATURES ENVOYEES AU MODELE")
        print("=" * 60)

        print(X.to_string())

        print("=" * 60)

        # ----------------------------------------------------
        # Vérification de la compatibilité des features
        # ----------------------------------------------------

        if hasattr(
            self.model,
            "feature_names_in_",
        ):

            expected = list(
                self.model.feature_names_in_
            )

            actual = list(
                X.columns
            )

            missing = [
                feature
                for feature in expected
                if feature not in actual
            ]

            extra = [
                feature
                for feature in actual
                if feature not in expected
            ]

            if missing:
                raise ValueError(
                    "Features attendues par le modèle "
                    f"mais absentes du DataFrame : {missing}"
                )

            if extra:
                X = X.drop(
                    columns=extra
                )

            X = X[
                expected
            ]

        # ----------------------------------------------------
        # Prediction
        # ----------------------------------------------------

        probabilities = (
            self.model.predict_proba(X)[0]
        )

        classes = self.model.classes_

        order = np.argsort(
            probabilities
        )[::-1]

        results = []

        for index in order:

            results.append(
                {
                    "parcours": str(
                        classes[index]
                    ),

                    "probabilite": round(
                        float(
                            probabilities[index]
                        ),
                        3,
                    ),
                }
            )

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
        top_k: int = 3,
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

    def _get_model_name(
        self,
    ) -> str:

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