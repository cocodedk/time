"""A long row of lit years: small engraved suns, each with twelve strokes for its months."""

import math
from functools import cache

import numpy as np
import skia

from ..constants import DEEP_GOLD, EMBER, GOLD, WIDTH
from ..stage import SMOOTH, clamp, ease, glow, gold_line, mix, with_alpha

YEARS, FIRST_X, STEP = 9, 200, 190
ROW_Y, ROW_SAG = 560, 46
SUN_R, SHEET_R, SHEET_SCALE = 34, 96, 2
MONTHS = 12
CORE_R, CORE = 23, (0xFFFFF4E0, 0xFFFFE0AC, 0xFFF0AE50)
FAR_ROWS = ((432, 0.42, 21, 0.6), (362, 0.24, 37, 0.42), (322, 0.14, 63, 0.3))
SWALLOW_SECONDS = 0.55
PULL = 90
LAMP = 0xFFE09A3C
SPARKS = 14


def year_x(i: int) -> float:
    return FIRST_X + i * STEP


def row_y(x: float) -> float:
    """The row hangs a little, like lamps on a chain."""
    return ROW_Y + ROW_SAG * (1 - ((x - WIDTH / 2) / (WIDTH / 2)) ** 2)


def soft_glow(canvas: skia.Canvas, x: float, y: float, radius: float, color: int, alpha: float) -> None:
    """A light that dies away without an edge, so that neighbours melt together."""
    stops = (0, 0.12, 0.25, 0.4, 0.6, 0.8, 1)
    colors = [with_alpha(color, alpha * (1 - s) ** 3) for s in stops]
    shader = skia.GradientShader.MakeRadial((x, y), radius, colors, list(stops))
    canvas.drawCircle(x, y, radius, skia.Paint(Shader=shader, BlendMode=skia.BlendMode.kPlus))


def ray(angle: float, near: float, far: float, bend: float) -> skia.Path:
    """One flame-shaped ray."""
    c, s = math.cos(angle), math.sin(angle)

    def at(r: float, off: float) -> tuple[float, float]:
        return c * r - s * off, s * r + c * off

    path = skia.Path().moveTo(*at(near, -5))
    path.cubicTo(*at(mix(near, far, 0.4), -6 + bend), *at(mix(near, far, 0.7), bend), *at(far, 0))
    path.cubicTo(*at(mix(near, far, 0.7), 2 + bend), *at(mix(near, far, 0.4), 6 + bend), *at(near, 5))
    return path


@cache
def sun_sheet(lit: bool) -> skia.Image:
    """One year, lit in gold or left as cold ash."""
    size = SHEET_R * 2 * SHEET_SCALE
    surface = skia.Surface.MakeRasterN32Premul(size, size)
    canvas = surface.getCanvas()
    canvas.scale(SHEET_SCALE, SHEET_SCALE)
    canvas.translate(SHEET_R, SHEET_R)
    color, alpha = (GOLD, 1.0) if lit else (DEEP_GOLD, 0.3)
    for r, width in ((SUN_R * 0.76, 1.6), (SUN_R, 2.4)):
        gold_line(canvas, skia.Path.Circle(0, 0, r), width, alpha=alpha, color=color)
    for month in range(MONTHS):
        angle = month * math.tau / MONTHS
        c, s = math.cos(angle), math.sin(angle)
        gold_line(canvas, skia.Path().moveTo(c * SUN_R * 0.76, s * SUN_R * 0.76).lineTo(c * SUN_R * 0.96, s * SUN_R * 0.96),
                  1.8, alpha=alpha, color=color)
        long = month % 2 == 0
        gold_line(canvas, ray(angle, SUN_R + 5, SUN_R + (36 if long else 22), 5 if long else 0), 1.5, alpha=alpha,
                  color=color)
    if lit:
        core = skia.GradientShader.MakeRadial((0, 0), CORE_R, list(CORE), [0, 0.5, 1])
        canvas.drawCircle(0, 0, CORE_R, skia.Paint(Shader=core, AntiAlias=True))
    return surface.makeImageSnapshot().withDefaultMipmaps()


def stamp(canvas: skia.Canvas, lit: bool, x: float, y: float, scale: float, alpha: float, turn: float = 0) -> None:
    canvas.save()
    canvas.translate(x, y)
    canvas.rotate(turn)
    canvas.scale(scale, scale)
    canvas.drawImageRect(sun_sheet(lit), skia.Rect(-SHEET_R, -SHEET_R, SHEET_R, SHEET_R), SMOOTH,
                         skia.Paint(Alphaf=clamp(alpha)))
    canvas.restore()


@cache
def spark_table() -> np.ndarray:
    return np.random.default_rng(5).uniform(0, 1, (YEARS, SPARKS, 4))


def draw_year(canvas: skia.Canvas, i: int, t: float, place: tuple[float, float, float, float], gone: float) -> None:
    """Year `i` at `place` (x, y, size, how lit); `gone` is how far it has been swallowed."""
    x, y, size, lit = place
    stamp(canvas, False, x, y, size, lit * ease(gone * 1.4))
    left = lit * (1 - ease(gone))
    if left > 0:
        breath = 1 + 0.05 * math.sin(t * 2.1 + i * 1.7)
        pulled = x - PULL * gone * gone
        soft_glow(canvas, pulled, y, 330 * size * breath * mix(0.4, 1, left), LAMP, 0.5 * left)
        stamp(canvas, True, pulled, y, size * mix(0.25, 1, left), left, t * 6)
    if 0 < gone < 1:
        for reach, height, grain, late in spark_table()[i]:
            age = clamp((gone - late * 0.3) / 0.7)
            away = ease(age) * (60 + 230 * reach)
            glow(canvas, x - away, y + (height - 0.5) * 70 * (1 - age * 0.6), 3 + 6 * grain,
                 EMBER if grain > 0.6 else GOLD, math.sin(math.pi * age))


def draw_far_years(canvas: skia.Canvas, t: float, lit: float, mouth_x: float) -> None:
    """The years behind the first row, rank upon rank, out as soon as the mouth has passed."""
    for base, scale, count, strength in FAR_ROWS:
        for i in range(count):
            x = (i + 0.5) * WIDTH / count
            flicker = 0.8 + 0.2 * math.sin(i * 2.4 + count + t * 1.7)
            alive = lit * ease((x - mouth_x) / 150) * flicker
            y = base + (row_y(x) - ROW_Y) * scale
            if alive > 0:
                soft_glow(canvas, x, y, 260 * scale, LAMP, 0.7 * strength * alive)
                stamp(canvas, True, x, y, scale, strength * alive)
