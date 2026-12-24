from datetime import datetime, timedelta, timezone
from typing import Annotated

from aiogram import Bot
from aiogram.exceptions import TelegramAPIError
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.channel_identifiers import parse_chat_reference
from app.api.deps import require_owner
from app.core.config import settings
from app.db.session import get_session
from app.models.entities import Channel, ChannelSnapshot, Post

router = APIRouter(prefix="/api")
SessionDep = Annotated[AsyncSession, Depends(get_session)]
OwnerDep = Annotated[dict, Depends(require_owner)]


class ChannelCreate(BaseModel):
    chat: str = Field(min_length=2, max_length=255)


@router.get("/me")
async def me(user: OwnerDep):
    return {"id": user["id"], "first_name": user.get("first_name", "")}


@router.get("/channels")
async def list_channels(_: OwnerDep, session: SessionDep):
    channels = (await session.scalars(select(Channel).order_by(Channel.created_at.desc()))).all()
    items = []
    for channel in channels:
        latest = await session.scalar(
            select(ChannelSnapshot).where(ChannelSnapshot.channel_id == channel.id)
            .order_by(ChannelSnapshot.captured_at.desc()).limit(1)
        )
        items.append({
            "id": channel.id,
            "telegram_id": channel.telegram_id,
            "title": channel.title,
            "username": channel.username,
            "is_active": channel.is_active,
            "subscribers": latest.subscriber_count if latest else None,
            "subscribers_status": "Official" if latest else "Unavailable",
        })
    return {"items": items}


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
        channel = Channel(telegram_id=chat.id, title=chat.title or str(chat.id),
                          username=chat.username, is_active=True)
        session.add(channel)
    else:
        channel.title = chat.title or channel.title
        channel.username = chat.username
        channel.is_active = True

    await session.commit()
    await session.refresh(channel)
    return {
        "id": channel.id, "telegram_id": channel.telegram_id, "title": channel.title,
        "username": channel.username, "is_active": channel.is_active, "status": "Official",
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
    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(days=7)
    channels = (await session.scalars(
        select(Channel).where(Channel.is_active.is_(True)).order_by(Channel.title)
    )).all()

    latest_total = 0
    baseline_total = 0
    all_have_latest = bool(channels)
    all_have_baseline = bool(channels)
    channel_items = []

    for channel in channels:
        latest = await session.scalar(
            select(ChannelSnapshot).where(ChannelSnapshot.channel_id == channel.id)
            .order_by(ChannelSnapshot.captured_at.desc()).limit(1)
        )
        baseline = await session.scalar(
            select(ChannelSnapshot).where(
                ChannelSnapshot.channel_id == channel.id,
                ChannelSnapshot.captured_at <= cutoff,
            ).order_by(ChannelSnapshot.captured_at.desc()).limit(1)
        )
        if latest is None:
            all_have_latest = False
        else:
            latest_total += latest.subscriber_count
        if baseline is None:
            all_have_baseline = False
        else:
            baseline_total += baseline.subscriber_count

        channel_items.append({
            "id": channel.id,
            "title": channel.title,
            "username": channel.username,
            "subscribers": latest.subscriber_count if latest else None,
            "subscribers_status": "Official" if latest else "Unavailable",
        })

    posts_7d = await session.scalar(
        select(func.count(Post.id)).join(Channel).where(
            Channel.is_active.is_(True), Post.published_at >= cutoff
        )
    ) or 0

    subscribers = latest_total if all_have_latest else None
    growth = latest_total - baseline_total if all_have_latest and all_have_baseline else None
    return {
        "channels": channel_items,
        "summary": {
            "subscribers": subscribers,
            "growth_7d": growth,
            "posts_7d": posts_7d,
        },
        "availability": {
            "subscribers": "Official" if subscribers is not None else "Unavailable",
            "growth_7d": "Calculated" if growth is not None else "Unavailable",
            "posts_7d": "Collected",
        },
        "generated_at": now.isoformat(),
    }
