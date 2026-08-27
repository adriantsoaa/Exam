from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.routers import (
    chat,
    evaluation,
    formations,
    health,
    orientation,
)


settings = get_settings()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "API backend du système ORIENT'IA "
        "d'aide à l'orientation pédagogique."
    ),
)


# ==========================================
# CORS
# ==========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "https://orient-ia-front.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==========================================
# Routers
# ==========================================

app.include_router(
    health.router,
    prefix=settings.api_prefix,
)

app.include_router(
    chat.router,
    prefix=settings.api_prefix,
)

app.include_router(
    orientation.router,
    prefix=settings.api_prefix,
)

app.include_router(
    formations.router,
    prefix=settings.api_prefix,
)

app.include_router(
    evaluation.router,
    prefix=settings.api_prefix,
)


# ==========================================
# Root
# ==========================================

@app.get("/")
def root() -> dict:
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "status": "online",
    }