"""The list of shots and where each one starts."""

import json
from dataclasses import dataclass

from .constants import SHOTS_FILE


@dataclass(frozen=True)
class Shot:
    id: int
    start: float
    seconds: float
    scene: str
    caption: str
    fade_in: bool = True
    fade_out: bool = True
    caption_until: float | None = None


def load_shots() -> list[Shot]:
    shots, start = [], 0
    for row in json.loads(SHOTS_FILE.read_text(encoding="utf-8")):
        shots.append(Shot(start=start, **row))
        start += row["seconds"]
    return shots
