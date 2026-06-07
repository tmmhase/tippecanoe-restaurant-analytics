"""Application configuration using pydantic-settings."""

from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict

# Resolve .env from project root (works when running from backend/ or repo root)
_PROJECT_ROOT = Path(__file__).resolve().parents[2]
_ENV_FILE = _PROJECT_ROOT / ".env"


class Settings(BaseSettings):
    """Centralized application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=str(_ENV_FILE) if _ENV_FILE.exists() else ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Database (5433 avoids conflict with a local PostgreSQL install on 5432)
    database_url: str = (
        "postgresql://tippecanoe:tippecanoe_secret@localhost:5433/tippecanoe_analytics"
    )

    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_reload: bool = True
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"

    # ETL
    scraper_base_url: str = "https://www3.tippecanoe.in.gov/HealthFood"
    scraper_request_timeout: int = 30
    scraper_max_retries: int = 3
    scraper_delay_seconds: float = 1.0

    # ML
    ml_models_dir: str = "ml/models"
    ml_default_model: str = "xgboost"

    @property
    def cors_origins_list(self) -> List[str]:
        """Parse comma-separated CORS origins into a list."""
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    """Return cached settings singleton."""
    return Settings()
