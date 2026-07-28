from aiogram import Router, F
from aiogram.types import (
    CallbackQuery,
    LabeledPrice,
    PreCheckoutQuery,
    Message,
)

from app.database.db import Session, Track

router = Router()


@router.callback_query(F.data.startswith("buy_"))
async def buy_track(call: CallbackQuery):
    parts = call.data.split("_")

    track_id = int(parts[1])
    price = int(parts[2])

    async with Session() as session:
        track = await session.get(Track, track_id)

    if not track:
        await call.answer("Track not found")
        return

    await call.bot.send_invoice(
        chat_id=call.from_user.id,
        title=track.title,
        description="Beat75Port Track",
        payload=f"track_{track.id}_{price}",
        currency="XTR",
        prices=[
            LabeledPrice(
                label=track.title,
                amount=price,
            )
        ],
    )


@router.pre_checkout_query()
async def checkout(query: PreCheckoutQuery):
    await query.answer(ok=True)


@router.message(F.successful_payment)
async def successful_payment(message: Message):
    payload = message.successful_payment.invoice_payload.split("_")
    track_id = int(payload[1])

    async with Session() as session:
        track = await session.get(Track, track_id)

    if not track:
        return

    await message.answer_document(
        document=track.file_id,
        caption="✅ Thank you for your purchase!\n\nBeat75Port ⭐",
    )
