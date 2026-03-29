import asyncio
import os

from aiogram import Bot, Dispatcher
from dotenv import load_dotenv

from bot.database.expenses import init_db
from bot.handlers.expense import router


async def main():
    load_dotenv()

    bot_token = os.getenv("BOT_TOKEN")
    if not bot_token:
        raise ValueError("BOT_TOKEN не найден в .env")

    init_db()

    bot = Bot(token=bot_token)
    dp = Dispatcher()

    dp.include_router(router)

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())