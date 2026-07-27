from __future__ import annotations

import hashlib
import hmac
from dataclasses import dataclass
from urllib.parse import parse_qsl


class WebAppAuthError(Exception):
    pass


@dataclass(frozen=True, slots=True)
class WebAppUserData:
    user_id: int
    username: str | None
    first_name: str | None
    last_name: str | None
    language_code: str | None


def validate_init_data(init_data: str, bot_token: str, *, max_age_seconds: int = 86400) -> dict[str, str]:
    if not init_data:
        raise WebAppAuthError("Missing initData")

    pairs = dict(parse_qsl(init_data, keep_blank_values=True))
    hash_value = pairs.pop("hash", None)
    auth_date = pairs.get("auth_date")
    if not hash_value or not auth_date:
        raise WebAppAuthError("Invalid initData")

    try:
        auth_timestamp = int(auth_date)
    except ValueError as exc:
        raise WebAppAuthError("Invalid auth_date") from exc

    import time

    if time.time() - auth_timestamp > max_age_seconds:
        raise WebAppAuthError("initData expired")

    data_check_string = "\n".join(f"{key}={value}" for key, value in sorted(pairs.items()))
    secret_key = hmac.new(b"WebAppData", bot_token.encode("utf-8"), hashlib.sha256).digest()
    expected_hash = hmac.new(secret_key, data_check_string.encode("utf-8"), hashlib.sha256).hexdigest()

    if not hmac.compare_digest(expected_hash, hash_value):
        raise WebAppAuthError("initData signature mismatch")

    return pairs
