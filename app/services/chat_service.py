from uuid import uuid4

from app.schemas.chat import ChatRequest, ChatResponse


class ChatService:
    """
    Service principal du chatbot ORIENT'IA.

    Il détermine l'intention principale du message
    et choisit le traitement approprié.

    Pour le moment :
    - orientation personnalisée -> formrequest
    - autre demande -> answer

    Le branchement du RAG sera ajouté ensuite.
    """

    # ========================================================
    # DETECTION DE L'ORIENTATION
    # ========================================================

    @staticmethod
    def is_orientation_request(
        message: str,
    ) -> bool:
        """
        Détermine si l'utilisateur demande une orientation
        personnalisée nécessitant le formulaire de profil.
        """

        message = message.lower().strip()

        # ----------------------------------------------------
        # Expressions caractéristiques d'une orientation
        # personnalisée
        # ----------------------------------------------------

        orientation_patterns = [
            "quelle filière choisir",
            "quelle filiere choisir",
            "quel parcours choisir",
            "quelle formation choisir",
            "quelle formation me convient",
            "quelle filière me convient",
            "quelle filiere me convient",
            "quel parcours me convient",
            "quel métier choisir",
            "quel metier choisir",
            "quelle carrière choisir",
            "quelle carriere choisir",
            "que devrais-je étudier",
            "que devrais je etudier",
            "que puis-je étudier",
            "que puis je etudier",
            "quoi étudier",
            "quoi etudier",
            "où m'orienter",
            "ou m'orienter",
            "comment m'orienter",
            "aide-moi à choisir",
            "aide moi à choisir",
            "aidez-moi à choisir",
            "aidez moi à choisir",
            "je ne sais pas quelle filière",
            "je ne sais pas quelle filiere",
            "je ne sais pas quel parcours",
            "je ne sais pas quelle formation",
            "je veux choisir une filière",
            "je veux choisir une filiere",
            "je veux choisir un parcours",
            "je veux choisir une formation",
            "je cherche une filière pour moi",
            "je cherche une filiere pour moi",
            "je cherche un parcours pour moi",
            "je cherche une formation pour moi",
            "orientation professionnelle",
            "orientation scolaire",
            "conseil d'orientation",
            "conseils d'orientation",
        ]

        # ----------------------------------------------------
        # Mots indicateurs
        # ----------------------------------------------------

        orientation_words = [
            "orienter",
            "m'orienter",
            "orientation",
            "choisir",
        ]

        # ----------------------------------------------------
        # Expressions indiquant une demande personnalisée
        # ----------------------------------------------------

        personal_contexts = [
            "pour moi",
            "mon profil",
            "mes notes",
            "mes compétences",
            "mes competences",
            "mes intérêts",
            "mes interets",
            "mon avenir",
            "après mon bac",
            "apres mon bac",
        ]

        # ----------------------------------------------------
        # 1. Expression forte
        # ----------------------------------------------------

        if any(
            pattern in message
            for pattern in orientation_patterns
        ):
            return True

        # ----------------------------------------------------
        # 2. Combinaison orientation + contexte personnel
        # ----------------------------------------------------

        has_orientation_word = any(
            word in message
            for word in orientation_words
        )

        has_personal_context = any(
            context in message
            for context in personal_contexts
        )

        return (
            has_orientation_word
            and has_personal_context
        )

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
        # ORIENTATION
        # ====================================================

        if self.is_orientation_request(
            request.message
        ):
            return ChatResponse(
                type="formrequest",
                message=(
                    "Pour vous proposer une orientation "
                    "personnalisée, veuillez compléter "
                    "votre profil d'orientation."
                ),
                session_id=session_id,
                sources=[],
                recommendations=[],
                confidence=None,
                uncertainty=None,
                missing_information=[],
            )

        # ====================================================
        # AUTRE DEMANDE
        # ====================================================

        # TODO :
        # Remplacer cette branche par le moteur RAG.

        return ChatResponse(
            type="answer",
            message=(
                "Votre demande concerne les informations "
                "générales de l'assistant ORIENT'IA."
            ),
            session_id=session_id,
            sources=[],
            recommendations=[],
            confidence=None,
            uncertainty=None,
            missing_information=[],
        )


# ============================================================
# INSTANCE GLOBALE
# ============================================================

chat_service = ChatService()