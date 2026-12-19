from fastapi import Header, HTTPException
from app.core.config import settings
from app.core.telegram_auth import validate_init_data


def require_owner(x_telegram_init_data: str = Header(default="")) -> dict:
    if not x_telegram_init_data:
        raise HTTPException(status_code=401, detail="Missing Telegram initData")
    user = validate_init_data(x_telegram_init_data, settings.bot_token, settings.init_data_max_age_seconds)
    if int(user.get("id", 0)) != settings.owner_telegram_id:
        raise HTTPException(status_code=403, detail="Owner access only")
    return user
