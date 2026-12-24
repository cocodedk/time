"""Shot 12: a page of the Codex Borbonicus, read from day to day on the beat."""

import math
from functools import cache
from itertools import pairwise

import cv2
import numpy as np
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
from ..stage import clamp, clear, ease, mix, ramp, vignette, with_alpha

PAGE = "codex.jpg"
PAGE_PIXELS = 2600  # the small picture is enlarged once, smoothly, to the size it is seen at
# The scan is yellow. The paper's own colour is measured in tiles, and every channel is scaled until that paper is light.
PAPER_TILE, PAPER_PERCENTILE, PAPER_SPREAD = 50, 80, 1.2
CLEAN_PAPER = (247, 244, 236)
DARK_CAST = 0.45  # black ink is less yellow than the paper: that much of the correction reaches it
VIVID, DEEP = 1.45, 1.12  # stronger paint, and a little more weight in the dark lines
# A light and weak colour is a stain on the paper, and is calmed instead: where paint begins and is certain, in colour
# strength and in darkness.
STAIN, PAINT_COLOUR, PAINT_DARK = 0.30, (0.22, 0.42), (0.10, 0.28)
CRISP, CRISP_RADIUS, CRISP_REACH = 1.6, 2.6, 5  # sharpening after the enlargement, kept free of halos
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

DIM, LIT, UNLIT = 0.13, 0.96, 0.0
REMEMBERED, FADE_AWAY = 0.26, 0.35
CLOSE, WIDE = 1.30, 1.02  # the page's width in screen widths
STEP_SECONDS, DRAW_BACK_SECONDS = 0.34, 1.7
CENTRE_PULL = 0.48  # how far the camera follows the light sideways; less than 1 keeps it calm
WIDE_FOCUS = (0.5, 0.302)  # low enough to keep the page number and the page's upper edge out of sight
CLOSE_TOP, CLOSE_BOTTOM = 0.205, 0.815
CAPTION_SHADE, CAPTION_MIDDLE, CAPTION_SHADE_RADIUS = 0.90, 370, 720
SHADE_STAYS = 0.25  # the caption is nearly gone before its shade starts to leave
OPEN_LIGHT, LAST_LIGHT, GATHER_SECONDS = 1150, 830, 1.1  # at the end the light gathers where the Sun Stone will stand


def part_of(x: np.ndarray, span: tuple[float, float]) -> np.ndarray:
    """0 before the span, 1 after it."""
    return np.clip((x - span[0]) / (span[1] - span[0]), 0, 1)


def clean(page: np.ndarray) -> np.ndarray:
    """The page as under white light: light paper, clear paints. Works on RGB from 0 to 1."""
    rows, columns = (n // PAPER_TILE for n in page.shape[:2])
    tiles = page[: rows * PAPER_TILE, : columns * PAPER_TILE].reshape(rows, PAPER_TILE, columns, PAPER_TILE, 3)
    paper = np.percentile(tiles, PAPER_PERCENTILE, axis=(1, 3)).astype(np.float32)
    paper = cv2.GaussianBlur(cv2.medianBlur(paper, 5), (0, 0), PAPER_SPREAD)
    paper = cv2.resize(paper, page.shape[1::-1], interpolation=cv2.INTER_CUBIC)
    white = np.array(CLEAN_PAPER, np.float32) / 255
    cast = paper / paper.max(axis=2, keepdims=True)
    reach = DARK_CAST + (1 - DARK_CAST) * page.max(axis=2, keepdims=True)
    page = np.clip(page / paper.max(axis=2, keepdims=True) / cast**reach, 0, 1) ** DEEP * white
    grey = page.mean(axis=2, keepdims=True)
    light = page.max(axis=2, keepdims=True)
    painted = np.maximum(part_of(light - page.min(axis=2, keepdims=True), PAINT_COLOUR), part_of(1 - light, PAINT_DARK))
    return np.clip(grey + (page - grey) * (STAIN + (VIVID - STAIN) * painted), 0, 1)


@cache
def large_page() -> skia.Image:
    small = clean(cv2.cvtColor(cv2.imread(str(ASSETS / PAGE)), cv2.COLOR_BGR2RGB).astype(np.float32) / 255)
    size = (PAGE_PIXELS, round(PAGE_PIXELS * small.shape[0] / small.shape[1]))
    page = cv2.resize(small, size, interpolation=cv2.INTER_CUBIC)
    near = np.ones((CRISP_REACH, CRISP_REACH), np.uint8)
    sharp = page + CRISP * (page - cv2.GaussianBlur(page, (0, 0), CRISP_RADIUS))
    page = np.clip(sharp, cv2.erode(page, near), cv2.dilate(page, near))
    rgba = cv2.cvtColor((np.clip(page, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2RGBA)
    return skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType)


def patch(canvas: skia.Canvas, page: skia.Image, part: skia.Rect, soft: float, light: float,
          alpha: float = 1) -> None:
    """Part of the page under its own light, with soft edges."""
    w, h = page.width(), page.height()
    shader = page.makeShader(skia.TileMode.kClamp, skia.TileMode.kClamp, skia.SamplingOptions(skia.FilterMode.kLinear))
    tint = skia.Color4f(light, light, light, 1).toColor()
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
    patch(canvas, page, FIRST_DAY, 0.004, UNLIT)
    row_kept = REMEMBERED * (1 - ramp(t, len(ROW) * BEAT, STEP_SECONDS))
    for i, square in enumerate(DAYS[: now + 1]):
        age, kept = t - (i + 1) * BEAT, row_kept if i < len(ROW) else REMEMBERED
        patch(canvas, page, square, 0.0035, LIT, mix(1, kept, clamp(age / FADE_AWAY)))
    for i, god in enumerate(GODS):
        patch(canvas, page, god, 0.014, LIT, ramp(t, counted + (i + 1) * BEAT, 0.35))
    canvas.restore()
    caption_shade(canvas, ramp(t, CAPTION_IN, CAPTION_FADE) - ramp(t, seconds - CAPTION_OUT - SHADE_STAYS, CAPTION_FADE))
    gather = ramp(t, seconds - GATHER_SECONDS, GATHER_SECONDS)
    vignette(canvas, mix(0.8, 1, gather), CIRCLE_X, CIRCLE_Y, mix(OPEN_LIGHT, LAST_LIGHT, gather))
