"""The list of shots and where each one starts."""

import json
from dataclasses import dataclass

from .constants import CAPTION_OUT, SHOTS_FILE
from .words import WORDS


@dataclass(frozen=True)
class Shot:
    id: int
    start: float
    seconds: float
    scene: str
    name: str = ""
    text: str = ""
    fade_in: bool = True
    fade_out: bool = True
    caption_until: float | None = None

    @property
    def words_gone(self) -> float:
        """When its words have left the picture, in seconds from its start."""
        return self.caption_until or self.seconds - CAPTION_OUT


def load_shots() -> list[Shot]:
    shots, start = [], 0
    for row in json.loads(SHOTS_FILE.read_text(encoding="utf-8")):
        shots.append(Shot(start=start, **row, **WORDS["shots"].get(str(row["id"]), {})))
        start += row["seconds"]
    return shots
