from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", extra="ignore", hide_input_in_errors=True
    )

    database_url: SecretStr = Field(alias="DATABASE_URL", min_length=1)
    app_env: Literal["dev", "prod"] = Field("dev", alias="APP_ENV")
    db_connect_timeout: int = Field(3, alias="DB_CONNECT_TIMEOUT", ge=1)


@lru_cache
def get_settings() -> Settings:
    return Settings()
