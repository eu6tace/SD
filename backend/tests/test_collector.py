from types import SimpleNamespace

from app.collector import message_content, reaction_rows


def test_message_content_prefers_text_and_detects_photo():
    message = SimpleNamespace(
        text="hello", caption=None, photo=[object()], video=None,
        animation=None, document=None, audio=None, voice=None,
        video_note=None, sticker=None,
    )
    assert message_content(message) == ("hello", "photo")


def test_message_content_uses_caption_for_media():
    message = SimpleNamespace(
        text=None, caption="caption", photo=None, video=object(),
        animation=None, document=None, audio=None, voice=None,
        video_note=None, sticker=None,
    )
    assert message_content(message) == ("caption", "video")


def test_reaction_rows_support_standard_and_custom_emoji():
    reactions = [
        SimpleNamespace(type=SimpleNamespace(type="emoji", emoji="🔥"), total_count=4),
        SimpleNamespace(type=SimpleNamespace(type="custom_emoji", custom_emoji_id="123"), total_count=2),
    ]
    assert reaction_rows(reactions) == [("🔥", 4), ("custom:123", 2)]


def test_complete_reaction_state_zeroes_removed_emojis():
    from app.collector import complete_reaction_state

    reactions = [
        SimpleNamespace(type=SimpleNamespace(type="emoji", emoji="🔥"), total_count=3),
    ]
    assert complete_reaction_state({"🔥", "👍"}, reactions) == {"🔥": 3, "👍": 0}


def test_complete_reaction_state_keeps_new_custom_emoji():
    from app.collector import complete_reaction_state

    reactions = [
        SimpleNamespace(type=SimpleNamespace(type="custom_emoji", custom_emoji_id="123"), total_count=2),
    ]
    assert complete_reaction_state(set(), reactions) == {"custom:123": 2}


def test_claim_update_without_context_is_noop():
    import asyncio
    from app.collector import claim_update, current_update_id

    class Session:
        async def scalar(self, statement):
            raise AssertionError("database must not be queried without update id")

    token = current_update_id.set(None)
    try:
        assert asyncio.run(claim_update(Session())) is True
    finally:
        current_update_id.reset(token)


def test_claim_update_uses_update_id_and_insert_statement():
    import asyncio
    from app.collector import claim_update, current_update_id

    class Session:
        statement = None

        async def scalar(self, statement):
            self.statement = statement
            return 987654

    session = Session()
    token = current_update_id.set(987654)
    try:
        assert asyncio.run(claim_update(session)) is True
        assert session.statement is not None
        assert "processed_updates" in str(session.statement)
    finally:
        current_update_id.reset(token)
