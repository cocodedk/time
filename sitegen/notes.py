"""Reads the notes of one language from its vault folder."""

import re
from dataclasses import dataclass
from pathlib import Path

from .constants import BRIEF_CALLOUT, HUB, SOURCES

FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
TITLE = re.compile(r"^# (.+)$", re.MULTILINE)
PERSIAN_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
BRIEF = re.compile(rf"> \[!{BRIEF_CALLOUT}\][^\n]*\n((?:> - [^\n]*(?:\n|$))+)")


@dataclass(frozen=True)
class Note:
    slug: str
    lang: str
    title: str
    description: str
    group: str
    tags: tuple[str, ...]
    body: str
    brief: tuple[str, ...] = ()


def _field(frontmatter: str, key: str) -> str:
    match = re.search(rf"^\s*{key}: (.*)$", frontmatter, re.MULTILINE)
    return match.group(1).strip().strip('"') if match else ""


def parse(text: str, slug: str, lang: str) -> Note:
    match = FRONTMATTER.match(text)
    frontmatter, rest = (match.group(1), text[match.end():]) if match else ("", text)
    title = TITLE.search(rest)
    if not title:
        raise ValueError(f"{lang}/{slug}: no title")
    tags = tuple(t.strip() for t in _field(frontmatter, "tags").strip("[]").split(",") if t.strip())
    body = (rest[: title.start()] + rest[title.end():]).strip()
    brief: tuple[str, ...] = ()
    if found := BRIEF.match(body):
        brief = tuple(line[len("> - "):].strip() for line in found.group(1).splitlines())
        body = body[found.end():].strip()
    description = _field(frontmatter, "description")
    if lang == "fa":
        description = description.translate(PERSIAN_DIGITS)
        brief = tuple(b.translate(PERSIAN_DIGITS) for b in brief)
    return Note(slug, lang, title.group(1).strip(), description,
                _field(frontmatter, "group"), tags, body + "\n", brief)


def load(lang: str, folder: Path | None = None) -> dict[str, Note]:
    folder = folder or SOURCES[lang]
    notes = {}
    for path in sorted(folder.glob("*.md")):
        notes[path.stem] = parse(path.read_text(encoding="utf-8"), path.stem, lang)
    return notes


def topics(notes: dict[str, Note]) -> dict[str, Note]:
    """Every note except the hub, which becomes the home page instead."""
    return {slug: note for slug, note in notes.items() if slug != HUB}


def tag_values(note: Note, kind: str) -> list[str]:
    return [t.split("/", 1)[1] for t in note.tags if t.startswith(kind + "/")]
