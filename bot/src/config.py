from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class BotSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    TELEGRAM_BOT_TOKEN: str = "123456:test-bot-token"
    TELEGRAM_WEBAPP_URL: str = "https://your-domain.uz"
    BACKEND_API_URL: str = "http://backend:8000/api/v1"


@lru_cache
def get_bot_settings() -> BotSettings:
    return BotSettings()
