"""Shot 12: a page of the Codex Borbonicus, read from day to day on the beat."""

import math
from functools import cache
from itertools import pairwise

import cv2
import skia

from ..constants import (
    ASSETS,
    CAPTION_BOTTOM,
    CAPTION_FADE,
    CAPTION_IN,
    CAPTION_OUT,
    CIRCLE_X,
    CIRCLE_Y,
    HEIGHT,
    WIDTH,
)
from ..stage import clamp, clear, ease, glow, mix, ramp, vignette, with_alpha

PAGE = "codex.jpg"
PAGE_PIXELS = 2600  # the small picture is enlarged once, smoothly, to the size it is seen at
BEAT = 0.5
# Lines between the squares, as parts of the page's width or height. The first seven days run along the bottom, the
# other six climb the right side, in the order in which the book counts them. The page's edge cuts through the first day,
# so that one stays dark and the light starts on the second.
ROW_LINES = (0.015, 0.137, 0.278, 0.416, 0.559, 0.696, 0.834, 0.988)
ROW_TOP, ROW_BOTTOM = 0.655, 0.978
CLIMB_LINES = (0.651, 0.546, 0.439, 0.334, 0.223, 0.115, 0.008)
CLIMB_LEFT, CLIMB_RIGHT = 0.619, 0.988
FIRST_DAY, *ROW = (skia.Rect(a, ROW_TOP, b, ROW_BOTTOM) for a, b in pairwise(ROW_LINES))
DAYS = (*ROW, *(skia.Rect(CLIMB_LEFT, b, CLIMB_RIGHT, a) for a, b in pairwise(CLIMB_LINES)))
GODS = (skia.Rect(0.022, 0.012, 0.345, 0.535), skia.Rect(0.330, 0.012, 0.614, 0.535))
WHOLE_PAGE = skia.Rect(0.018, 0.008, 0.986, 0.982)

DIM, WARM = (0.17, 0.135, 0.115), (1.0, 0.90, 0.72)
REMEMBERED, FADE_AWAY = 0.26, 0.35
BLACK_OUT = (0.0, 0.0, 0.0)
CLOSE, WIDE = 1.30, 1.02  # the page's width in screen widths
STEP_SECONDS, DRAW_BACK_SECONDS = 0.34, 1.7
CENTRE_PULL = 0.48  # how far the camera follows the light sideways; less than 1 keeps it calm
WIDE_FOCUS = (0.5, 0.302)  # low enough to keep the page number and the page's upper edge out of sight
CLOSE_TOP, CLOSE_BOTTOM = 0.205, 0.815
CAPTION_SHADE, CAPTION_MIDDLE, CAPTION_SHADE_RADIUS = 0.88, 400, 820
SHADE_STAYS = 0.25  # the caption is nearly gone before its shade starts to leave
OPEN_LIGHT, LAST_LIGHT, GATHER_SECONDS = 1150, 830, 1.1  # at the end the light gathers where the Sun Stone will stand


@cache
def large_page() -> skia.Image:
    small = cv2.imread(str(ASSETS / PAGE))
    size = (PAGE_PIXELS, round(PAGE_PIXELS * small.shape[0] / small.shape[1]))
    page = cv2.resize(small, size, interpolation=cv2.INTER_CUBIC if size[0] > small.shape[1] else cv2.INTER_AREA)
    return skia.Image.fromarray(cv2.cvtColor(page, cv2.COLOR_BGR2RGBA), colorType=skia.kRGBA_8888_ColorType)


def patch(canvas: skia.Canvas, page: skia.Image, part: skia.Rect, soft: float, light: tuple[float, ...],
          alpha: float = 1) -> None:
    """Part of the page under its own light, with soft edges."""
    w, h = page.width(), page.height()
    shader = page.makeShader(skia.TileMode.kClamp, skia.TileMode.kClamp, skia.SamplingOptions(skia.FilterMode.kLinear))
    tint = skia.Color4f(*light, 1).toColor()
    canvas.drawRect(skia.Rect(part.left() * w, part.top() * h, part.right() * w, part.bottom() * h), skia.Paint(
        Shader=shader, Alphaf=clamp(alpha), ColorFilter=skia.ColorFilters.Blend(tint, skia.BlendMode.kModulate),
        MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, soft * w)))


def close_focus(day: int) -> tuple[float, float]:
    square = DAYS[day]
    return mix(0.5, square.centerX(), CENTRE_PULL), max(CLOSE_TOP, min(CLOSE_BOTTOM, square.centerY()))


def caption_shade(canvas: skia.Canvas, shown: float) -> None:
    """Darkness in the lower left corner, so that no drawing or handwriting runs through the caption."""
    dark = with_alpha(0, CAPTION_SHADE * shown)
    canvas.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(
        (CAPTION_MIDDLE, HEIGHT - CAPTION_BOTTOM), CAPTION_SHADE_RADIUS, [dark, dark, 0], [0, 0.4, 1])))


def codex(canvas: skia.Canvas, t: float, seconds: float) -> None:
    """Every beat lights the next day; after the thirteenth day the camera draws back to the two great gods."""
    clear(canvas)
    page, counted = large_page(), len(DAYS) * BEAT
    now = min(math.floor(t / BEAT), len(DAYS) - 1)
    step = ease((t - now * BEAT) / STEP_SECONDS)
    before, after = close_focus(max(now - 1, 0)), close_focus(now)
    back = ramp(t, counted, DRAW_BACK_SECONDS)
    x, y = (mix(mix(a, b, step), wide, back) for a, b, wide in zip(before, after, WIDE_FOCUS, strict=True))
    zoom = mix(CLOSE, mix(WIDE, WIDE * 1.03, ramp(t, counted, seconds - counted)), back) * WIDTH / page.width()

    canvas.save()
    canvas.translate(CIRCLE_X, mix(CIRCLE_Y - 40, HEIGHT / 2, back))
    canvas.scale(zoom, zoom)
    canvas.translate(-x * page.width(), -y * page.height())
    patch(canvas, page, WHOLE_PAGE, 0.006, DIM)
    patch(canvas, page, FIRST_DAY, 0.004, BLACK_OUT)
    row_kept = REMEMBERED * (1 - ramp(t, len(ROW) * BEAT, STEP_SECONDS))
    for i, square in enumerate(DAYS[: now + 1]):
        age, kept = t - (i + 1) * BEAT, row_kept if i < len(ROW) else REMEMBERED
        patch(canvas, page, square, 0.0035, WARM, mix(1, kept, clamp(age / FADE_AWAY)))
    for i, god in enumerate(GODS):
        patch(canvas, page, god, 0.014, WARM, ramp(t, counted + (i + 1) * BEAT, 0.35))
    canvas.restore()
    glow(canvas, CIRCLE_X, CIRCLE_Y, 760, alpha=0.05 + 0.08 * math.exp(-(t % BEAT) * 6) * (t < counted + 3 * BEAT))
    caption_shade(canvas, ramp(t, CAPTION_IN, CAPTION_FADE) - ramp(t, seconds - CAPTION_OUT - SHADE_STAYS, CAPTION_FADE))
    gather = ramp(t, seconds - GATHER_SECONDS, GATHER_SECONDS)
    vignette(canvas, mix(0.8, 1, gather), CIRCLE_X, CIRCLE_Y, mix(OPEN_LIGHT, LAST_LIGHT, gather))
