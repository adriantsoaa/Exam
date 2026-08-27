from uuid import uuid4
import re
import unicodedata

from app.schemas.chat import ChatRequest, ChatResponse
from app.services.orientation_service import orientation_service


class ChatService:
    """
    Service principal du chatbot ORIENT'IA.

    Responsabilités actuelles :

    1. Détecter une demande d'orientation personnalisée.
    2. Demander le profil si nécessaire.
    3. Lancer le moteur ML lorsque le profil est fourni.
    4. Préparer la future branche RAG pour les demandes générales.

    Le RAG n'est volontairement pas branché ici pour le moment.
    """

    # ========================================================
    # NORMALISATION DU MESSAGE
    # ========================================================

    @staticmethod
    def normalize_message(message: str) -> str:
        """
        Normalise le texte utilisateur afin de rendre la
        détection d'intention indépendante des accents,
        majuscules et espaces inutiles.

        Exemple :

            "Peux-tu m'aider à choisir ?"
            ->
            "peux tu m aider a choisir"

        "Quelle FILIÈRE choisir ?"
            ->
            "quelle filiere choisir"
        """

        if not message:
            return ""

        text = str(message).strip().lower()

        # Suppression des accents
        text = unicodedata.normalize(
            "NFD",
            text,
        )

        text = "".join(
            char
            for char in text
            if unicodedata.category(char) != "Mn"
        )

        # Remplacement de la ponctuation par des espaces
        text = re.sub(
            r"[^a-z0-9\s]",
            " ",
            text,
        )

        # Réduction des espaces multiples
        text = re.sub(
            r"\s+",
            " ",
            text,
        )

        return text.strip()

    # ========================================================
    # DETECTION DE L'ORIENTATION
    # ========================================================

    @classmethod
    def is_orientation_request(
        cls,
        message: str,
    ) -> bool:
        """
        Détermine si le message correspond à une demande
        d'orientation personnalisée.

        La détection repose sur plusieurs familles de mots :

        - demandes explicites d'orientation ;
        - choix de parcours / formation / métier ;
        - aide à la décision ;
        - contexte personnel.

        La normalisation permet de gérer les accents et
        différentes formulations.
        """

        message = cls.normalize_message(message)

        if not message:
            return False

        # ====================================================
        # 1. EXPRESSIONS EXPLICITES
        # ====================================================

        explicit_patterns = [
            # Filière
            r"quelle filiere choisir",
            r"quelle filiere me convient",
            r"quelle filiere pour moi",
            r"quelle filiere me correspond",
            r"je ne sais pas quelle filiere",
            r"je veux choisir une filiere",
            r"je cherche une filiere",

            # Parcours
            r"quel parcours choisir",
            r"quel parcours me convient",
            r"quel parcours pour moi",
            r"quel parcours me correspond",
            r"je ne sais pas quel parcours",
            r"je veux choisir un parcours",
            r"je cherche un parcours",

            # Formation
            r"quelle formation choisir",
            r"quelle formation me convient",
            r"quelle formation pour moi",
            r"quelle formation me correspond",
            r"je ne sais pas quelle formation",
            r"je veux choisir une formation",
            r"je cherche une formation",

            # Métier
            r"quel metier choisir",
            r"quel metier me convient",
            r"quel metier pour moi",
            r"quel metier me correspond",

            # Carrière
            r"quelle carriere choisir",
            r"quelle carriere me convient",

            # Études
            r"que devrais je etudier",
            r"que puis je etudier",
            r"quoi etudier",
            r"que dois je etudier",
            r"quelles etudes choisir",
            r"quelles etudes faire",

            # Orientation
            r"orientation professionnelle",
            r"orientation scolaire",
            r"conseil orientation",
            r"conseils orientation",
            r"besoin orientation",
            r"besoin aide orientation",
            r"aide orientation",

            # Orientation directe
            r"ou m orienter",
            r"comment m orienter",
            r"vers quelle filiere m orienter",
            r"vers quel parcours m orienter",
            r"vers quelle formation m orienter",
        ]

        for pattern in explicit_patterns:
            if re.search(pattern, message):
                return True

        # ====================================================
        # 2. DEMANDE D'AIDE + CHOIX
        # ====================================================

        has_help_word = any(
            word in message
            for word in [
                "aide",
                "aider",
                "conseil",
                "conseiller",
                "recommande",
                "recommandation",
            ]
        )

        has_choice_word = any(
            word in message
            for word in [
                "choisir",
                "choix",
                "selectionner",
                "selection",
                "decider",
                "decision",
            ]
        )

        has_orientation_context = any(
            word in message
            for word in [
                "filiere",
                "parcours",
                "formation",
                "metier",
                "carriere",
                "etude",
                "etudes",
                "universite",
                "universitaire",
                "avenir",
                "orientation",
            ]
        )

        if (
            has_help_word
            and has_choice_word
        ):
            return True

        if (
            has_help_word
            and has_orientation_context
        ):
            return True

        # ====================================================
        # 3. ORIENTATION + CONTEXTE PERSONNEL
        # ====================================================

        has_orientation_word = any(
            word in message
            for word in [
                "orienter",
                "orientation",
                "filiere",
                "parcours",
                "formation",
                "metier",
                "carriere",
            ]
        )

        has_personal_context = any(
            expression in message
            for expression in [
                "pour moi",
                "mon profil",
                "mes notes",
                "mes competences",
                "mes interets",
                "mon avenir",
                "apres mon bac",
                "apres le bac",
                "apres bac",
                "pour mon avenir",
            ]
        )

        if (
            has_orientation_word
            and has_personal_context
        ):
            return True

        # ====================================================
        # 4. DEMANDE PERSONNELLE DIRECTE
        # ====================================================

        personal_orientation_patterns = [
            r"je veux savoir quelle filiere",
            r"je veux savoir quel parcours",
            r"je veux savoir quelle formation",
            r"je veux savoir quel metier",
            r"je voudrais savoir quelle filiere",
            r"je voudrais savoir quel parcours",
            r"je voudrais savoir quelle formation",
            r"je voudrais savoir quel metier",
            r"pouvez vous me conseiller",
            r"peux tu me conseiller",
            r"peux tu m aider",
            r"pouvez vous m aider",
        ]

        if any(
            re.search(
                pattern,
                message,
            )
            for pattern in personal_orientation_patterns
        ):
            # Ces formulations deviennent une demande
            # d'orientation lorsqu'elles sont associées à
            # un contexte scolaire/professionnel.
            if has_orientation_context:
                return True

        return False

    # ========================================================
    # TRAITEMENT DU MESSAGE
    # ========================================================

    def process(
        self,
        request: ChatRequest,
    ) -> ChatResponse:
        """
        Traite une requête chatbot.
        """

        session_id = (
            request.session_id
            or str(uuid4())
        )

        # ====================================================
        # CAS ORIENTATION
        # ====================================================

        if self.is_orientation_request(
            request.message
        ):

            # ------------------------------------------------
            # AUCUN PROFIL FOURNI
            # ------------------------------------------------

            if request.profile is None:

                return ChatResponse(
                    type="formrequest",
                    message=(
                        "Pour vous proposer une "
                        "orientation personnalisée, "
                        "veuillez compléter votre profil "
                        "d'orientation."
                    ),
                    session_id=session_id,
                    sources=[],
                    recommendations=None,
                    confidence=None,
                    uncertainty=None,
                    missing_information=[],
                )

            # ------------------------------------------------
            # PROFIL FOURNI
            # ------------------------------------------------

            profile = request.profile.model_dump(
                exclude_none=False
            )

            orientation_result = (
                orientation_service.recommend(
                    profile
                )
            )

            ml_result = (
                orientation_result[
                    "recommendations"
                ]
            )

            # ------------------------------------------------
            # CONFIANCE
            # ------------------------------------------------

            confidence = None

            if (
                ml_result.get("resultats")
                and len(
                    ml_result["resultats"]
                ) > 0
            ):
                confidence = float(
                    ml_result["resultats"][0][
                        "probabilite"
                    ]
                )

            return ChatResponse(
                type="recommendation",
                message=(
                    "Voici les parcours qui correspondent "
                    "le mieux à votre profil selon notre "
                    "modèle d'orientation."
                ),
                session_id=session_id,
                sources=[],
                recommendations=ml_result,
                confidence=confidence,
                uncertainty=None,
                missing_information=[],
            )

        # ====================================================
        # DEMANDE GENERALE
        # ====================================================

        # TODO :
        # Brancher ici le moteur RAG.
        #
        # Pour l'instant, on conserve une réponse
        # temporaire sans modifier le RAG.

        return ChatResponse(
            type="answer",
            message=(
                "Votre demande concerne les informations "
                "générales de l'assistant ORIENT'IA."
            ),
            session_id=session_id,
            sources=[],
            recommendations=None,
            confidence=None,
            uncertainty=None,
            missing_information=[],
        )


# ============================================================
# INSTANCE GLOBALE
# ============================================================

chat_service = ChatService()