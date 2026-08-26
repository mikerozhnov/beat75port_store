from aiogram import Router
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    LabeledPrice,
    Message,
    PreCheckoutQuery,
)

from app.database.db import set_downloads


router = Router()


def buy_keyboard():

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="⭐ 1,499 Stars — 1,000 Downloads",
                    callback_data="buy_1000"
                )
            ],
            [
                InlineKeyboardButton(
                    text="⭐ 2,499 Stars — 2,000 Downloads",
                    callback_data="buy_2000"
                )
            ]
        ]
    )


@router.message(
    lambda message:
    message.text == "⭐ Buy Downloads"
)
async def buy_downloads(message: Message):

    await message.answer(
        "⭐ Choose your subscription:",
        reply_markup=buy_keyboard()
    )


@router.callback_query(
    lambda call: call.data == "buy_1000"
)
async def buy_1000(call: CallbackQuery):

    await call.bot.send_invoice(
        chat_id=call.from_user.id,
        title="1,000 Downloads",
        description="1,000 FLAC downloads for 30 days",
        payload="package_1000",
        currency="XTR",
        provider_token="",
        prices=[
            LabeledPrice(
                label="1,000 Downloads / 30 Days",
                amount=1499
            )
        ]
    )

    await call.answer()


@router.callback_query(
    lambda call: call.data == "buy_2000"
)
async def buy_2000(call: CallbackQuery):

    await call.bot.send_invoice(
        chat_id=call.from_user.id,
        title="2,000 Downloads",
        description="2,000 FLAC downloads for 30 days",
        payload="package_2000",
        currency="XTR",
        provider_token="",
        prices=[
            LabeledPrice(
                label="2,000 Downloads / 30 Days",
                amount=2499
            )
        ]
    )

    await call.answer()


@router.pre_checkout_query()
async def pre_checkout(
    query: PreCheckoutQuery
):

    if query.invoice_payload not in {
        "package_1000",
        "package_2000"
    }:

        await query.answer(
            ok=False,
            error_message="Invalid subscription."
        )

        return

    await query.answer(ok=True)


@router.message(
    lambda message:
    message.successful_payment is not None
)
async def successful_payment(message: Message):

    payment = message.successful_payment

    if payment.invoice_payload == "package_1000":

        amount = 1000
        stars = 1499

    elif payment.invoice_payload == "package_2000":

        amount = 2000
        stars = 2499

    else:
        return

    await set_downloads(
        message.from_user.id,
        amount,
        30
    )

    await message.answer(
        f"✅ Subscription activated!\n\n"
        f"⭐ Paid: {stars} Stars\n"
        f"📥 Downloads: {amount}\n"
        f"📅 Valid for: 30 days"
    )
