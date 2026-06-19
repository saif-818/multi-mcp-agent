from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Global application settings.

    Values are loaded from:
        1. Environment variables
        2. .env file
        3. Defaults
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    #
    # Gemini
    #
    gemini_api_key: str | None = Field(default=None)

    default_model: str = Field(default="gemini-2.5-flash", description="Default chat model")

    #
    # LangSmith
    #
    langsmith_api_key: str | None = Field(default=None)

    langsmith_tracing: bool = Field(default=False)

    #
    # MCP
    #
    mcp_config_path: str = Field(
        default="configs/mcp_servers.json",
        description="Path to MCP server configuration",
    )

    #
    # Runtime
    #
    log_level: str = Field(default="INFO")

    max_parallel_mcp_calls: int = Field(default=10)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """
    Singleton settings instance.

    Loaded once per process.
    """
    return Settings()
