from typing import List, Optional

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(
        ...,
        min_length=1,
        description="Question de l'utilisateur"
    )


class Source(BaseModel):
    id: Optional[str] = None
    name: str
    page: Optional[str] = None
    title: Optional[str] = None
    url: Optional[str] = None
    source_type: Optional[str] = None
    consulted_at: Optional[str] = None
    excerpt: Optional[str] = None


class ChatResponse(BaseModel):
    answer: str
    sources: List[Source] = Field(default_factory=list)
    chunks: int = 0