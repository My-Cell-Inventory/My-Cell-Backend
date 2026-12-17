from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: Literal["development", "test", "production"] = Field(
        default="development",
        validation_alias="MYCELL_ENV",
    )
    database_url: str = "postgresql+asyncpg://mycell_admin:mycell_123@localhost:5439/mycell"
    jwt_secret: SecretStr
    jwt_expiration: int = Field(default=30, gt=0)
    allowed_origins: list[str] = Field(
        default_factory=list,
        validation_alias="MYCELL_ALLOWED_ORIGINS",
    )
    show_sql: bool = Field(default=False, validation_alias="MYCELL_SHOW_SQL")
    timezone: str = Field(default="America/Bogota", validation_alias="MYCELL_TZ")

    @model_validator(mode="after")
    def validate_production_secrets(self) -> "Settings":
        if self.app_env == "production" and len(self.jwt_secret.get_secret_value()) < 32:
            raise ValueError("JWT_SECRET debe tener al menos 32 caracteres en producción")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
