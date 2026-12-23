import pytest

from app.api.channel_identifiers import parse_chat_reference


def test_parse_public_channel_username():
    assert parse_chat_reference("  @example_channel  ") == "@example_channel"


def test_parse_private_channel_id():
    assert parse_chat_reference("-1001234567890") == -1001234567890


def test_parse_rejects_empty_identifier():
    with pytest.raises(ValueError, match="required"):
        parse_chat_reference("   ")
