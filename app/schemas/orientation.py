from pydantic import BaseModel, Field

from app.schemas.common import Source
from app.schemas.profile import StudentProfile


class OrientationRequest(BaseModel):
    profile: StudentProfile


class RecommendationFactor(BaseModel):
    factor: str
    contribution: float | None = None
    explanation: str


class Recommendation(BaseModel):
    formation_id: str
    formation_name: str

    score: float | None = Field(
        default=None,
        ge=0,
        le=1,
    )

    rank: int | None = None

    factors: list[RecommendationFactor] = Field(
        default_factory=list
    )

    explanation: str | None = None

    sources: list[Source] = Field(
        default_factory=list
    )


class OrientationResponse(BaseModel):
    recommendations: list[Recommendation]

    confidence: float | None = Field(
        default=None,
        ge=0,
        le=1,
    )

    uncertainty: str | None = None

    missing_information: list[str] = Field(
        default_factory=list
    )

    disclaimer: str = (
        "ORIENT’IA fournit une aide à l’orientation "
        "et ne remplace pas une décision pédagogique "
        "ou administrative officielle."
    )