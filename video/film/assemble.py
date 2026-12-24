"""Joins the silent film and the soundtrack, and writes the credits for the YouTube description."""

import json
import subprocess

from .constants import ASSETS_FILE, CREDITS, FILM, FILM_SECONDS, SILENT_FILM, SOUNDTRACK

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


def main() -> None:
    CREDITS.write_text(credits_text(json.loads(ASSETS_FILE.read_text(encoding="utf-8"))), encoding="utf-8")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(SILENT_FILM), "-i", str(SOUNDTRACK), "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "320k", "-t", str(FILM_SECONDS), "-movflags", "+faststart", str(FILM)],
                   check=True)
    print(FILM)


if __name__ == "__main__":
    main()
