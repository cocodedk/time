"""The years of Kronos: a row of small white suns that go out as his sickle meets them."""

import math
from functools import cache

import numpy as np
import skia

from ..constants import FPS, WHITE
from ..solid.sickle_path import BETWEEN, FIRST_SWALLOWED, YEARS, swallowed
from ..stage import SMOOTH, clamp, ease, mix, with_alpha

SUN_R = 30
# The painted sun: the disc's radius and the whole sheet's half side, in pixels of the sheet.
DISC, HALF = 110, 480
LIMB, CENTRE, LIMB_THIN = (255, 224, 140), (255, 254, 251), 0.25
CORONA = (255, 250, 236)
# Two lights around the disc: (strength at the limb, how far it reaches in sun radii).
HALO, RAYS, STREAKS = (0.72, 0.16), (0.34, 0.5), 34
CELLS, CELL_DEPTH = 14, 0.02
CINDER_LIGHT, CINDER_LEFT = 0.3, 0.4
TURN = 4.0
KINDLED = 4  # a sun shows its full light long before its full size

SPARKS, SPARK_SECONDS, SPARK_FALL = 44, 0.5, 900
SPARK_SPEED, SPARK_TAIL = (120, 1000), 1.2 / FPS
SPARK_COLOR = 0xFFFFE9A8


def cloud(size: int, cell: int, seed: int) -> np.ndarray:
    """Soft noise from 0 to 1 over a square, `cell` pixels to a grain."""
    grain = np.random.default_rng(seed).integers(0, 256, (size // cell + 2, size // cell + 2), np.uint8)
    small = skia.Image.fromarray(np.repeat(grain[:, :, None], 4, axis=2).copy(), colorType=skia.kRGBA_8888_ColorType)
    big = small.resize(size, size, skia.SamplingOptions(skia.CubicResampler.CatmullRom()))
    return big.toarray(colorType=skia.kRGBA_8888_ColorType)[:, :, 0] / 255


def sheet(rgb: np.ndarray, alpha: np.ndarray) -> skia.Image:
    """An image with its colours already multiplied by alpha."""
    rgba = np.concatenate([rgb * alpha[:, :, None], alpha[:, :, None] * 255], axis=2).clip(0, 255).astype(np.uint8)
    info = skia.ImageInfo.Make(HALF * 2, HALF * 2, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)
    return skia.Image.MakeRasterCopy(skia.Pixmap(info, rgba, HALF * 8)).withDefaultMipmaps()


@cache
def surface() -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Across the sheet: distance in sun radii, angle, how solid the disc is, and how squarely it faces us."""
    y, x = (np.mgrid[0:HALF * 2, 0:HALF * 2] - HALF + 0.5) / DISC
    far = np.hypot(x, y)
    return far, np.arctan2(y, x), np.clip((1 - far) * DISC * 0.5 + 0.5, 0, 1), np.sqrt(np.clip(1 - far**2, 0, 1))


@cache
def burning() -> skia.Image:
    """A lit year: a white disc with a thin warm limb, faintly mottled, in a corona that dies away quickly."""
    far, angle, disc, facing = surface()
    mottle = 1 - CELL_DEPTH * cloud(HALF * 2, CELLS, 3) * (1 - 0.5 * facing)
    face = (np.array(LIMB) + (np.array(CENTRE) - np.array(LIMB)) * facing[:, :, None] ** LIMB_THIN) * mottle[:, :, None]
    rays = np.interp(angle, np.linspace(-math.pi, math.pi, STREAKS + 1),
                     np.append(ray := np.random.default_rng(8).uniform(0.7, 1.25, STREAKS), ray[0]))
    away = np.clip(far - 1, 0, None)
    corona = HALO[0] * np.exp(-away / HALO[1]) + RAYS[0] * np.exp(-away / (RAYS[1] * rays))
    corona *= np.clip((HALF / DISC - far) / 2, 0, 1) ** 2
    alpha = disc + (1 - disc) * corona
    return sheet(face * disc[:, :, None] + np.array(CORONA) * (1 - disc[:, :, None]), alpha)


@cache
def cinder() -> skia.Image:
    """A year that has gone out: a cold grey ball. The years still burning on its right light its edge."""
    far, angle, disc, facing = surface()
    rough = 0.6 + 0.4 * cloud(HALF * 2, CELLS, 6)
    light = CINDER_LIGHT * (0.15 + np.clip(far * np.cos(angle), 0, 1) ** 2 * (1 - 0.6 * facing)) * rough
    return sheet(np.repeat((light * 255)[:, :, None], 3, axis=2), disc)


def stamp(canvas: skia.Canvas, image: skia.Image, x: float, y: float, radius: float, alpha: float,
          turn: float = 0) -> None:
    canvas.save()
    canvas.translate(x, y)
    canvas.rotate(turn)
    canvas.scale(radius / DISC, radius / DISC)
    canvas.drawImage(image, -HALF, -HALF, SMOOTH, skia.Paint(Alphaf=clamp(alpha)))
    canvas.restore()


def draw_year(canvas: skia.Canvas, i: int, t: float, place: tuple[float, float, float, float], gone: float) -> None:
    """Year `i` at `place` (x, y, size, how lit); `gone` is how far it has gone out."""
    x, y, size, lit = place
    lamps = mix(1, CINDER_LEFT, ease(swallowed(YEARS - 1, t)))
    stamp(canvas, cinder(), x, y, SUN_R * size, lit * ease(gone * 2) * lamps)
    if lit > 0 and gone < 1:
        breath = 1 + 0.02 * math.sin(t * 2.1 + i * 1.7)
        stamp(canvas, burning(), x, y, SUN_R * size * breath * lit * (1 - gone**2), lit * KINDLED, i * 40 + t * TURN)


@cache
def spark_table() -> np.ndarray:
    return np.random.default_rng(5).uniform(0, 1, (YEARS, SPARKS, 4))


def draw_sparks(canvas: skia.Canvas, i: int, t: float, x: float, y: float) -> None:
    """The sparks that the iron strikes from year `i`: thrown on ahead of the edge, they fall and die."""
    age = t - FIRST_SWALLOWED - i * BETWEEN
    if not 0 < age < SPARK_SECONDS:
        return
    for speed, angle, height, life in spark_table()[i]:
        left = 1 - age / (SPARK_SECONDS * mix(0.4, 1, life))
        if left <= 0:
            continue
        fast, up = mix(*SPARK_SPEED, speed * speed), (angle - 0.5) * 2.4
        points = [(x + math.cos(up) * fast * s, y + (height - 0.5) * SUN_R + math.sin(up) * fast * s
                   + SPARK_FALL * s * s / 2) for s in (max(0, age - SPARK_TAIL), age)]
        paint = skia.Paint(Color=with_alpha(WHITE if left > 0.6 else SPARK_COLOR, left), AntiAlias=True,
                           StrokeWidth=0.7 + 1.3 * life, StrokeCap=skia.Paint.kRound_Cap)
        canvas.drawLine(*points[0], *points[1], paint)
