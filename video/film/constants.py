"""Every number and path the film shares."""

from pathlib import Path

VIDEO = Path(__file__).resolve().parent.parent
BUILD = VIDEO / "build"
ASSETS = BUILD / "assets"
CLIPS = BUILD / "clips"
STILLS = BUILD / "stills"
MASKS = VIDEO / "masks"
SHOTS_FILE = VIDEO / "shots.json"
ASSETS_FILE = VIDEO / "assets.json"
SILENT_FILM = BUILD / "silent.mp4"
SOUNDTRACK = BUILD / "soundtrack.wav"
FILM = BUILD / "makers-of-time.mp4"
CREDITS = BUILD / "credits.txt"

WIDTH, HEIGHT, FPS = 1920, 1080, 30
FILM_SECONDS = 180

# The circle that every round thing in the film shares: egg, ring, wheel, stone, sun.
CIRCLE_X, CIRCLE_Y, CIRCLE_R = 960, 500, 380

BLACK = 0xFF07060A
GOLD = 0xFFE8B95A
PALE_GOLD = 0xFFFFE9B8
DEEP_GOLD = 0xFF8A5A1E
NIGHT_BLUE = 0xFF16203A
EMBER = 0xFFC2451E

FADE_SECONDS = 0.6
CAPTION_SIZE = 46
CAPTION_X, CAPTION_BOTTOM = 110, 96
CAPTION_WIDTH = 1040
CAPTION_IN, CAPTION_OUT, CAPTION_FADE = 0.9, 0.7, 0.7
