from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    ENVIRONMENT: str = "local"
    PROJECT_NAME: str = "MergeSafe"
    LOG_LEVEL: str = "INFO"
    OPENAI_API_KEY: str | None = None
    GITHUB_TOKEN: str | None = None
    WEBHOOK_SECRET: str | None = None

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )

config = Settings()
