"""Shot 20: the site's address, then who made the pictures and the sounds."""

import json
from functools import cache

import skia

from ..constants import ASSETS_FILE, CIRCLE_X, CIRCLE_Y, GOLD, WIDTH
from ..stage import clear, font, glow, ramp, stars, text, with_alpha

ADDRESS = "time.cocode.dk"
ADDRESS_SIZE = 128
ADDRESS_IN, ADDRESS_OUT = 0.5, 3.9
PAGE_IN, PAGE_OUT = 4.7, 9.2
FADE = 0.8
STARLIGHT = 0.4

HEADINGS = {"picture": "Pictures", "sound": "Sound"}
COLUMNS = {"picture": (130, 950), "sound": (1160, 630)}
HEADING_SIZE = 46
LINE_SIZE = 27
LONGEST_STEP = 52
PAGE_MIDDLE, PAGE_ROOM = 540, 860
HEADING_ROOM = 86


@cache
def credit_lines(kind: str) -> tuple[tuple[str, str], ...]:
    """Title, and author with licence, of every item of this kind that the film uses."""
    rows = []
    for item in json.loads(ASSETS_FILE.read_text(encoding="utf-8")):
        if item["kind"] == kind:
            rows.append((item["title"], f"{item['author']}, {item['license']}"))
    return tuple(rows)


def column(canvas: skia.Canvas, kind: str, top: float, step: float, alpha: float) -> None:
    """A heading over a fine gold rule, then one line an item: title on the left, author and licence on the right."""
    x, width = COLUMNS[kind]
    text(canvas, HEADINGS[kind], x, top, HEADING_SIZE, alpha, centered=False, italic=True, color=GOLD)
    rule = skia.GradientShader.MakeLinear([(x, 0), (x + width, 0)], [with_alpha(GOLD, 0.8 * alpha), 0x00E8B95A])
    canvas.drawRect(skia.Rect.MakeXYWH(x, top + 20, width, 1.5), skia.Paint(Shader=rule))
    for i, (title, maker) in enumerate(credit_lines(kind)):
        y = top + HEADING_ROOM + i * step
        text(canvas, title, x, y, LINE_SIZE, alpha, centered=False)
        right = x + width - font(LINE_SIZE, italic=True).measureText(maker)
        text(canvas, maker, right, y, LINE_SIZE, alpha * 0.75, centered=False, italic=True)


def credits(canvas: skia.Canvas, t: float, seconds: float) -> None:
    """The address, one calm page of credits, and a last second of darkness."""
    clear(canvas)
    stars(canvas, t, STARLIGHT * (1 - ramp(t, PAGE_OUT, FADE)))
    address = ramp(t, ADDRESS_IN, FADE) * (1 - ramp(t, ADDRESS_OUT, FADE))
    glow(canvas, CIRCLE_X, CIRCLE_Y, WIDTH * 0.4, alpha=0.12 * address)
    text(canvas, ADDRESS, CIRCLE_X, CIRCLE_Y + 40, ADDRESS_SIZE, address)
    page = ramp(t, PAGE_IN, FADE) * (1 - ramp(t, PAGE_OUT, FADE))
    if page > 0:
        longest = max(len(credit_lines(kind)) for kind in HEADINGS)
        step = min(LONGEST_STEP, (PAGE_ROOM - HEADING_ROOM) / longest)
        top = PAGE_MIDDLE - (HEADING_ROOM + (longest - 1) * step) / 2
        for kind in HEADINGS:
            column(canvas, kind, top, step, page)
