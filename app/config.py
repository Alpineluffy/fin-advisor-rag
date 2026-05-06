# app/config.py
# =============
# This file loads settings from your .env file into Python objects.
# Using pydantic-settings means we get automatic validation —
# if you forget to set ANTHROPIC_API_KEY, you'll get a clear error on startup.

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """
    All configuration for the app lives here.
    Values come from environment variables or the .env file.
    """

    # --- API Keys ---
    gemini_api_key: str  # Required — for Google Gemini LLM

    # --- Deployment ---
    frontend_url: str = ""  # Set to your Render/Vercel frontend URL in production

    # --- Database ---
    database_url: str = "postgresql://advisor_user:advisor_pass@localhost:5432/fin_advisor"

    # --- Embedding Model ---
    # This model runs locally on your machine (no API call needed).
    # "all-MiniLM-L6-v2" is small (80MB), fast, and produces 384-dimensional vectors.
    embedding_model: str = "all-MiniLM-L6-v2"

    # --- Document Processing ---
    chunk_size: int = 500       # Max characters per text chunk
    chunk_overlap: int = 50     # Characters of overlap between chunks (prevents cutting mid-sentence)

    # --- File Upload ---
    upload_dir: str = "uploads"  # Where uploaded files are temporarily stored
    max_file_size_mb: int = 20   # Maximum upload file size

    class Config:
        env_file = ".env"  # Tells pydantic to read from .env file


@lru_cache()  # Cache so we only load settings once
def get_settings() -> Settings:
    """Get the app settings (cached singleton)."""
    return Settings()
