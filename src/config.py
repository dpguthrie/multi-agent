"""Application configuration using pydantic-settings."""

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", case_sensitive=False, extra="ignore"
    )

    # Required API keys
    openai_api_key: str = Field(..., description="OpenAI API key for LLM calls")
    braintrust_api_key: str = Field(
        ..., description="Braintrust API key for evaluation and tracing"
    )
    anthropic_api_key: str = Field(..., description="Anthropic API key for LLM calls")
    tavily_api_key: str = Field(..., description="Tavily API key for web search")
    firecrawl_api_key: str = Field(..., description="Firecrawl API key for web scraping")

    # Application settings
    project_name: str = Field(
        "doordash-multi-agent-demo", description="Project name for Braintrust"
    )

    # Database settings
    database_path: Path = Field(
        default_factory=lambda: Path(__file__).parent.parent.parent
        / "data"
        / "restaurant_sales.db",
        description="Path to SQLite database",
    )

    # LLM settings
    openai_model: str = Field("gpt-4o", description="Default OpenAI model for agents")

    openai_mini_model: str = Field(
        "gpt-4o-mini", description="OpenAI model for support agent and scorers"
    )

    # Server settings
    api_host: str = Field("0.0.0.0", description="API server host")

    api_port: int = Field(8000, description="API server port")


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()  # type: ignore
