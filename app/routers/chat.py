from fastapi import APIRouter, HTTPException

from app.schemas.chat import ChatRequest, ChatResponse
from app.services.rag_service import rag_service


router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)


@router.post("", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Pose une question au système RAG ORIENT'IA.
    """

    try:
        result = rag_service.answer(request.message)

        return ChatResponse(
            answer=result.get("answer", ""),
            sources=result.get("sources", []),
            chunks=result.get("chunks", 0),
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors du traitement de la question : {str(e)}"
        )