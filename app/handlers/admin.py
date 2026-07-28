from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command

from app.database.db import Session, Track
from app.keyboards.payment import buy_button
from app.config import ADMIN_ID, CHANNEL_ID


router = Router()

states = {}


@router.message(Command("addtrack"))
async def add_track_start(message: Message):

    if message.from_user.id != ADMIN_ID:
        return

    states[message.from_user.id] = {}

    await message.answer(
        "📦 Send audio file or ZIP archive."
    )


@router.message(F.audio | F.document)
async def receive_file(message: Message):

    if message.from_user.id != ADMIN_ID:
        return

    if message.from_user.id not in states:
        return

    data = states[message.from_user.id]

    if message.audio:
        data["file_id"] = message.audio.file_id
        data["title"] = (
            message.audio.file_name
            or message.audio.title
            or "Unknown Track"
        )

    elif message.document:
        data["file_id"] = message.document.file_id
        data["title"] = message.document.file_name

    await message.answer(
        "⭐ Send price in Stars."
    )


@router.message(F.text)
async def process_steps(message: Message):

    if message.from_user.id != ADMIN_ID:
        return

    if message.from_user.id not in states:
        return

    data = states[message.from_user.id]


    if "price" not in data:

        try:
            data["price"] = int(message.text)

        except:
            await message.answer(
                "❌ Send only number."
            )
            return

        await message.answer(
            "📝 Send post description."
        )
        return


    data["caption"] = message.text


    async with Session() as session:

        track = Track(
            title=data["title"],
            file_id=data["file_id"],
            price=data["price"]
        )

        session.add(track)
        await session.commit()
        await session.refresh(track)


    post_text = (
        f"🎧 {data['title']}\n\n"
        f"{data['caption']}\n\n"
        f"⭐ Buy for {data['price']} Stars"
    )


    await message.bot.send_message(
        chat_id=CHANNEL_ID,
        text=post_text,
        reply_markup=buy_button(
            track.id,
            data["price"]
        )
    )


    del states[message.from_user.id]


    await message.answer(
        "✅ Published successfully."
    )
