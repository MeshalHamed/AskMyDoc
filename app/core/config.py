from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration loaded from environment variables or .env."""

    app_name: str = "AskMyDoc"
    app_version: str = "1.0.0"
    api_prefix: str = "/api/v1"

    groq_api_key: str = Field(..., validation_alias="GROQ_API_KEY")
    groq_model: str = Field(
        default="llama-3.3-70b-versatile",
        validation_alias="GROQ_MODEL",
    )
    groq_timeout_seconds: float = Field(
        default=60.0,
        validation_alias="GROQ_TIMEOUT_SECONDS",
    )

    max_pdf_size_mb: int = Field(default=20, validation_alias="MAX_PDF_SIZE_MB")
    max_context_chars: int = Field(default=50000, validation_alias="MAX_CONTEXT_CHARS")
    cors_origins: list[str] = Field(default=["*"], validation_alias="CORS_ORIGINS")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    """Return cached settings to avoid reparsing environment on every request."""
    return Settings()
