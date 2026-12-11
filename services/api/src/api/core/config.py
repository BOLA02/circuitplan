"""CircuitPlan API configuration using Pydantic Settings."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    APP_NAME: str = "circuitplan-api"
    APP_VERSION: str = "0.1.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = False

    # Database
    DATABASE_URL: str = "postgresql+psycopg://circuitplan:circuitplan@localhost:5432/circuitplan"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()