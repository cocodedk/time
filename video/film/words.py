"""Every word of the film in the chosen language: the question, the title, and each shot's name and text."""

import json

from .constants import WORDS_FILE

WORDS = json.loads(WORDS_FILE.read_text(encoding="utf-8"))
