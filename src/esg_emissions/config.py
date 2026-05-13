"""Configurazione applicazione via pydantic-settings.

Tutte le variabili sono caricate da `.env` (dev) o da env vars (prod).
"""
from __future__ import annotations

from typing import Literal

from pydantic import Field, PostgresDsn, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Settings applicazione."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Database
    database_url: PostgresDsn
    database_pool_size: int = 10
    database_max_overflow: int = 20

    # JWT
    jwt_secret_key: SecretStr = Field(min_length=32)
    jwt_algorithm: Literal["HS256", "RS256"] = "HS256"
    jwt_access_token_expire_minutes: int = 60

    # CORS
    cors_origins: str = "http://localhost:8501"

    # API
    api_host: str = "0.0.0.0"  # noqa: S104  bind to all on container
    api_port: int = 8000
    api_prefix: str = "/api/v1"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"

    # GHG methodology
    default_gwp_set: Literal["AR4", "AR5", "AR6"] = "AR6"
    default_reporting_year: int = 2024
    default_boundary: Literal["operational_control", "financial_control", "equity_share"] = (
        "operational_control"
    )

    # Emission factor catalog
    factor_catalog_path: str = "src/esg_emissions/factors/catalog_v2024.json"

    # Feature flags
    feature_scope3_bootstrap_ci: bool = True
    feature_pdf_export: bool = True

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


settings = Settings()  # type: ignore[call-arg]  # caricate da env
