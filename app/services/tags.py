from pathlib import Path

from mutagen.flac import FLAC


BOT_URL = "https://t.me/beat75portstore_bot"


def add_bot_metadata(file_path: Path):

    if file_path.suffix.lower() != ".flac":
        return

    audio = FLAC(file_path)

    if audio.tags is None:
        audio.add_tags()

    audio["COMMENT"] = [BOT_URL]
    audio["SOURCE"] = [BOT_URL]

    audio.save()
