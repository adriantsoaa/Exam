from pydantic import BaseModel, Field

from app.schemas.common import Source


class FormationSummary(BaseModel):
    id: str
    name: str
    mention: str | None = None
    level: str | None = None


class FormationDetail(FormationSummary):
    diploma: str | None = None

    subjects: list[str] = Field(
        default_factory=list
    )

    skills: list[str] = Field(
        default_factory=list
    )

    prerequisites: list[str] = Field(
        default_factory=list
    )

    career_opportunities: list[str] = Field(
        default_factory=list
    )

    sources: list[Source] = Field(
        default_factory=list
    )