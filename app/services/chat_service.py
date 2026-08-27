from uuid import uuid4

from app.schemas.chat import (
    ChatRequest,
    ChatResponse,
)

from app.services.orientation_service import (
    orientation_service,
)

from app.services.rag_service import (
    rag_service,
)


class ChatService:
    """
    Service principal du chatbot ORIENT'IA.

    Trois branches principales :

    1. Orientation personnalisée
       → formulaire
       → modèle ML

    2. Demande générale
       → RAG

    3. Gestion de session
    """


    # ========================================================
    # DETECTION ORIENTATION
    # ========================================================

    @staticmethod
    def is_orientation_request(
        message: str,
    ) -> bool:

        message = (
            message
            .lower()
            .strip()
        )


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


        orientation_words = [
            "orienter",
            "m'orienter",
            "orientation",
            "choisir",
        ]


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


        if any(
            pattern in message
            for pattern in orientation_patterns
        ):

            return True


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
    # TRAITEMENT
    # ========================================================

    def process(
        self,
        request: ChatRequest,
    ) -> ChatResponse:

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

            # ------------------------------------------------
            # PAS DE PROFIL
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

            profile = (
                request.profile.model_dump(
                    exclude_none=False
                )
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


            confidence = None


            if (
                ml_result.get(
                    "resultats"
                )
                and len(
                    ml_result[
                        "resultats"
                    ]
                ) > 0
            ):

                confidence = float(
                    ml_result[
                        "resultats"
                    ][0][
                        "probabilite"
                    ]
                )


            return ChatResponse(
                type="recommendation",

                message=(
                    "Voici les parcours qui "
                    "correspondent le mieux "
                    "à votre profil selon "
                    "notre modèle d'orientation."
                ),

                session_id=session_id,

                sources=[],

                recommendations=ml_result,

                confidence=confidence,

                uncertainty=None,

                missing_information=[],
            )


        # ====================================================
        # RAG
        # ====================================================

        try:

            rag_result = (
                rag_service.answer(
                    request.message
                )
            )


            return ChatResponse(

                type="answer",

                message=rag_result[
                    "message"
                ],

                session_id=session_id,

                sources=rag_result[
                    "sources"
                ],

                recommendations=None,

                confidence=rag_result.get(
                    "confidence"
                ),

                uncertainty=None,

                missing_information=[],
            )


        except Exception as error:

            print(
                "[RAG ERROR]",
                error,
            )


            return ChatResponse(

                type="answer",

                message=(
                    "Désolé, le service "
                    "d'information documentaire "
                    "est temporairement indisponible."
                ),

                session_id=session_id,

                sources=[],

                recommendations=None,

                confidence=0.0,

                uncertainty=(
                    "rag_unavailable"
                ),

                missing_information=[],
            )


# ============================================================
# INSTANCE
# ============================================================

chat_service = ChatService()