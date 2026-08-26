from aiogram import Router
from aiogram.types import Message

from app.database.db import get_downloads


router = Router()


@router.message(lambda message: message.text == "🎵 Download a Track")
async def download_track_menu(message: Message):

    await message.answer(
        "🎵 Send me a direct Beatport track link.\n\n"
        "Example:\n"
        "https://www.beatport.com/track/beccas-booty/29717591"
    )


@router.message(lambda message: message.text == "📦 My Downloads")
async def my_downloads(message: Message):

    remaining = await get_downloads(
        message.from_user.id
    )

    await message.answer(
        f"📦 Downloads remaining: {remaining}"
    )


@router.message(lambda message: message.text == "💳 Payment")
async def payment_menu(message: Message):

    await message.answer(
        "💳 Payments\n\n"
        "Choose a download package:"
    )


@router.message(lambda message: message.text == "☎️ Support")
async def support_menu(message: Message):

    await message.answer(
        "@beatport_support"
    )
