"""Every number and path the film shares."""

import os
from pathlib import Path

VIDEO = Path(__file__).resolve().parent.parent
BUILD = VIDEO / "build"
LANGUAGE = os.environ.get("FILM_LANGUAGE", "en")  # en or fa
OUT = BUILD / LANGUAGE  # what is made for one language
VOICE = VIDEO / "voice" / LANGUAGE  # recordings 02.* to 19.*; when the folder is there, the film is narrated
ASSETS = BUILD / "assets"
CLIPS = OUT / "clips"
STILLS = OUT / "stills"
SOLID = BUILD / "solid"
MASKS = VIDEO / "masks"
SHOTS_FILE = VIDEO / "shots.json"
WORDS_FILE = VIDEO / f"words.{LANGUAGE}.json"
ASSETS_FILE = VIDEO / "assets.json"
MODELS = VIDEO / "models"  # 3D models that cannot be fetched without a login
SILENT_FILM = OUT / "silent.mp4"
SOUNDTRACK = BUILD / "soundtrack.wav"
NARRATED = OUT / "narrated.wav"
SUBTITLES = OUT / "subtitles.srt"
FILM = OUT / "makers-of-time.mp4"
CREDITS = BUILD / "credits.txt"

WIDTH, HEIGHT, FPS = 1920, 1080, 30
FILM_SECONDS = 180

# The circle that every round thing in the film shares: egg, ring, wheel, stone, sun.
CIRCLE_X, CIRCLE_Y, CIRCLE_R = 960, 500, 380

BLACK = 0xFF000000
LINE = 0xFFE9EAEC
WHITE = 0xFFFFFFFF
GREY = 0xFF70757E

FADE_SECONDS = 0.6
CAPTION_SIZE = 46
CAPTION_X, CAPTION_BOTTOM = 110, 96
CAPTION_IN, CAPTION_OUT, CAPTION_FADE = 0.9, 0.7, 0.7
