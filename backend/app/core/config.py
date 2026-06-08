# app/core/config.py

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Central configuration for DevMind.

    Pydantic-settings reads values from the .env file automatically.
    If a required variable is missing, the app will raise a validation
    error at startup — failing fast before any damage is done.
    """

    # ── Application ──────────────────────────────────────────────
    APP_ENV: str = "development"
    APP_PORT: int = 8000

    # ── MongoDB ───────────────────────────────────────────────────
    MONGODB_URI: str
    MONGODB_DB_NAME: str = "devmind"

    # ── Qdrant ────────────────────────────────────────────────────
    QDRANT_URL: str
    QDRANT_API_KEY: str

    # ── Ollama (local development) ────────────────────────────────
    OLLAMA_BASE_URL: str = "http://localhost:11434"

    # ── Production AI APIs ────────────────────────────────────────
    GROQ_API_KEY: str = ""
    NVIDIA_API_KEY: str = ""
    HUGGINGFACE_API_KEY: str = ""

    # ── Pydantic-settings config ──────────────────────────────────
    model_config = SettingsConfigDict(
        env_file=".env",           # Load from .env file
        env_file_encoding="utf-8",
        case_sensitive=True,       # Env var names are case-sensitive
        extra="ignore",            # Ignore unknown env vars silently
    )


# Module-level singleton.
# Import `settings` directly — never instantiate Settings() elsewhere.
settings = Settings()
