from __future__ import annotations

from pydantic_settings import BaseSettings
from functools import lru_cache
from pathlib import Path

# Resolve .env relative to the project root (one level above app/)
ENV_FILE = Path(__file__).parent.parent / ".env"


class Settings(BaseSettings):
    # Auth0
    auth0_domain: str
    auth0_api_audience: str
    auth0_algorithms: str = "RS256"

    # SPA Client
    auth0_client_id: str = ""
    auth0_client_secret: str = ""

    # M2M Client
    auth0_m2m_client_id: str = ""
    auth0_m2m_client_secret: str = ""

    # MongoDB
    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_db_name: str = "auth0_poc"

    # App
    app_env: str = "development"
    app_host: str = "0.0.0.0"
    app_port: int = 8000

    @property
    def jwks_uri(self) -> str:
        return f"https://{self.auth0_domain}/.well-known/jwks.json"

    @property
    def issuer(self) -> str:
        return f"https://{self.auth0_domain}/"

    @property
    def token_url(self) -> str:
        return f"https://{self.auth0_domain}/oauth/token"

    @property
    def algorithms(self) -> list[str]:
        return [a.strip() for a in self.auth0_algorithms.split(",")]

    class Config:
        env_file = str(ENV_FILE)
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
