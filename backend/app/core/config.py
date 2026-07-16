"""Application configuration loaded from environment variables.

What: Central, typed settings object built from env vars / .env.
Why: Keeps secrets out of source and gives every module one validated source of truth.
"""

from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed application settings; values come from the environment or a .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # --- App ---
    app_name: str = "Meeting Intelligence System"
    environment: Literal["development", "production", "test"] = "development"
    log_level: str = "INFO"
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:5173"])

    # --- LLM (Anthropic) ---
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-sonnet-4-6"

    # --- Embeddings ---
    # Provider is swappable per the spec; voyage is the default.
    embedding_provider: Literal["voyage", "openai"] = "voyage"
    voyage_api_key: str = ""
    voyage_model: str = "voyage-3-lite"
    openai_api_key: str = ""
    openai_embedding_model: str = "text-embedding-3-small"

    # --- Storage ---
    # Source of truth for meeting metadata + chunks (JSON files live here).
    data_dir: str = "./data"

    # --- Vector store ---
    chroma_persist_dir: str = "./data/chroma"

    # --- Guardrails ---
    max_upload_bytes: int = 5 * 1024 * 1024  # 5 MB
    max_question_chars: int = 2000
    retrieval_top_k: int = 8
    # Tuned against voyage-3-lite cosine scores: relevant matches observed ~0.26-0.48,
    # off-topic ~0.18. 0.20 accepts relevant hits while rejecting unrelated questions.
    retrieval_score_threshold: float = 0.20


@lru_cache
def get_settings() -> Settings:
    """Return a process-wide cached Settings instance."""
    return Settings()
