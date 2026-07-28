import asyncio
import os

from dotenv import load_dotenv
from aiogram import Bot, Dispatcher
from aiogram.types import Message
from aiogram.filters import Command

from app.handlers.admin import router as admin_router
from app.handlers.payment import router as payment_router
from app.database.db import create_db


load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")


bot = Bot(token=BOT_TOKEN)

dp = Dispatcher()


dp.include_router(admin_router)
dp.include_router(payment_router)


@dp.message(Command("start"))
async def start(message: Message):

    await message.answer(
        "🎧 Welcome to Beat75Port\n\n"
        "🔥 Premium DJ Music Store\n\n"
        "Buy tracks using Telegram Stars ⭐"
    )


async def main():

    print("Beat75Port Store started")

    await create_db()

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
