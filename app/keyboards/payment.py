from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def buy_button(track_id: int, price: int):

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=f"⭐ Buy for  {price} Stars",
                    callback_data=f"buy_{track_id}_{price}"
                )
            ]
        ]
    )

    return keyboard
