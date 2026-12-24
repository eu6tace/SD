import asyncio

from aiogram import Bot, Dispatcher
from aiogram import BaseMiddleware
from aiogram.filters import CommandStart
from aiogram.types import (
    InlineKeyboardButton, InlineKeyboardMarkup, Message, Update, WebAppInfo,
)
from app.collector import (\n    collect_active_subscriber_snapshots, collect_channel_post, collect_reaction_counts, current_update_id,\n)
from app.core.config import settings

bot = Bot(settings.bot_token)
dp = Dispatcher()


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
    # Reuse the post collector; its unique key prevents duplicate rows.
    await collect_channel_post(message)


@dp.message_reaction_count()
async def on_reaction_count(update):
    await collect_reaction_counts(update)


async def main():
    if settings.polling_enabled:
        scheduler_task = asyncio.create_task(subscriber_snapshot_loop())
        try:
            await dp.start_polling(
                bot,
                allowed_updates=[
                    "message", "channel_post", "edited_channel_post",
                    "message_reaction", "message_reaction_count",
                ],
            )
        finally:
            scheduler_task.cancel()
            await asyncio.gather(scheduler_task, return_exceptions=True)
            await bot.session.close()
    else:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
