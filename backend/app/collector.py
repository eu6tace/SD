from datetime import datetime, timezone
import logging
from contextvars import ContextVar

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert

from app.models.entities import Channel, ChannelSnapshot, Post, PostReactionSnapshot, ProcessedUpdate

logger = logging.getLogger(__name__)
current_update_id: ContextVar[int | None] = ContextVar("current_update_id", default=None)


async def claim_update(session) -> bool:
    """Claim the current Telegram update inside the caller's data transaction."""
    update_id = current_update_id.get()
    if update_id is None:
        return True
    statement = insert(ProcessedUpdate).values(
        update_id=update_id,
        processed_at=datetime.now(timezone.utc),
    ).on_conflict_do_nothing().returning(ProcessedUpdate.update_id)
    return (await session.scalar(statement)) is not None


def message_content(message) -> tuple[str | None, str]:
    text = message.text or message.caption
    if message.photo:
        kind = "photo"
    elif message.video:
        kind = "video"
    elif message.animation:
        kind = "animation"
    elif message.document:
        kind = "document"
    elif message.audio:
        kind = "audio"
    elif message.voice:
        kind = "voice"
    elif message.video_note:
        kind = "video_note"
    elif message.sticker:
        kind = "sticker"
    else:
        kind = "text"
    return text, kind


async def collect_channel_post(message) -> bool:
    """Persist a post only for a channel already registered by its owner."""
    from app.db.session import AsyncSessionLocal
    async with AsyncSessionLocal() as session:
        channel = await session.scalar(
            select(Channel).where(Channel.telegram_id == message.chat.id, Channel.is_active.is_(True))
        )
        if channel is None:
            return False

        if not await claim_update(session):
            return False

        body, media_type = message_content(message)
        statement = (
            insert(Post)
            .values(
                channel_id=channel.id,
                message_id=message.message_id,
                published_at=message.date,
                text=body,
                media_type=media_type,
            )
            .on_conflict_do_update(
                index_elements=["channel_id", "message_id"],
                set_={"published_at": message.date, "text": body, "media_type": media_type},
            )
        )
        await session.execute(statement)
        await session.commit()
        return True


def reaction_rows(reactions) -> list[tuple[str, int]]:
    rows: list[tuple[str, int]] = []
    for item in reactions:
        reaction_type = item.type
        if reaction_type.type == "emoji":
            key = reaction_type.emoji
        elif reaction_type.type == "custom_emoji":
            key = f"custom:{reaction_type.custom_emoji_id}"
        else:
            key = reaction_type.type
        rows.append((key, item.total_count))
    return rows


def complete_reaction_state(known_emojis: set[str], reactions) -> dict[str, int]:
    """Return the complete current aggregate state, zeroing previously seen keys."""
    current_counts = dict(reaction_rows(reactions))
    return {emoji: current_counts.get(emoji, 0) for emoji in known_emojis | set(current_counts)}


async def collect_reaction_counts(update) -> bool:
    """Store a complete aggregate reaction state, including removed reactions as zero."""
    from app.db.session import AsyncSessionLocal
    from app.models.entities import PostReactionSnapshot

    async with AsyncSessionLocal() as session:
        channel = await session.scalar(
            select(Channel).where(Channel.telegram_id == update.chat.id, Channel.is_active.is_(True))
        )
        if channel is None:
            return False
        post = await session.scalar(
            select(Post).where(
                Post.channel_id == channel.id,
                Post.message_id == update.message_id,
            )
        )
        if post is None:
            return False

        captured_at = update.date
        if captured_at.tzinfo is None:
            captured_at = captured_at.replace(tzinfo=timezone.utc)

        if not await claim_update(session):
            return False

        # The update is a full aggregate state. Preserve previously observed emoji keys
        # and explicitly write zero when an emoji disappears from the current payload.
        known_emojis = set((await session.scalars(
            select(PostReactionSnapshot.emoji).where(PostReactionSnapshot.post_id == post.id)
        )).all())
        current_counts = complete_reaction_state(known_emojis, update.reactions)

        for emoji in sorted(current_counts):
            statement = insert(PostReactionSnapshot).values(
                post_id=post.id,
                emoji=emoji,
                count=current_counts[emoji],
                captured_at=captured_at,
            ).on_conflict_do_update(
                constraint="uq_post_reaction_snapshot",
                set_={"count": current_counts[emoji]},
            )
            await session.execute(statement)

        await session.commit()
        return True


async def collect_subscriber_snapshot(bot, channel: Channel) -> int:
    """Read the current official member count and persist a timestamped snapshot."""
    from app.db.session import AsyncSessionLocal
    count = await bot.get_chat_member_count(channel.telegram_id)
    async with AsyncSessionLocal() as session:
        session.add(ChannelSnapshot(
            channel_id=channel.id,
            subscriber_count=count,
            captured_at=datetime.now(timezone.utc),
            source="bot_api",
        ))
        await session.commit()
    return count


async def collect_active_subscriber_snapshots(bot) -> dict[str, int]:
    """Collect official member counts for all currently active channels."""
    from app.db.session import AsyncSessionLocal

    async with AsyncSessionLocal() as session:
        channels = (await session.scalars(
            select(Channel).where(Channel.is_active.is_(True)).order_by(Channel.id)
        )).all()
        targets = [(channel.id, channel.telegram_id) for channel in channels]

    results: dict[str, int] = {}
    for channel_id, telegram_id in targets:
        try:
            count = await bot.get_chat_member_count(telegram_id)
        except Exception:
            # One inaccessible channel must not prevent collection for others.
            logger.exception("Subscriber count request failed for channel_id=%s", channel_id)
            continue
        async with AsyncSessionLocal() as session:
            session.add(ChannelSnapshot(
                channel_id=channel_id,
                subscriber_count=count,
                captured_at=datetime.now(timezone.utc),
                source="bot_api",
            ))
            await session.commit()
        results[str(channel_id)] = count
    return results
