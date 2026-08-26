from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # ==========================================
    # Application
    # ==========================================
    app_name: str = "ORIENT'IA API"
    app_version: str = "1.0.0"
    environment: str = "development"
    debug: bool = True

    # ==========================================
    # API
    # ==========================================
    api_prefix: str = "/api"

    # ==========================================
    # Frontend NextJS
    # ==========================================
    frontend_url: str = "http://localhost:3000"

    # ==========================================
    # CORS
    # ==========================================
    cors_origins: str = "http://localhost:3000"

    # ==========================================
    # LLM
    # ==========================================
    llm_provider: str = "openai"
    llm_model: str = ""
    llm_api_key: str | None = None

    # ==========================================
    # RAG
    # ==========================================
    vector_db_url: str | None = None
    vector_db_api_key: str | None = None
    embedding_model: str = ""

    # ==========================================
    # Machine Learning
    # ==========================================
    ml_model_path: str = "models/orientation/model.joblib"

    # ==========================================
    # Configuration Pydantic
    # ==========================================
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @property
    def cors_origins_list(self) -> list[str]:
        """
        Transforme la chaîne CORS en liste utilisable par FastAPI.
        Exemple:
        "http://localhost:3000,https://orientia.vercel.app"
        ->
        ["http://localhost:3000", "https://orientia.vercel.app"]
        """
        return [
            origin.strip()
            for origin in self.cors_origins.split(",")
            if origin.strip()
        ]


@lru_cache
def get_settings() -> Settings:
    """
    Retourne une instance unique de la configuration.
    """
    return Settings()