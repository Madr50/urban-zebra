from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    bot_token: str = Field(default="123456:placeholder-token", validation_alias="BOT_TOKEN")
    database_url: str = Field(default="postgresql+asyncpg://postgres:postgres@localhost:5432/postgres", validation_alias="DATABASE_URL")
    admin_ids: str = Field(default="", validation_alias="ADMIN_IDS")
    admin_usernames: str = Field(default="", validation_alias="ADMIN_USERNAMES")
    message_encryption_key: str | None = Field(default=None, validation_alias="MESSAGE_ENCRYPTION_KEY")
    web_app_url: str = Field(default="http://localhost:3000", validation_alias="WEB_APP_URL")
    promo_channel_id: str | None = Field(default=None, validation_alias="PROMO_CHANNEL_ID")
    default_locale: str = Field(default="en", validation_alias="DEFAULT_LOCALE")
    auto_create_schema: bool = Field(default=False, validation_alias="AUTO_CREATE_SCHEMA")

    @property
    def admin_id_set(self) -> set[int]:
        if not self.admin_ids.strip():
            return set()
        return {int(value) for value in self.admin_ids.split(",") if value.strip()}

    @property
    def admin_username_set(self) -> set[str]:
        if not self.admin_usernames.strip():
            return set()
        return {value.strip().lstrip("@").lower() for value in self.admin_usernames.split(",") if value.strip()}


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
