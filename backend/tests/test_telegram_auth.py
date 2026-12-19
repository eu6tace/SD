import hashlib
import hmac
import json
import time
from urllib.parse import urlencode

import pytest
from fastapi import HTTPException

from app.core.telegram_auth import validate_init_data

TOKEN = "123:ABC"


def make_init_data(*, user: dict | None = None, auth_date: int | None = None) -> str:
    values = {
        "auth_date": str(auth_date if auth_date is not None else int(time.time())),
        "user": json.dumps(user if user is not None else {"id": 42, "first_name": "Test"}),
    }
    check = "\n".join(f"{key}={value}" for key, value in sorted(values.items()))
    secret = hmac.new(b"WebAppData", TOKEN.encode(), hashlib.sha256).digest()
    values["hash"] = hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()
    return urlencode(values)


def test_valid_init_data_returns_verified_user():
    assert validate_init_data(make_init_data(), TOKEN)["id"] == 42


def test_tampered_init_data_is_rejected():
    data = make_init_data().replace("Test", "Evil")
    with pytest.raises(HTTPException) as exc:
        validate_init_data(data, TOKEN)
    assert exc.value.status_code == 401


@pytest.mark.parametrize("auth_date", [int(time.time()) - 3601, int(time.time()) + 3601])
def test_expired_or_future_init_data_is_rejected(auth_date: int):
    with pytest.raises(HTTPException) as exc:
        validate_init_data(make_init_data(auth_date=auth_date), TOKEN)
    assert exc.value.status_code == 401


def test_missing_hash_is_rejected():
    with pytest.raises(HTTPException) as exc:
        validate_init_data("auth_date=123&user=%7B%7D", TOKEN)
    assert exc.value.status_code == 401


def test_missing_user_is_rejected():
    values = {"auth_date": str(int(time.time()))}
    check = "\n".join(f"{key}={value}" for key, value in sorted(values.items()))
    secret = hmac.new(b"WebAppData", TOKEN.encode(), hashlib.sha256).digest()
    values["hash"] = hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()
    with pytest.raises(HTTPException) as exc:
        validate_init_data(urlencode(values), TOKEN)
    assert exc.value.status_code == 401


def test_duplicate_init_data_keys_are_rejected():
    with pytest.raises(HTTPException) as exc:
        validate_init_data("auth_date=1&auth_date=2&hash=invalid", TOKEN)
    assert exc.value.status_code == 401


def test_non_integer_user_id_is_rejected():
    with pytest.raises(HTTPException) as exc:
        validate_init_data(make_init_data(user={"id": True}), TOKEN)
    assert exc.value.status_code == 401
