import asyncio
import os

# Importing the application constructs Settings at module import time.
# Use non-secret placeholders for isolated unit tests only.
os.environ.setdefault("BOT_TOKEN", "123456:TEST_TOKEN")
os.environ.setdefault("OWNER_TELEGRAM_ID", "123456789")
os.environ.setdefault("WEBAPP_URL", "https://example.invalid")

from fastapi import HTTPException

from app import main


class FakeConnection:
    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, traceback):
        return False

    async def execute(self, statement):
        return 1


class HealthyEngine:
    def connect(self):
        return FakeConnection()


def test_liveness_does_not_depend_on_database():
    assert asyncio.run(main.liveness()) == {"status": "ok"}


def test_readiness_checks_database(monkeypatch):
    monkeypatch.setattr(main, "engine", HealthyEngine())
    assert asyncio.run(main.readiness()) == {"status": "ready", "database": "ok"}


def test_readiness_returns_503_when_database_is_unavailable(monkeypatch):
    class BrokenEngine:
        def connect(self):
            raise main.SQLAlchemyError("connection refused")

    monkeypatch.setattr(main, "engine", BrokenEngine())
    try:
        asyncio.run(main.readiness())
    except HTTPException as exc:
        assert exc.status_code == 503
        assert exc.detail == "database_unavailable"
    else:
        raise AssertionError("readiness must fail when PostgreSQL is unavailable")
