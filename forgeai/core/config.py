from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    # General
    APP_NAME: str = "ForgeAI"
    ENV: str = "development"
    LOG_LEVEL: str = "INFO"

    # LLM Settings
    LLM_API_KEY: str = Field(default="mock", description="API Key for LLM. If 'mock', MockLLMService is used.")
    LLM_API_BASE: str = Field(default="https://api.openai.com/v1", description="API Base URL for OpenAI-compatible LLM.")
    LLM_MODEL: str = Field(default="gpt-4o", description="LLM Model to use.")
    LLM_TEMPERATURE: float = 0.2
    
    # Retry & Approval Settings
    RETRY_LIMIT: int = 3
    RETRY_BACKOFF: float = 1.0
    REQUIRE_APPROVALS: bool = False
    AUTO_APPROVE: bool = True

    # Database Settings
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "postgres"
    POSTGRES_DB: str = "forgeai"
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432

    # Cache Settings
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379

    # Vector DB Settings
    QDRANT_HOST: str = "localhost"
    QDRANT_PORT: int = 6333
    QDRANT_API_KEY: Optional[str] = None

    @property
    def postgres_url(self) -> str:
        return f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

    @property
    def is_mock_llm(self) -> bool:
        return self.LLM_API_KEY.lower() in ("mock", "", "none")

# Global settings instance
settings = Settings()
