from uuid import uuid4

from fastapi import APIRouter

from app.schemas.chat import ChatRequest, ChatResponse


router = APIRouter(
    prefix="/chat",
    tags=["Chat"],
)


@router.post(
    "",
    response_model=ChatResponse,
)
def chat(request: ChatRequest) -> ChatResponse:
    """
    Endpoint principal du chatbot ORIENT'IA.

    La logique agentique sera intégrée ultérieurement.
    """

    session_id = request.session_id or str(uuid4())

    return ChatResponse(
        message=(
            "Votre demande a bien été reçue. "
            "L'assistant ORIENT'IA sera connecté "
            "au moteur d'orientation dans une prochaine étape."
        ),
        session_id=session_id,
        sources=[],
        recommendations=[],
        confidence=None,
        uncertainty="Le moteur d'orientation n'est pas encore activé.",
        missing_information=[],
    )