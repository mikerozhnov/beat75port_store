import asyncio
from pathlib import Path

from aiogram import Router
from aiogram.types import Message
from aiogram.types.input_file import FSInputFile

from app.database.db import get_downloads, consume_download


router = Router()

BEATPORTDL = Path(
    "/Users/kamr/beat75port_store/beatportdl/beatportdl"
)

PROJECT_DIR = Path(
    "/Users/kamr/beat75port_store"
)

AUDIO_EXTENSIONS = {
    ".flac",
    ".mp3",
    ".wav",
    ".aiff",
    ".m4a",
}


def get_audio_files():

    files = {}

    for path in PROJECT_DIR.rglob("*"):

        if not path.is_file():
            continue

        if any(
            part in {".git", "venv", "__pycache__"}
            for part in path.parts
        ):
            continue

        if path.suffix.lower() not in AUDIO_EXTENSIONS:
            continue

        try:
            stat = path.stat()
            files[path.resolve()] = (
                stat.st_mtime,
                stat.st_size,
            )
        except OSError:
            pass

    return files


@router.message(
    lambda message: (
        message.text
        and "beatport.com" in message.text.lower()
    )
)
async def download_from_beatport(message: Message):

    telegram_id = message.from_user.id

    # Проверяем лимит ДО запуска BeatportDL
    remaining = await get_downloads(telegram_id)

    print(
        f"USER {telegram_id} | DOWNLOADS LEFT: {remaining}"
    )

    if remaining <= 0:

        await message.answer(
            "❌ You have no downloads left.\n\n"
            "⭐ Please purchase a download package."
        )

        return

    await message.answer(
        f"📦 Downloads remaining: {remaining}\n\n"
        "⬇️ Downloading your Beatport track...\n\n"
        "Please wait."
    )

    url = message.text.strip()

    before = get_audio_files()

    process = await asyncio.create_subprocess_exec(
        str(BEATPORTDL),
        url,
        cwd=str(BEATPORTDL.parent),
        stdin=asyncio.subprocess.DEVNULL,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.STDOUT,
    )

    try:

        output, _ = await asyncio.wait_for(
            process.communicate(),
            timeout=600
        )

    except asyncio.TimeoutError:

        process.kill()
        await process.wait()

        await message.answer(
            "❌ Download timeout."
        )

        return

    log = output.decode(
        "utf-8",
        errors="ignore"
    )

    print("\n===== BEATPORTDL =====")
    print(log)
    print("======================\n")

    after = get_audio_files()

    changed_files = []

    for path, info in after.items():

        if path not in before:

            changed_files.append(path)
            continue

        old_mtime, old_size = before[path]
        new_mtime, new_size = info

        if (
            new_mtime != old_mtime
            or new_size != old_size
        ):

            changed_files.append(path)

    changed_files.sort(
        key=lambda p: p.stat().st_mtime,
        reverse=True
    )

    if not changed_files:

        await message.answer(
            "❌ BeatportDL finished, "
            "but no audio file was found."
        )

        return

    file_path = changed_files[0]

    print(
        f"✅ Sending file: {file_path}"
    )

    try:

        await message.answer_document(
            document=FSInputFile(file_path),
            caption="✅ Your Beatport track is ready."
        )

        # Списываем 1 скачивание только после успешной отправки
        success, new_remaining = await consume_download(
            telegram_id
        )

        if not success:

            print(
                f"⚠️ Could not consume download for {telegram_id}"
            )

            await message.answer(
                "⚠️ File sent, but download counter "
                "could not be updated."
            )

        else:

            await message.answer(
                f"📦 Downloads remaining: {new_remaining}"
            )

        print(
            f"✅ File sent to Telegram"
        )

        file_path.unlink()

        print(
            f"🗑 Deleted permanently: {file_path}"
        )

    except Exception as error:

        print(
            f"❌ Telegram send error: {error}"
        )

        await message.answer(
            f"❌ Could not send the file to Telegram.\n\n"
            f"{error}"
        )
