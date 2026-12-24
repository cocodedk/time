"""Joins the silent film and its sound, and writes the subtitles and the credits for YouTube."""

import json
import subprocess

from .constants import (
    ASSETS_FILE,
    CAPTION_IN,
    CREDITS,
    FILM,
    FILM_SECONDS,
    NARRATED,
    SILENT_FILM,
    SOUNDTRACK,
    SUBTITLES,
    VOICE,
)
from .shots import Shot, load_shots

HEADINGS = {"picture": "Pictures", "sound": "Sound", "font": "Lettering"}
CHANGES = "cropped, animated, cut, retuned or rearranged for this film"


def credits_text(assets: list[dict[str, str]]) -> str:
    """One line for each item: title, author, page, licence and its link."""
    parts = ["The makers of time. More at https://time.cocode.dk", f"All material below was {CHANGES}."]
    for kind, heading in HEADINGS.items():
        lines = [", ".join(filter(None, (a["title"], a["author"], a["source"], a["license"], a["license_url"])))
                 for a in assets if a["kind"] == kind]
        parts.append("\n".join([heading, *lines]))
    return "\n\n".join(parts) + "\n"


def clock(seconds: float) -> str:
    whole, thousandths = divmod(round(seconds * 1000), 1000)
    return f"{whole // 3600:02d}:{whole // 60 % 60:02d}:{whole % 60:02d},{thousandths:03d}"


def subtitles(shots: list[Shot]) -> str:
    """The same words as a subtitle file, each while its shot's words are on."""
    spoken = [s for s in shots if s.text]
    return "\n".join(f"{i}\n{clock(s.start + CAPTION_IN)} --> {clock(s.start + s.words_gone)}\n{s.text}\n"
                     for i, s in enumerate(spoken, 1))


def main() -> None:
    SUBTITLES.write_text(subtitles(load_shots()), encoding="utf-8")
    sound = NARRATED if VOICE.is_dir() else SOUNDTRACK
    CREDITS.write_text(credits_text(json.loads(ASSETS_FILE.read_text(encoding="utf-8"))), encoding="utf-8")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(SILENT_FILM), "-i", str(sound), "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "320k", "-t", str(FILM_SECONDS), "-movflags", "+faststart", str(FILM)],
                   check=True)
    print(FILM)


if __name__ == "__main__":
    main()
