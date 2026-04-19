"""Application configuration using Pydantic Settings."""

import os
from functools import lru_cache
from typing import Literal

from pydantic import Field, PostgresDsn, RedisDsn, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class DatabaseSettings(BaseSettings):
    """Database connection settings."""

    model_config = SettingsConfigDict(env_prefix="DB_")

    url: PostgresDsn = Field(
        default="postgresql+asyncpg://postgres:postgres@localhost:5432/solaris",
        description="PostgreSQL connection URL",
    )
    pool_size: int = Field(default=10, ge=1, le=100)
    max_overflow: int = Field(default=20, ge=0, le=100)
    pool_timeout: int = Field(default=30, ge=1)
    echo: bool = Field(default=False)


class RedisSettings(BaseSettings):
    """Redis connection settings."""

    model_config = SettingsConfigDict(env_prefix="REDIS_")

    url: RedisDsn = Field(
        default="redis://localhost:6379/0",
        description="Redis connection URL",
    )
    password: SecretStr | None = Field(default=None)
    ssl: bool = Field(default=False)
    socket_timeout: int = Field(default=5)
    socket_connect_timeout: int = Field(default=5)
    retry_on_timeout: bool = Field(default=True)


class BigQuerySettings(BaseSettings):
    """Google BigQuery settings for GDELT data."""

    model_config = SettingsConfigDict(env_prefix="BQ_")

    project_id: str = Field(
        default="gdelt-bq",
        description="BigQuery project ID",
    )
    dataset: str = Field(
        default="gdeltv2",
        description="GDELT dataset name",
    )
    credentials_path: str | None = Field(
        default=None,
        description="Path to service account JSON file",
    )
    max_results: int = Field(default=10000, ge=100, le=100000)
    timeout_seconds: int = Field(default=60, ge=10)


class FinnhubSettings(BaseSettings):
    """Finnhub API settings."""

    model_config = SettingsConfigDict(env_prefix="FINNHUB_")

    api_key: SecretStr | None = Field(default=None)
    base_url: str = Field(default="https://finnhub.io/api/v1")
    rate_limit_per_minute: int = Field(default=60, ge=1)
    timeout_seconds: int = Field(default=10)
    retry_attempts: int = Field(default=3)


class AlphaVantageSettings(BaseSettings):
    """Alpha Vantage API settings."""

    model_config = SettingsConfigDict(env_prefix="ALPHA_VANTAGE_")

    api_key: SecretStr | None = Field(default=None)
    base_url: str = Field(default="https://www.alphavantage.co/query")
    rate_limit_per_minute: int = Field(default=5, ge=1)
    timeout_seconds: int = Field(default=15)
    retry_attempts: int = Field(default=3)


class FREDSettings(BaseSettings):
    """FRED API settings for macroeconomic data."""

    model_config = SettingsConfigDict(env_prefix="FRED_")

    api_key: SecretStr | None = Field(default=None)
    base_url: str = Field(default="https://api.stlouisfed.org/fred")
    rate_limit_per_day: int = Field(default=120, ge=1)
    timeout_seconds: int = Field(default=10)
    retry_attempts: int = Field(default=3)


class CacheSettings(BaseSettings):
    """Caching configuration."""

    model_config = SettingsConfigDict(env_prefix="CACHE_")

    default_ttl_seconds: int = Field(default=300, ge=60)  # 5 minutes
    event_ttl_seconds: int = Field(default=900, ge=60)  # 15 minutes
    quote_ttl_seconds: int = Field(default=60, ge=10)  # 1 minute
    historical_ttl_seconds: int = Field(default=86400, ge=3600)  # 24 hours
    technical_ttl_seconds: int = Field(default=3600, ge=300)  # 1 hour
    fundamental_ttl_seconds: int = Field(default=86400, ge=3600)  # 24 hours
    price_history_ttl_seconds: int = Field(default=86400, ge=3600)  # 24 hours
    macro_ttl_seconds: int = Field(default=86400, ge=3600)  # 24 hours
    max_key_length: int = Field(default=250, ge=100)
    key_prefix: str = Field(default="solaris:")


class CircuitBreakerSettings(BaseSettings):
    """Circuit breaker configuration."""

    model_config = SettingsConfigDict(env_prefix="CIRCUIT_BREAKER_")

    failure_threshold: int = Field(
        default=5,
        ge=1,
        le=20,
        description="Number of failures before opening circuit",
    )
    recovery_timeout: int = Field(
        default=60,
        ge=10,
        le=300,
        description="Seconds to wait before trying half-open",
    )
    half_open_max_calls: int = Field(
        default=3,
        ge=1,
        le=10,
        description="Max calls allowed in half-open state",
    )


class RateLimiterSettings(BaseSettings):
    """Rate limiter configuration."""

    model_config = SettingsConfigDict(env_prefix="RATE_LIMITER_")

    default_calls: int = Field(
        default=60,
        ge=1,
        description="Default number of calls allowed",
    )
    default_period: int = Field(
        default=60,
        ge=1,
        description="Default time period in seconds",
    )


class SecuritySettings(BaseSettings):
    """Security and authentication settings."""

    model_config = SettingsConfigDict(env_prefix="SECURITY_")

    secret_key: SecretStr = Field(
        default_factory=lambda: SecretStr(os.urandom(32).hex()),
        description="Secret key for JWT signing (auto-generated if not set)",
    )
    algorithm: str = Field(default="HS256")
    access_token_expire_minutes: int = Field(default=30, ge=5)
    refresh_token_expire_days: int = Field(default=7, ge=1)
    # Use str type to avoid pydantic-settings auto JSON parsing, then convert to list
    cors_origins_str: str = Field(default="http://localhost:3000,http://localhost:5173,http://localhost:8080")
    allowed_hosts_str: str = Field(default="*")

    @property
    def cors_origins(self) -> list[str]:
        """Get CORS origins as list."""
        value = self.cors_origins_str
        if not value or not value.strip():
            return ["http://localhost:3000", "http://localhost:5173", "http://localhost:8080"]
        # If it looks like JSON, parse it
        if value.startswith("[") and value.endswith("]"):
            import json
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                pass
        # Otherwise split by comma
        return [origin.strip() for origin in value.split(",") if origin.strip()]

    @property
    def allowed_hosts(self) -> list[str]:
        """Get allowed hosts as list."""
        value = self.allowed_hosts_str
        if not value or not value.strip():
            return ["*"]
        # If it looks like JSON, parse it
        if value.startswith("[") and value.endswith("]"):
            import json
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                pass
        # Otherwise split by comma
        return [host.strip() for host in value.split(",") if host.strip()]


class LoggingSettings(BaseSettings):
    """Logging configuration."""

    model_config = SettingsConfigDict(env_prefix="LOG_")

    level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = Field(
        default="INFO"
    )
    format: str = Field(
        default="json",
        description="Log format: json or console",
    )
    include_traceback: bool = Field(default=True)


class Settings(BaseSettings):
    """Application settings container."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Environment
    environment: Literal["development", "staging", "production", "test"] = Field(
        default="development",
        description="Application environment",
    )
    debug: bool = Field(default=False)
    version: str = Field(default="0.1.0")

    # Server
    host: str = Field(default="0.0.0.0")
    port: int = Field(default=8000, ge=1, le=65535)
    workers: int = Field(default=1, ge=1)

    # Sub-settings
    db: DatabaseSettings = Field(default_factory=DatabaseSettings)
    redis: RedisSettings = Field(default_factory=RedisSettings)
    bigquery: BigQuerySettings = Field(default_factory=BigQuerySettings)
    finnhub: FinnhubSettings = Field(default_factory=FinnhubSettings)
    alpha_vantage: AlphaVantageSettings = Field(
        default_factory=AlphaVantageSettings
    )
    fred: FREDSettings = Field(default_factory=FREDSettings)
    cache: CacheSettings = Field(default_factory=CacheSettings)
    circuit_breaker: CircuitBreakerSettings = Field(
        default_factory=CircuitBreakerSettings
    )
    rate_limiter: RateLimiterSettings = Field(
        default_factory=RateLimiterSettings
    )
    security: SecuritySettings = Field(default_factory=SecuritySettings)
    logging: LoggingSettings = Field(default_factory=LoggingSettings)

    @property
    def is_development(self) -> bool:
        """Check if running in development mode."""
        return self.environment == "development"

    @property
    def is_production(self) -> bool:
        """Check if running in production mode."""
        return self.environment == "production"


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance.
    
    Returns:
        Settings: Application settings singleton.
    """
    return Settings()


# Global settings instance for convenience
settings = get_settings()
