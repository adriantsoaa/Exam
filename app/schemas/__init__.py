from app.schemas.chat import ChatRequest, ChatResponse
from app.schemas.common import (
    ErrorResponse,
    HealthResponse,
    Source,
)
from app.schemas.formation import (
    FormationDetail,
    FormationSummary,
)
from app.schemas.orientation import (
    OrientationRequest,
    OrientationResponse,
    Recommendation,
    RecommendationFactor,
)
from app.schemas.profile import (
    AcademicResult,
    StudentProfile,
)

__all__ = [
    "AcademicResult",
    "ChatRequest",
    "ChatResponse",
    "ErrorResponse",
    "FormationDetail",
    "FormationSummary",
    "HealthResponse",
    "OrientationRequest",
    "OrientationResponse",
    "Recommendation",
    "RecommendationFactor",
    "Source",
    "StudentProfile",
]