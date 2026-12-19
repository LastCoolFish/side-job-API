from functools import lru_cache
from pathlib import Path
from typing import Annotated, Literal

from pydantic import Field, PositiveInt, SecretStr, StringConstraints, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Host = Annotated[str, StringConstraints(pattern=r"^[a-zA-Z0-9._:-]+$")]
Port = Annotated[int, Field(ge=1, le=65535)]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        hide_input_in_errors=True,
    )
    app_name: Name = "SideJob API"
    app_env: Name = "development"
    app_debug: bool = False
    app_host: Host = "0.0.0.0"
    app_port: Port = 8000
    api_prefix: str = Field("/api/v1", pattern=r"^(/[A-Za-z0-9_-]+)+$")
    postgres_host: Host = "postgres"
    postgres_port: Port = 5432
    postgres_db: Name = "SideJob"
    postgres_user: Name = "sidejob"
    postgres_password: SecretStr = Field(min_length=1)
    db_pool_size: PositiveInt = 10
    db_max_overflow: int = Field(10, ge=0)
    db_pool_timeout: PositiveInt = 30
    db_echo: bool = False
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    log_dir: Path = Path("logs")

    @field_validator("log_dir", mode="before")
    @classmethod
    def validate_directory(cls, value):
        if not str(value).strip() or Path(value).is_file():
            raise ValueError("LOG_DIR must be a directory")
        return value

    @property
    def database_url(self) -> URL:
        return URL.create(
            "postgresql+asyncpg",
            username=self.postgres_user,
            password=self.postgres_password.get_secret_value(),
            host=self.postgres_host,
            port=self.postgres_port,
            database=self.postgres_db,
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()
