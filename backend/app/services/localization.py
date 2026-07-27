from __future__ import annotations

from app.core.config import get_settings
from app.i18n.catalog import SUPPORTED_LOCALES, resolve_locale, t


class LocalizationService:
    def __init__(self) -> None:
        self.settings = get_settings()

    def get_locale(self, user_language_code: str | None = None, override: str | None = None) -> str:
        if override:
            return resolve_locale(override, self.settings.default_locale)
        return resolve_locale(user_language_code, self.settings.default_locale)

    def text(self, user_language_code: str | None, key: str, override: str | None = None) -> str:
        locale = self.get_locale(user_language_code, override)
        return t(locale, key, self.settings.default_locale)


def supported_locales() -> tuple[str, ...]:
    return SUPPORTED_LOCALES
