import asyncio
from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import Message, WebAppInfo, InlineKeyboardMarkup, InlineKeyboardButton
from app.core.config import settings

bot = Bot(settings.bot_token)
dp = Dispatcher()


@dp.message(CommandStart())
async def start(message: Message):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="Открыть аналитику", web_app=WebAppInfo(url=settings.webapp_url))]])
    await message.answer("Панель аналитики каналов готова к подключению.", reply_markup=keyboard)


async def main():
    if settings.polling_enabled:
        await dp.start_polling(bot, allowed_updates=["message", "channel_post", "edited_channel_post", "message_reaction", "message_reaction_count"])


if __name__ == "__main__":
    asyncio.run(main())
