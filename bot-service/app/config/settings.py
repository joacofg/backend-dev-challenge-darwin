from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    port: int = Field(default=8000, alias="PORT")
    env: str = Field(default="development", alias="ENV")
    database_url: str = Field(
        default="postgresql+asyncpg://postgres:postgres@postgres:5432/darwin_expenses",
        alias="DATABASE_URL",
    )
    bot_service_shared_secret: str = Field(default="replace-me", alias="BOT_SERVICE_SHARED_SECRET")
    llm_provider: str = Field(default="openai", alias="LLM_PROVIDER")
    llm_model: str = Field(default="gpt-4.1-mini", alias="LLM_MODEL")
    llm_temperature: float = Field(default=0.0, alias="LLM_TEMPERATURE")
    openai_api_key: str | None = Field(default=None, alias="OPENAI_API_KEY")
    log_level: str = Field(default="info", alias="LOG_LEVEL")

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False, extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
