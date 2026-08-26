from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


router = Router()


main_menu = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="⭐ Buy Downloads"),
            KeyboardButton(text="🎵 Download a Track"),
        ],
        [
            KeyboardButton(text="📦 My Downloads"),
            KeyboardButton(text="💳 Payment"),
        ],
        [
            KeyboardButton(text="☎️ Support"),
        ],
    ],
    resize_keyboard=True,
    is_persistent=True,
    input_field_placeholder="Choose an option..."
)


@router.message(CommandStart())
async def start(message: Message):

    await message.answer(
        "🎧 <b>Welcome to Beat75Port</b>\n\n"
        "🔥 <b>Premium DJ Music Store</b>\n\n"
        "Get high-quality tracks for your DJ sets — "
        "delivered directly to you in <b>FLAC</b> format.\n\n"
        "⚡ <b>How it works:</b>\n"
        "1. Choose your download package\n"
        "2. Send a direct Beatport track link\n"
        "3. Get the FLAC file directly in Telegram\n\n"
        "🎵 <b>Direct Beatport track links only</b>\n"
        "💎 Fast delivery • FLAC quality • Simple pricing\n\n"
        "Choose an option below 👇",
        parse_mode="HTML",
        reply_markup=main_menu
    )
