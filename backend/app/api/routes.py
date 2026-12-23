from typing import Annotated

from aiogram import Bot
from aiogram.exceptions import TelegramAPIError
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_owner
from app.core.config import settings
from app.db.session import get_session
from app.models.entities import Channel

router = APIRouter(prefix="/api")
SessionDep = Annotated[AsyncSession, Depends(get_session)]
OwnerDep = Annotated[dict, Depends(require_owner)]


def parse_chat_reference(value: str) -> str | int:
    normalized = value.strip()
    if not normalized:
        raise ValueError("Channel identifier is required")
    return int(normalized) if normalized.lstrip("-").isdigit() else normalized


class ChannelCreate(BaseModel):
    # Accept a public @username or a numeric chat ID (including private channels).
    chat: str = Field(min_length=2, max_length=255)


@router.get("/me")
async def me(user: OwnerDep):
    return {"id": user["id"], "first_name": user.get("first_name", "")}


@router.get("/channels")
async def list_channels(_: OwnerDep, session: SessionDep):
    channels = (await session.scalars(select(Channel).order_by(Channel.created_at.desc()))).all()
    return {
        "items": [
            {
                "id": item.id,
                "telegram_id": item.telegram_id,
                "title": item.title,
                "username": item.username,
                "is_active": item.is_active,
                "status": "Official",
            }
            for item in channels
        ]
    }


@router.post("/channels", status_code=status.HTTP_201_CREATED)
async def add_channel(payload: ChannelCreate, _: OwnerDep, session: SessionDep):
    try:
        chat_ref = parse_chat_reference(payload.chat)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    bot = Bot(settings.bot_token)
    try:
        me = await bot.get_me()
        chat = await bot.get_chat(chat_ref)
        membership = await bot.get_chat_member(chat.id, me.id)
    except TelegramAPIError as exc:
        raise HTTPException(
            status_code=400,
            detail="Telegram could not resolve the channel or verify bot access. Add the bot as an administrator and try again.",
        ) from exc
    finally:
        await bot.session.close()

    if chat.type != "channel":
        raise HTTPException(status_code=422, detail="The supplied chat is not a Telegram channel")
    if membership.status not in {"administrator", "creator"}:
        raise HTTPException(status_code=403, detail="The bot must be an administrator of this channel")

    channel = await session.scalar(select(Channel).where(Channel.telegram_id == chat.id))
    if channel is None:
        channel = Channel(
            telegram_id=chat.id,
            title=chat.title or str(chat.id),
            username=chat.username,
            is_active=True,
        )
        session.add(channel)
    else:
        channel.title = chat.title or channel.title
        channel.username = chat.username
        channel.is_active = True

    await session.commit()
    await session.refresh(channel)
    return {
        "id": channel.id,
        "telegram_id": channel.telegram_id,
        "title": channel.title,
        "username": channel.username,
        "is_active": channel.is_active,
        "status": "Official",
    }


@router.delete("/channels/{channel_id}", status_code=status.HTTP_204_NO_CONTENT)
async def disable_channel(channel_id: int, _: OwnerDep, session: SessionDep):
    channel = await session.get(Channel, channel_id)
    if channel is None:
        raise HTTPException(status_code=404, detail="Channel not found")
    channel.is_active = False
    await session.commit()


@router.get("/dashboard")
async def dashboard(_: OwnerDep, session: SessionDep):
    channels = (await session.scalars(
        select(Channel).where(Channel.is_active.is_(True)).order_by(Channel.title)
    )).all()
    # Metrics are intentionally null until persisted observations exist.
    return {
        "channels": [
            {"id": item.id, "title": item.title, "username": item.username, "status": "Official"}
            for item in channels
        ],
        "summary": {"subscribers": None, "growth_7d": None, "posts_7d": None},
        "availability": {
            "subscribers": "Unavailable",
            "growth_7d": "Unavailable",
            "posts_7d": "Unavailable",
        },
    }
