import hashlib
import hmac
import json
import time
from urllib.parse import parse_qsl

from fastapi import HTTPException


def validate_init_data(init_data: str, bot_token: str, max_age_seconds: int = 3600) -> dict:
    """Validate Telegram Mini App initData and return the verified user payload."""
    try:
        parsed_pairs = parse_qsl(init_data, keep_blank_values=True, strict_parsing=True)
        if len({key for key, _ in parsed_pairs}) != len(parsed_pairs):
            raise ValueError("Duplicate initData keys")
        pairs = dict(parsed_pairs)
        received_hash = pairs.pop("hash")
        auth_date = int(pairs["auth_date"])
    except (ValueError, KeyError, TypeError) as exc:
        raise HTTPException(status_code=401, detail="Invalid Telegram initData") from exc

    if abs(int(time.time()) - auth_date) > max_age_seconds:
        raise HTTPException(status_code=401, detail="Telegram initData expired")

    data_check_string = "\n".join(f"{key}={value}" for key, value in sorted(pairs.items()))
    secret_key = hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()
    calculated_hash = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(calculated_hash, received_hash):
        raise HTTPException(status_code=401, detail="Invalid Telegram signature")

    user_raw = pairs.get("user")
    if not user_raw:
        raise HTTPException(status_code=401, detail="Telegram user missing")
    try:
        user = json.loads(user_raw)
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=401, detail="Invalid Telegram user payload") from exc
    if not isinstance(user, dict) or type(user.get("id")) is not int:
        raise HTTPException(status_code=401, detail="Invalid Telegram user payload")
    return user
