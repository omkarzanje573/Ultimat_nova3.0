from pathlib import Path
import secrets
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "NOVA AI OS"
    host: str = "127.0.0.1"
    port: int = 8765
    ollama_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "qwen2.5:1.5b"
    database_path: str = "data/nova.db"
    approved_directory: str = str(Path.home() / "Desktop")
    auth_token: str = Field(default_factory=lambda: secrets.token_urlsafe(32))
    require_destructive_confirmation: bool = True
    max_file_size_mb: int = 50
    gmail_credentials_path: str = ""
    calendar_credentials_path: str = ""
    home_assistant_url: str = ""
    home_assistant_token: str = ""
    gmail_access_token: str = ""
    microsoft_access_token: str = ""
    mobile_remote_enabled: bool = False


settings = Settings()
