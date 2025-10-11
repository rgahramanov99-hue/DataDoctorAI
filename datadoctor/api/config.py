"""API configuration and settings."""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """API configuration settings."""

    # API Settings
    api_title: str = "DataDoctor.AI API"
    api_version: str = "1.0.0"
    api_description: str = "AI-powered CRM data cleaning and deduplication API"

    # Server Settings
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = False

    # Authentication
    api_key_header: str = "X-API-Key"
    require_api_key: bool = True
    master_api_key: Optional[str] = None  # Set in environment

    # Rate Limiting
    rate_limit_enabled: bool = True
    rate_limit_per_minute: int = 60
    rate_limit_per_hour: int = 1000

    # File Upload
    max_upload_size_mb: int = 50
    allowed_extensions: list = [".csv"]
    upload_dir: str = "uploads"

    # OpenAI
    openai_api_key: Optional[str] = None

    # CORS
    cors_enabled: bool = True
    cors_origins: list = ["*"]

    # Webhook
    webhook_enabled: bool = False
    webhook_secret: Optional[str] = None

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


settings = Settings()
