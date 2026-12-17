"""
Application settings.

All configuration (API keys, model names, database location) is read from
environment variables or from the backend/.env file. Nothing secret is ever
written in the code itself.

Usage anywhere in the app:
    from app.config import settings
    settings.gemini_model
"""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# backend/ folder. Using an absolute path means .env is found no matter
# which folder you start the server or tests from.
BACKEND_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",  # ignore unrelated variables in .env
    )

    app_name: str = "InvestMind AI"

    # Optional: without it the app works, but AI analysis returns 503.
    gemini_api_key: str | None = None
    gemini_model: str | None = None
    # Tried automatically when the main model is overloaded or unavailable.
    gemini_fallback_model: str | None = None

    database_url: str = f"sqlite:///{BACKEND_DIR / 'investmind.db'}"

    # Folder holding one JSON file per company (DIAL.json, COMB.json, ...).
    companies_dir: Path = BACKEND_DIR / "datasets" / "companies"

    # The React dev server address, allowed through CORS.
    frontend_origin: str = "http://localhost:5173"


# One shared settings object for the whole app.
settings = Settings()
