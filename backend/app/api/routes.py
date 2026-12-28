from datetime import datetime, timedelta, timezone
from typing import Annotated

from aiogram import Bot
from aiogram.exceptions import TelegramAPIError
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.channel_identifiers import parse_chat_reference
from app.api.deps import require_owner
from app.core.config import settings
from app.db.session import get_session
from app.models.entities import Channel, ChannelSnapshot, Post, PostReactionSnapshot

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


@router.get("/channels/{channel_id}/subscribers/history")
async def subscriber_history(
    channel_id: int,
    _: OwnerDep,
    session: SessionDep,
    days: int = Query(default=30, ge=1, le=365),
):
    channel = await session.get(Channel, channel_id)
    if channel is None:
        raise HTTPException(status_code=404, detail="Channel not found")
    since = datetime.now(timezone.utc) - timedelta(days=days)
    snapshots = (await session.scalars(
        select(ChannelSnapshot)
        .where(
            ChannelSnapshot.channel_id == channel_id,
            ChannelSnapshot.captured_at >= since,
        )
        .order_by(ChannelSnapshot.captured_at.asc())
    )).all()
    return {
        "channel_id": channel_id,
        "items": [
            {
                "captured_at": item.captured_at.isoformat(),
                "subscribers": item.subscriber_count,
                "status": "Official" if item.source == "bot_api" else "Collected",
            }
            for item in snapshots
        ],
        "availability": "Official" if snapshots and all(item.source == "bot_api" for item in snapshots) else ("Collected" if snapshots else "Unavailable"),
    }


@router.get("/channels/{channel_id}/reactions/history")
async def reaction_history(
    channel_id: int,
    _: OwnerDep,
    session: SessionDep,
    days: int = Query(default=30, ge=1, le=365),
):
    """Return observed per-post reaction snapshots, not an inferred channel total."""
    channel = await session.get(Channel, channel_id)
    if channel is None:
        raise HTTPException(status_code=404, detail="Channel not found")
    since = datetime.now(timezone.utc) - timedelta(days=days)
    rows = (await session.execute(
        select(PostReactionSnapshot.captured_at, PostReactionSnapshot.post_id, Post.message_id, PostReactionSnapshot.count)
        .join(Post, Post.id == PostReactionSnapshot.post_id)
        .where(Post.channel_id == channel_id, PostReactionSnapshot.captured_at >= since)
        .order_by(PostReactionSnapshot.captured_at.asc(), Post.message_id.asc())
    )).all()
    grouped: dict[tuple[datetime, int, int], int] = {}
    for captured_at, post_id, message_id, count in rows:
        key = (captured_at, post_id, message_id)
        grouped[key] = grouped.get(key, 0) + count
    items = [
        {"captured_at": captured_at.isoformat(), "message_id": message_id, "total_reactions": total, "status": "Collected"}
        for (captured_at, _post_id, message_id), total in grouped.items()
    ]
    return {
        "channel_id": channel_id,
        "items": items,
        "availability": "Collected" if items else "Unavailable",
        "series_semantics": "Each point sums one observed update for one post; it is not a channel-wide total.",
    }

@router.get("/channels/{channel_id}/posts")
async def channel_posts(
    channel_id: int,
    _: OwnerDep,
    session: SessionDep,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    channel = await session.get(Channel, channel_id)
    if channel is None:
        raise HTTPException(status_code=404, detail="Channel not found")

    total = await session.scalar(
        select(func.count(Post.id)).where(Post.channel_id == channel_id)
    ) or 0
    posts = (await session.scalars(
        select(Post)
        .where(Post.channel_id == channel_id)
        .order_by(Post.published_at.desc(), Post.message_id.desc())
        .limit(limit)
        .offset(offset)
    )).all()

    post_ids = [post.id for post in posts]
    latest_reactions: dict[int, dict[str, int]] = {}
    if post_ids:
        snapshots = (await session.scalars(
            select(PostReactionSnapshot)
            .where(PostReactionSnapshot.post_id.in_(post_ids))
            .order_by(PostReactionSnapshot.captured_at.desc(), PostReactionSnapshot.id.desc())
        )).all()
        seen: set[tuple[int, str]] = set()
        for snapshot in snapshots:
            key = (snapshot.post_id, snapshot.emoji)
            if key in seen:
                continue
            seen.add(key)
            latest_reactions.setdefault(snapshot.post_id, {})[snapshot.emoji] = snapshot.count

    return {
        "channel_id": channel_id,
        "items": [
            {
                "id": post.id,
                "message_id": post.message_id,
                "published_at": post.published_at.isoformat(),
                "text": post.text,
                "media_type": post.media_type,
                "reactions": latest_reactions.get(post.id, {}),
                "reactions_status": "Collected" if post.id in latest_reactions else "Unavailable",
                "status": "Collected",
            }
            for post in posts
        ],
        "pagination": {"limit": limit, "offset": offset, "total": total},
    }
