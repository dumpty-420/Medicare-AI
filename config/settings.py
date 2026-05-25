"""Configuration settings for MediCare AI."""
import os
from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    gemini_api_key: str
    gemini_model: str = "gemini-2.0-flash"

    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_db: str = "medicare_db"
    postgres_user: str = "postgres"
    postgres_password: str = "admin"

    langchain_api_key: str = ""
    langchain_tracing_v2: str = "false"
    langchain_project: str = "MediCare-AI"

    log_level: str = "INFO"
    max_conversation_history: int = 10

    @property
    def postgres_url(self) -> str:
        return (
            f"postgresql+psycopg2://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    class Config:
        env_file = ".env"
        extra = "ignore"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
