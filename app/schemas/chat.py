from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.common import Source
from app.schemas.profile import ProfileRequest


# ============================================================
# RESULTATS DU MODELE ML
# ============================================================

class Recommendation(BaseModel):
    """
    Une recommandation individuelle du modèle ML.
    """

    parcours: str

    probabilite: float = Field(
        ge=0,
        le=1,
    )


class MLResult(BaseModel):
    """
    Résultat complet retourné par le modèle ML.
    """

    source: str

    modele: str

    resultats: list[Recommendation] = Field(
        default_factory=list
    )


# ============================================================
# CHAT REQUEST
# ============================================================

class ChatRequest(BaseModel):
    """
    Requête envoyée au chatbot ORIENT'IA.
    """

    message: str = Field(
        min_length=1,
        max_length=5000,
    )

    session_id: str | None = None

    profile: ProfileRequest | None = None


# ============================================================
# CHAT RESPONSE
# ============================================================

class ChatResponse(BaseModel):
    """
    Réponse standardisée du chatbot ORIENT'IA.
    """

    type: Literal[
        "answer",
        "formrequest",
        "recommendation",
    ]

    message: str

    session_id: str

    sources: list[Source] = Field(
        default_factory=list
    )

    recommendations: MLResult | None = None

    confidence: float | None = Field(
        default=None,
        ge=0,
        le=1,
    )

    uncertainty: str | None = None

    missing_information: list[str] = Field(
        default_factory=list
    )