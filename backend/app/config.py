"""Application configuration loaded from environment variables.

No secrets are hardcoded. Copy .env.example -> .env and fill it in.
"""
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent  # backend/
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # --- App ---
    app_name: str = "G-FILID Pro"
    environment: str = "dev"

    # --- Database ---
    # SQLite by default. Use postgresql://... to switch without code changes.
    database_url: str = f"sqlite:///{(DATA_DIR / 'gfilid.db').as_posix()}"

    # --- Blockchain keys (read from env, never hardcoded) ---
    alchemy_key: str = ""

    # --- HTTP ---
    http_timeout: int = 15          # seconds per request
    http_retries: int = 3
    rpc_cache_ttl: int = 120        # seconds to cache RPC responses

    # --- OFAC sanctions feed ---
    ofac_sdn_url: str = "https://sanctionslist.ofac.treas.gov/Content/Downloads/sdn.csv"
    ofac_refresh_hours: int = 24
    ofac_cache_path: str = str(DATA_DIR / "sdn.csv")


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
