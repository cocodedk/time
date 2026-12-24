"""Shot 20: the light shrinks to a spark, the site's address, then who made the pictures and the sounds."""

import json
from functools import cache

import skia

from ..constants import ASSETS_FILE, CIRCLE_X, CIRCLE_Y, GREY, HEIGHT, WIDTH
from ..stage import clamp, clear, font, mix, ramp, text, with_alpha
from .night import flood, wheeling_stars

LIGHT_SECONDS = 1.5
SPARK_OUT = 0.9
STARLIGHT, PAGE_STARLIGHT = 0.9, 0.35
SKY_PACE = 0.2
SOFT_GREY = 0xFFB9BDC4

ADDRESS = "time.cocode.dk"
ADDRESS_SIZE = 128
ADDRESS_IN, ADDRESS_OUT = 1.15, 2.9
PAGE_IN, PAGE_OUT = 3.3, 9.7
FADE = 0.6

HEADINGS = {"picture": "Pictures", "sound": "Sound"}
HEADING_SIZE, LINE_SIZE = 50, 38
LINE_STEP, GROUP_GAP = 46, 46
COLUMN_GAP = 56
RULE_GAP = 28
# How much of the type's size stands above the baseline.
CAPITALS = 0.65


@cache
def credit_lines(kind: str) -> tuple[tuple[str, str], ...]:
    """Title, and author with licence, of every item of this kind that the film uses."""
    rows = []
    for item in json.loads(ASSETS_FILE.read_text(encoding="utf-8")):
        if item["kind"] == kind:
            rows.append((item["title"], f"{item['author']}, {item['license']}"))
    return tuple(rows)


@cache
def columns() -> tuple[float, float, float]:
    """Where headings, titles and makers begin, so that the three columns together stand in the middle."""
    rows = [row for kind in HEADINGS for row in credit_lines(kind)]
    heading = max(font(HEADING_SIZE, italic=True).measureText(name) for name in HEADINGS.values()) + COLUMN_GAP
    title = max(font(LINE_SIZE).measureText(row[0]) for row in rows) + COLUMN_GAP
    maker = max(font(LINE_SIZE, italic=True).measureText(row[1]) for row in rows)
    left = (WIDTH - heading - title - maker) / 2
    return left, left + heading, left + heading + title


def page(canvas: skia.Canvas, alpha: float) -> None:
    """Every credit on one page: each heading beside its lines, with a fine grey rule between them."""
    heading_x, title_x, maker_x = columns()
    lines, capitals = sum(len(credit_lines(kind)) for kind in HEADINGS), LINE_SIZE * CAPITALS
    y = (HEIGHT + capitals - (lines - 1) * LINE_STEP - (len(HEADINGS) - 1) * GROUP_GAP) / 2
    for kind, heading in HEADINGS.items():
        rows = credit_lines(kind)
        text(canvas, heading, heading_x, y, HEADING_SIZE, alpha, centered=False, italic=True, color=SOFT_GREY)
        rule = skia.Rect.MakeXYWH(title_x - RULE_GAP, y - capitals, 1.5, (len(rows) - 1) * LINE_STEP + capitals)
        canvas.drawRect(rule, skia.Paint(Color=with_alpha(GREY, alpha), AntiAlias=True))
        for title, maker in rows:
            text(canvas, title, title_x, y, LINE_SIZE, alpha, centered=False)
            text(canvas, maker, maker_x, y, LINE_SIZE, alpha, centered=False, italic=True, color=SOFT_GREY)
            y += LINE_STEP
        y += GROUP_GAP


def credits(canvas: skia.Canvas, t: float, seconds: float) -> None:
    """The light shrinks to a spark, the address takes its place, then one calm page of credits, then darkness."""
    clear(canvas)
    reading, gone = ramp(t, ADDRESS_OUT, FADE), ramp(t, PAGE_OUT, FADE)
    wheeling_stars(canvas, t * SKY_PACE, mix(STARLIGHT, PAGE_STARLIGHT, reading) * (1 - gone))
    flood(canvas, clamp(1 - t / LIGHT_SECONDS) ** 2, 1 - ramp(t, SPARK_OUT, FADE))
    text(canvas, ADDRESS, CIRCLE_X, CIRCLE_Y + 40, ADDRESS_SIZE, (1 - reading) * ramp(t, ADDRESS_IN, FADE))
    shown = ramp(t, PAGE_IN, FADE) * (1 - gone)
    if shown > 0:
        page(canvas, shown)
