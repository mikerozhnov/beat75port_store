import asyncio
import os

from dotenv import load_dotenv
from aiogram import Bot, Dispatcher
from aiogram.client.session.aiohttp import AiohttpSession

from app.handlers.admin import router as admin_router
from app.handlers.download import router as download_router
from app.handlers.payment import router as payment_router
from app.handlers.start import router as start_router
from app.handlers.balance import router as balance_router
from app.handlers.menu import router as menu_router
from app.database.db import create_db


load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")


session = AiohttpSession(timeout=1200)
bot = Bot(token=BOT_TOKEN, session=session)

dp = Dispatcher()


dp.include_router(start_router)
dp.include_router(balance_router)
dp.include_router(menu_router)
dp.include_router(payment_router)
dp.include_router(download_router)
dp.include_router(admin_router)


async def main():

    print("Beat75Port Store started")

    await create_db()

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
