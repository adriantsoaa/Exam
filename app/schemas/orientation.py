from pydantic import BaseModel


class Recommendation(BaseModel):
    parcours: str
    probabilite: float


class MLResult(BaseModel):
    source: str
    modele: str
    resultats: list[Recommendation]


class OrientationResponse(BaseModel):
    recommendations: MLResult