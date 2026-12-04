"""Typed application environment settings."""

from pydantic import AliasChoices, Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Load and validate startup configuration."""

    LOG_LEVEL: str = "INFO"
    DB_RETRY_ATTEMPTS: int = Field(default=3, ge=1)
    DB_RETRY_MIN_SECONDS: int = Field(default=1, ge=0, validation_alias=AliasChoices("DB_RETRY_MIN_SECONDS", "DB_RETRY_MIN_WAIT"))
    DB_RETRY_MAX_SECONDS: int = Field(default=4, ge=1, validation_alias=AliasChoices("DB_RETRY_MAX_SECONDS", "DB_RETRY_MAX_WAIT"))
    DB_RETRY_MULTIPLIER: int = Field(default=1, ge=1)
    ALLERGEN_CACHE_TTL_MINUTES: int = Field(default=5, gt=0)

    @field_validator("ALLERGEN_CACHE_TTL_MINUTES")
    @classmethod
    def validate_positive_ttl(cls, value: int) -> int:
        """Reject cache TTL values that are zero or negative."""
        if value <= 0:
            raise ValueError("ALLERGEN_CACHE_TTL_MINUTES must be a positive integer")
        return value



    @model_validator(mode="after")
    def validate_retry_bounds(self) -> "Settings":
        """Ensure the configured retry maximum is not below its minimum."""
        if self.DB_RETRY_MAX_SECONDS < self.DB_RETRY_MIN_SECONDS:
            raise ValueError("DB_RETRY_MAX_SECONDS must be greater than or equal to DB_RETRY_MIN_SECONDS")
        return self

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()

