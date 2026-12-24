"""Lightning for shot 15: crooked channels that branch, white hot in blue air."""

import math
from functools import cache

import numpy as np
import skia

from ..constants import WHITE
from ..stage import with_alpha

SPLITS, JAGGED = 7, 0.12  # how often a bolt is broken, and how far each break jumps, in parts of its length
BRANCH_CHANCE, BRANCH_REACH = 0.08, 0.36
BRANCH_THICKNESS = 0.42  # against the main channel
AIR_BLUE = 0xFF6F9BFF
# From the wide glow to the core: width, blur, colour and strength.
STROKES = ((60, 34, AIR_BLUE, 0.22), (13, 7, AIR_BLUE, 0.70), (2.8, 0.7, WHITE, 1))


def crooked(rng: np.random.Generator, start: np.ndarray, end: np.ndarray, splits: int) -> np.ndarray:
    """A line broken in the middle again and again, as lightning finds its way."""
    points = np.array([start, end])
    for _ in range(splits):
        step = np.diff(points, axis=0)
        across = step[:, ::-1] * (1, -1) * rng.normal(0, JAGGED, (len(step), 1))
        middle = points[:-1] + step * rng.uniform(0.35, 0.65, (len(step), 1)) + across
        points = np.insert(points, np.arange(1, len(points)), middle, axis=0)
    return points


@cache
def bolt(seed: int, start: tuple[float, float], end: tuple[float, float], width: int) -> tuple[skia.Path, skia.Path]:
    """The main channel and its thin branches. The ends are in parts of the picture's width, the paths in its pixels."""
    rng = np.random.default_rng(seed)
    channel = crooked(rng, np.array(start) * width, np.array(end) * width, SPLITS)
    main, branches = skia.Path(), skia.Path()
    main.addPoly([skia.Point(*p) for p in channel], False)
    along = channel[-1] - channel[0]
    for i in np.flatnonzero(rng.random(len(channel) - 1) < BRANCH_CHANCE):
        turn = rng.choice((-1, 1)) * rng.uniform(0.55, 0.95)
        aside = np.array((along[0] * math.cos(turn) - along[1] * math.sin(turn),
                          along[0] * math.sin(turn) + along[1] * math.cos(turn)))
        tip = channel[i] + aside * BRANCH_REACH * rng.uniform(0.3, 1) * (1 - i / len(channel))
        branches.addPoly([skia.Point(*p) for p in crooked(rng, channel[i], tip, SPLITS - 2)], False)
    return main, branches


def draw_bolt(canvas: skia.Canvas, paths: tuple[skia.Path, skia.Path], thick: float, power: float) -> None:
    """A white-hot core in blue air."""
    for path, size in zip(paths, (thick, thick * BRANCH_THICKNESS), strict=True):
        for width, blur, colour, strength in STROKES:
            canvas.drawPath(path, skia.Paint(
                Style=skia.Paint.kStroke_Style, StrokeWidth=width * size, AntiAlias=True, BlendMode=skia.BlendMode.kPlus,
                Color=with_alpha(colour, strength * power), StrokeJoin=skia.Paint.kRound_Join,
                StrokeCap=skia.Paint.kRound_Cap, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur)))
