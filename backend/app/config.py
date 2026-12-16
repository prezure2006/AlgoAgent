
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    geniffy_api_key: str = ""
    llm_api_key: str = ""
    database_url: str = "sqlite:///./adaptive_tutor.db"
    frontend_origin: str = "http://localhost:5173"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )


settings = Settings()
