from pydantic import BaseModel, Field


class Source(BaseModel):
    """
    Source utilisée pour justifier une information.
    """

    id: str | None = None
    title: str
    url: str | None = None
    source_type: str | None = None
    consulted_at: str | None = None

    # Passage réellement utilisé par le RAG
    excerpt: str | None = None


class ErrorResponse(BaseModel):
    detail: str


class HealthResponse(BaseModel):
    status: str
    version: str