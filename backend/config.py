"""Backend configuration using Pydantic Settings."""
from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Database
    database_url: str = Field(
        default="postgresql://postgres:postgres@localhost:5432/instagram_ai",
        description="PostgreSQL connection URL"
    )

    # Redis
    redis_url: str = Field(
        default="redis://localhost:6379/0",
        description="Redis connection URL"
    )

    # OpenCode Zen AI
    opencode_zen_api_key: str = Field(
        default="",
        alias="OPENCODE_ZEN_API_KEY",
        description="OpenCode Zen API key"
    )
    opencode_zen_base_url: str = Field(
        default="https://api.opencode.zen/v1",
        alias="OPENCODE_ZEN_BASE_URL",
        description="OpenCode Zen API base URL"
    )

    # Instagram Meta API
    instagram_app_id: str = Field(
        default="",
        alias="INSTAGRAM_APP_ID",
        description="Instagram App ID"
    )
    instagram_app_secret: str = Field(
        default="",
        alias="INSTAGRAM_APP_SECRET",
        description="Instagram App Secret"
    )
    instagram_access_token: str = Field(
        default="",
        alias="INSTAGRAM_ACCESS_TOKEN",
        description="Instagram Access Token"
    )
    instagram_page_id: str = Field(
        default="",
        alias="INSTAGRAM_PAGE_ID",
        description="Facebook Page ID"
    )

    # Webhook
    webhook_verify_token: str = Field(
        default="verify_token_123",
        alias="WEBHOOK_VERIFY_TOKEN",
        description="Webhook verification token"
    )
    webhook_secret: str = Field(
        default="webhook_secret_456",
        alias="WEBHOOK_SECRET",
        description="Webhook secret for signature verification"
    )

    # Server
    host: str = Field(default="0.0.0.0", alias="HOST")
    port: int = Field(default=8000, alias="PORT")
    debug: bool = Field(default=True, alias="DEBUG")

    # AI Configuration
    ai_model: str = Field(default="gpt-3.5-turbo", alias="AI_MODEL")
    ai_temperature: float = Field(default=0.7, alias="AI_TEMPERATURE")
    ai_max_tokens: int = Field(default=500, alias="AI_MAX_TOKENS")

    # Logging
    log_level: str = Field(default="DEBUG", alias="LOG_LEVEL")
    log_file: Optional[str] = Field(default=None, alias="LOG_FILE")

    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()