from __future__ import annotations

from cryptography.fernet import Fernet, InvalidToken


class MessageVault:
    def __init__(self, encryption_key: str | None) -> None:
        self._fernet = Fernet(encryption_key.encode()) if encryption_key else None

    def encrypt_text(self, value: str) -> str:
        if self._fernet is None:
            return value
        return self._fernet.encrypt(value.encode("utf-8")).decode("utf-8")

    def decrypt_text(self, value: str) -> str:
        if self._fernet is None:
            return value
        try:
            return self._fernet.decrypt(value.encode("utf-8")).decode("utf-8")
        except InvalidToken:
            return ""
