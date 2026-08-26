from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


main_menu = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="⭐ Buy Downloads"),
            KeyboardButton(text="🎵 Download a Track")
        ],
        [
            KeyboardButton(text="📦 My Downloads"),
            KeyboardButton(text="💳 Payment")
        ],
        [
            KeyboardButton(text="☎️ Support")
        ]
    ],
    resize_keyboard=True
)
