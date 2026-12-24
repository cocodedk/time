"""The eyes of the horse of stars: where they sit, the big ones, and the many tiny ones that open last."""

import math
from functools import cache

import cv2
import numpy as np
import skia

from ..constants import GOLD, PALE_GOLD
from ..stage import ramp, with_alpha
from .ink import Points, smooth

Bare = tuple[tuple[int, int, int], ...]
AREA = (560, 1000)
BIG_EYES, BIG_APART, BIG_FROM_EDGE, HEAD_ROOM = 150, 21, 9, 30
TINY_EYES, TINY_APART, TINY_FROM_BIG, TINY_FROM_EDGE = 900, 5, 12, 3.5
# Tiny eyes open in waves: their size, how many waves, when the first starts, how long until the last, and how long one takes.
TINY_SIZE, TINY_WAVES, TINY_OPENING, TINY_SPREAD, TINY_SECONDS = 2.3, 7, 7.7, 1.0, 0.7
PUPIL = 0xFF050308


def scatter(spots: np.ndarray, free: np.ndarray, apart: int, count: int) -> np.ndarray:
    """At most `count` of the spots that lie on free ground, no two nearer than `apart`. Takes that ground."""
    chosen: list[tuple[int, int]] = []
    for x, y in spots.astype(int).tolist():
        if free[y, x] and len(chosen) < count:
            chosen.append((x, y))
            cv2.circle(free, (x, y), apart, 0, -1)
    return np.array(chosen, float)


@cache
def star_places(parts: tuple[Points, ...], head_eye: tuple[int, int], bare: Bare) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Small stars that fill the horse, thicker near its edges, and the places of its big and its tiny eyes."""
    inside = np.zeros(AREA, np.uint8)
    for part in parts:
        cv2.fillPoly(inside, [smooth(part, closed=True).astype(np.int32)], 255)
    depth = cv2.distanceTransform(inside, cv2.DIST_L2, 5)
    rng = np.random.default_rng(5)
    spots = rng.uniform((60, 10), (960, 500), (26000, 2))
    deep = depth[spots[:, 1].astype(int), spots[:, 0].astype(int)]
    dust = spots[(deep > 1) & (rng.random(len(spots)) < 0.10 + 0.55 * np.exp(-deep / 9))]
    for x, y, radius in bare:
        cv2.circle(depth, (x, y), radius, 0, -1)
    free = (depth > BIG_FROM_EDGE).astype(np.uint8)
    cv2.circle(free, head_eye, HEAD_ROOM, 0, -1)
    eyes = scatter(spots, free, BIG_APART, BIG_EYES)
    free = (depth > TINY_FROM_EDGE).astype(np.uint8)
    for x, y in (head_eye, *eyes.astype(int).tolist()):
        cv2.circle(free, (x, y), TINY_FROM_BIG, 0, -1)
    return dust, eyes, scatter(spots, free, TINY_APART, TINY_EYES)


def lids(path: skia.Path, x: float, y: float, size: float, opened: float) -> None:
    """Adds the almond shape of an open eye, `size` wide to each side."""
    lid, low = 0.62 * opened * size, 0.44 * opened * size
    path.moveTo(x - size, y + 0.05 * size)
    path.cubicTo(x - 0.5 * size, y - lid * 1.35, x + 0.45 * size, y - lid * 1.35, x + size, y)
    path.cubicTo(x + 0.5 * size, y + low * 1.2, x - 0.45 * size, y + low * 1.3, x - size, y + 0.05 * size)


def eye(canvas: skia.Canvas, x: float, y: float, size: float, opened: float, tilt: float) -> None:
    """A star that opens: two lids, a golden iris and a dark pupil with a spark in it."""
    canvas.save()
    canvas.translate(x, y)
    canvas.rotate(tilt)
    canvas.scale(size, size)
    shape = skia.Path()
    lids(shape, 0, 0, 1, opened)
    canvas.drawPath(shape, skia.Paint(Color=0xFF0B0A12, AntiAlias=True))
    canvas.save()
    canvas.clipPath(shape, doAntiAlias=True)
    iris = skia.GradientShader.MakeRadial((0, -0.04), 0.46, [0xFFFFF3CF, GOLD, 0xFF7A4A14], [0.35, 0.65, 1])
    canvas.drawCircle(0, -0.04, 0.46, skia.Paint(Shader=iris, AntiAlias=True))
    canvas.drawCircle(0, -0.04, 0.2, skia.Paint(Color=PUPIL, AntiAlias=True))
    canvas.drawCircle(-0.1, -0.16, 0.08, skia.Paint(Color=0xFFFFFFFF, AntiAlias=True))
    canvas.restore()
    canvas.drawPath(shape, skia.Paint(Color=PALE_GOLD, Style=skia.Paint.kStroke_Style, StrokeWidth=0.1, AntiAlias=True))
    canvas.restore()


def tiny_eyes(canvas: skia.Canvas, places: np.ndarray, t: float) -> None:
    """Hundreds of tiny eyes between the big ones; each wave is drawn in one go."""
    for wave in range(TINY_WAVES):
        opened = ramp(t, TINY_OPENING + TINY_SPREAD * wave / TINY_WAVES, TINY_SECONDS)
        if opened <= 0:
            return
        size = TINY_SIZE * (0.85 + 0.3 * math.sin(wave * 2.1) ** 2)
        spots, shapes = places[wave::TINY_WAVES].tolist(), skia.Path()
        for x, y in spots:
            lids(shapes, x, y, size, opened)
        middles = [skia.Point(x, y) for x, y in spots]
        canvas.drawPath(shapes, skia.Paint(Color=with_alpha(PUPIL, opened), AntiAlias=True))
        for width, color in ((0.95, GOLD), (0.4, PUPIL)):
            canvas.drawPoints(skia.Canvas.PointMode.kPoints_PointMode, middles, skia.Paint(
                Color=with_alpha(color, opened), StrokeWidth=width * size * opened, StrokeCap=skia.Paint.kRound_Cap, AntiAlias=True))
        canvas.drawPath(shapes, skia.Paint(Color=with_alpha(PALE_GOLD, opened), Style=skia.Paint.kStroke_Style,
                                           StrokeWidth=0.45, AntiAlias=True))
