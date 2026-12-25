import asyncio
import logging

from aiogram import BaseMiddleware, Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message, Update, WebAppInfo

from app.collector import (
    collect_active_subscriber_snapshots,
    collect_channel_post,
    collect_reaction_counts,
    current_update_id,
)
from app.core.config import settings

logger = logging.getLogger(__name__)

bot = Bot(settings.bot_token)
dp = Dispatcher()


class UpdateIdMiddleware(BaseMiddleware):
    async def __call__(self, handler, event: Update, data):
        token = current_update_id.set(event.update_id)
        try:
            return await handler(event, data)
        finally:
            current_update_id.reset(token)


dp.update.outer_middleware(UpdateIdMiddleware())


@dp.message(CommandStart())
async def start(message: Message):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(
            text="Открыть аналитику",
            web_app=WebAppInfo(url=settings.webapp_url),
        )
    ]])
    await message.answer(
        "Панель аналитики каналов готова к подключению.",
        reply_markup=keyboard,
    )


@dp.channel_post()
async def on_channel_post(message: Message):
    await collect_channel_post(message)


@dp.edited_channel_post()
async def on_edited_channel_post(message: Message):
    await collect_channel_post(message)


@dp.message_reaction_count()
async def on_reaction_count(update):
    await collect_reaction_counts(update)


async def subscriber_snapshot_loop():
    """Collect official subscriber counts on a bounded periodic schedule."""
    interval = max(300, settings.subscriber_snapshot_interval_seconds)
    while True:
        try:
            await collect_active_subscriber_snapshots(bot)
        except Exception:
            # Keep polling alive but make repeated collection failures observable.
            logger.exception("Subscriber snapshot cycle failed")
        await asyncio.sleep(interval)


async def main():
    if not settings.polling_enabled:
        await bot.session.close()
        return

    scheduler_task = asyncio.create_task(subscriber_snapshot_loop())
    try:
        await dp.start_polling(
            bot,
            allowed_updates=[
                "message",
                "channel_post",
                "edited_channel_post",
                "message_reaction",
                "message_reaction_count",
            ],
        )
    finally:
        scheduler_task.cancel()
        await asyncio.gather(scheduler_task, return_exceptions=True)
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
