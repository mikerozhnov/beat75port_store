from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from app.config import ADMIN_ID
from app.database.db import get_subscription, set_downloads


router = Router()


@router.message(Command("id"))
async def show_id(message: Message):

    await message.answer(
        f"🆔 Your Telegram ID:\n\n{message.from_user.id}"
    )


@router.message(Command("downloads"))
async def show_downloads(message: Message):

    remaining, expires_at = await get_subscription(
        message.from_user.id
    )

    if expires_at is None:

        await message.answer(
            f"📦 Downloads remaining: {remaining}"
        )

        return

    expires_text = expires_at.strftime(
        "%d.%m.%Y %H:%M"
    )

    await message.answer(
        f"📦 Downloads remaining: {remaining}\n"
        f"📅 Subscription expires: {expires_text} UTC"
    )


@router.message(Command("setdownloads"))
async def set_user_downloads(message: Message):

    if message.from_user.id != ADMIN_ID:
        return

    parts = message.text.split()

    if len(parts) != 3:

        await message.answer(
            "Usage:\n"
            "/setdownloads TELEGRAM_ID AMOUNT"
        )

        return

    try:

        telegram_id = int(parts[1])
        amount = int(parts[2])

    except ValueError:

        await message.answer(
            "❌ Invalid numbers."
        )

        return

    if amount < 0:

        await message.answer(
            "❌ Amount cannot be negative."
        )

        return

    await set_downloads(
        telegram_id,
        amount,
        30
    )

    await message.answer(
        f"✅ Downloads updated.\n\n"
        f"👤 Telegram ID: {telegram_id}\n"
        f"📦 Downloads: {amount}"
    )
