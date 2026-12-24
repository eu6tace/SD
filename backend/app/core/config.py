from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    bot_token: str
    owner_telegram_id: int
    webapp_url: str
    database_url: str = "postgresql+asyncpg://tg_analytics:tg_analytics@localhost:5432/tg_analytics"
    init_data_max_age_seconds: int = 3600
    polling_enabled: bool = True
    subscriber_snapshot_interval_seconds: int = 21600

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
