"""Names, paths and fixed strings the site build uses, defined once."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE_URL = "https://time.cocode.dk"
DOMAIN = "time.cocode.dk"
REPO = "cocodedk/time"
REPO_URL = f"https://github.com/{REPO}"
OUT_DIR = ROOT / "_site"
ASSETS_DIR = ROOT / "site"
LABELS_FA = Path(__file__).parent / "labels-fa.json"
IMAGES = Path(__file__).parent / "images.json"

LANGS = ("en", "fa")
SOURCES = {"en": ROOT / "vault", "fa": ROOT / "vault-fa"}
PREFIX = {"en": "", "fa": "/fa"}
DIRECTION = {"en": "ltr", "fa": "rtl"}
OG_LOCALE = {"en": "en_US", "fa": "fa_IR"}
LANG_NAME = {"en": "English", "fa": "فارسی"}

HUB = "MEMORY"
OVERVIEWS = "Overviews"
OVERVIEW_ORDER = ("timeline", "calendar-comparison", "index-by-era", "index-by-culture")
GROUP_ORDER = (
    "Calendars of the world",
    "Calendar mechanics: weeks, eras, names",
    "What calendars are for",
    "Sky & natural cycles",
    "Prehistory & archaeoastronomy",
    "Timekeeping devices",
    "Standard & global time",
    "Philosophy & science of time",
    "Perception of time",
    "Spirituality, myth & sacred time",
)

SECTION_DEBATES = {"en": "Controversies and debates", "fa": "اختلاف‌ها و بحث‌ها"}
SECTION_SOURCES = {"en": "Sources", "fa": "منابع"}
UNVERIFIED = {"en": "(unverified)", "fa": "(تأییدنشده)"}
LIST_SEP = {"en": ", ", "fa": "، "}

ACCENT = "#1d4f7a"
ON_ACCENT = "#ffffff"
BRAND_CSS = "https://brand.cocode.dk/v1.css"
BRAND_JS = "https://brand.cocode.dk/v1.js"
COMPANY_URL = "https://cocode.dk"
# Note pictures: saved as WebP at most this wide, fetched with a generic client name.
IMG_DIR = ASSETS_DIR / "img"
IMG_WIDTH = 1200
IMG_QUALITY = 80
IMG_USER_AGENT = "static-site-image-fetch/1.0"
IMG_PAUSE_SECONDS = 2  # between downloads: Commons answers fast clients with HTTP 429
OG_IMAGE = f"{SITE_URL}/og.png"
OG_WIDTH = 1200
OG_HEIGHT = 630
