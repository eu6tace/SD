"""Database-backed history API tests.

These tests run in the PostgreSQL CI job after Alembic migrations. They are
skipped in the lightweight unit-test job where DATABASE_URL is not configured.
"""
import asyncio
import os
from datetime import datetime, timedelta, timezone

# Route imports instantiate application settings during collection. Keep the
# lightweight unit-test job hermetic when no deployment environment is present.
os.environ.setdefault("BOT_TOKEN", "123456:TEST_TOKEN")
os.environ.setdefault("OWNER_TELEGRAM_ID", "123456789")
os.environ.setdefault("WEBAPP_URL", "https://example.invalid")

import pytest
from fastapi import HTTPException

pytestmark = pytest.mark.skipif(
    not os.getenv("DATABASE_URL"),
    reason="PostgreSQL integration tests require DATABASE_URL",
)

from app.api.routes import channel_posts, disable_channel, reaction_history, subscriber_history
from app.db.session import AsyncSessionLocal, engine
from app.collector import claim_update, current_update_id
from app.models.entities import (
    Channel,
    ChannelSnapshot,
    Post,
    PostReactionSnapshot,
    ProcessedUpdate,
)


def test_subscriber_history_returns_ordered_official_snapshots():
    async def scenario():
        async with AsyncSessionLocal() as session:
            now = datetime.now(timezone.utc)
            channel = Channel(
                telegram_id=-(int(now.timestamp() * 1_000_000) % 8_000_000_000),
                title="integration-subscriber-history",
                is_active=True,
            )
            session.add(channel)
            await session.flush()
            session.add_all([
                ChannelSnapshot(
                    channel_id=channel.id,
                    subscriber_count=120,
                    captured_at=now - timedelta(days=2),
                    source="bot_api",
                ),
                ChannelSnapshot(
                    channel_id=channel.id,
                    subscriber_count=135,
                    captured_at=now - timedelta(days=1),
                    source="bot_api",
                ),
            ])
            await session.commit()

            try:
                result = await subscriber_history(
                    channel.id, {"id": 1}, session, days=30
                )
                assert [item["subscribers"] for item in result["items"]] == [120, 135]
                assert result["availability"] == "Official"
                assert all(item["status"] == "Official" for item in result["items"])
            finally:
                await session.delete(channel)
                await session.commit()

        await engine.dispose()

        await engine.dispose()

    asyncio.run(scenario())


def test_posts_history_paginates_and_returns_latest_reaction_state():
    async def scenario():
        async with AsyncSessionLocal() as session:
            now = datetime.now(timezone.utc)
            channel = Channel(
                telegram_id=-(int(now.timestamp() * 1_000_000) % 8_000_000_000),
                title="integration-post-history",
                is_active=True,
            )
            session.add(channel)
            await session.flush()

            posts = [
                Post(
                    channel_id=channel.id,
                    message_id=message_id,
                    published_at=now - timedelta(hours=hours_ago),
                    text=f"post-{message_id}",
                    media_type="text",
                )
                for message_id, hours_ago in [(101, 3), (102, 2), (103, 1)]
            ]
            session.add_all(posts)
            await session.flush()
            middle_post = posts[1]
            session.add_all([
                PostReactionSnapshot(
                    post_id=middle_post.id,
                    emoji="🔥",
                    count=1,
                    captured_at=now - timedelta(minutes=2),
                ),
                PostReactionSnapshot(
                    post_id=middle_post.id,
                    emoji="🔥",
                    count=4,
                    captured_at=now - timedelta(minutes=1),
                ),
                PostReactionSnapshot(
                    post_id=middle_post.id,
                    emoji="❤️",
                    count=2,
                    captured_at=now - timedelta(minutes=1),
                ),
            ])
            await session.commit()

            try:
                result = await channel_posts(
                    channel.id, {"id": 1}, session, limit=1, offset=1
                )
                assert result["pagination"] == {"limit": 1, "offset": 1, "total": 3}
                assert len(result["items"]) == 1
                item = result["items"][0]
                assert item["message_id"] == 102
                assert item["reactions"] == {"🔥": 4, "❤️": 2}
                assert item["reactions_status"] == "Collected"
                assert item["status"] == "Collected"
            finally:
                await session.delete(channel)
                await session.commit()

        await engine.dispose()

    asyncio.run(scenario())


def test_history_endpoints_return_404_for_unknown_channel():
    async def scenario():
        async with AsyncSessionLocal() as session:
            with pytest.raises(HTTPException) as history_error:
                await subscriber_history(2_000_000_000, {"id": 1}, session, days=30)
            assert history_error.value.status_code == 404

            with pytest.raises(HTTPException) as posts_error:
                await channel_posts(2_000_000_000, {"id": 1}, session, limit=10, offset=0)
            assert posts_error.value.status_code == 404

        await engine.dispose()

    asyncio.run(scenario())



def test_channel_disable_and_update_claim_are_transactional():
    async def scenario():
        async with AsyncSessionLocal() as session:
            channel = Channel(
                telegram_id=-(int(datetime.now(timezone.utc).timestamp() * 1_000_000) % 8_000_000_000),
                title="integration-disable-channel",
                is_active=True,
            )
            session.add(channel)
            await session.commit()
            channel_id = channel.id

            await disable_channel(channel_id, {"id": 1}, session)
            await session.refresh(channel)
            assert channel.is_active is False

            with pytest.raises(HTTPException) as missing:
                await disable_channel(2_000_000_001, {"id": 1}, session)
            assert missing.value.status_code == 404

        update_id = int(datetime.now(timezone.utc).timestamp() * 1_000_000) % 8_000_000_000
        token = current_update_id.set(update_id)
        try:
            async with AsyncSessionLocal() as session:
                async with session.begin():
                    assert await claim_update(session) is True
                    assert await claim_update(session) is False

            async with AsyncSessionLocal() as session:
                assert await claim_update(session) is False

            rollback_id = update_id + 1
            current_update_id.set(rollback_id)
            async with AsyncSessionLocal() as session:
                async with session.begin():
                    assert await claim_update(session) is True
                    await session.rollback()

            async with AsyncSessionLocal() as session:
                async with session.begin():
                    assert await claim_update(session) is True

        finally:
            current_update_id.reset(token)

        await engine.dispose()

    asyncio.run(scenario())


def test_reaction_history_returns_observed_per_post_snapshots():
    async def scenario():
        async with AsyncSessionLocal() as session:
            now = datetime.now(timezone.utc)
            channel = Channel(telegram_id=-(int(now.timestamp() * 1_000_000) % 8_000_000_000), title="integration-reaction-history", is_active=True)
            session.add(channel)
            await session.flush()
            post = Post(channel_id=channel.id, message_id=501, published_at=now - timedelta(days=1), text="reaction history", media_type="text")
            session.add(post)
            await session.flush()
            captured_at = now - timedelta(minutes=3)
            session.add_all([
                PostReactionSnapshot(post_id=post.id, emoji="🔥", count=4, captured_at=captured_at),
                PostReactionSnapshot(post_id=post.id, emoji="❤️", count=2, captured_at=captured_at),
                PostReactionSnapshot(post_id=post.id, emoji="🔥", count=7, captured_at=now - timedelta(minutes=2)),
            ])
            await session.commit()
            try:
                result = await reaction_history(channel.id, {"id": 1}, session, days=30)
                assert result["availability"] == "Collected"
                assert [item["total_reactions"] for item in result["items"]] == [6, 7]
                assert all(item["message_id"] == 501 for item in result["items"])
                assert "not a channel-wide total" in result["series_semantics"]
            finally:
                await session.delete(channel)
                await session.commit()
        await engine.dispose()
    asyncio.run(scenario())
