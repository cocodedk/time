"""The feathered wings of the serpent of time."""

import math
from functools import cache

import numpy as np
import skia

from ..stage import ease, mix
from .ink import nib, polygon, smooth

ROOT = (150, -40)
FEATHER_FILL = 0xFF0D0805
BARBS = 22
LINE_WIDTHS = (2.2, 1.9, 1.6, 1.3)
ARM = (ROOT, (290, -86), (420, -200), (540, -318), (680, -372))
# Each row of feathers: how many, where on the arm (0 to 1), angle in degrees, length, half width.
ROWS = (
    (21, (0.99, 0.10), (-13, 97), (272, 255), (25, 26)),
    (19, (0.98, 0.08), (-6, 101), (185, 160), (20, 20)),
    (20, (0.98, 0.05), (2, 105), (108, 96), (16, 16)),
    (22, (1.00, 0.02), (10, 108), (56, 50), (12, 13)),
)


@cache
def feather(length: int, half: int) -> tuple[skia.Path, skia.Path, skia.Path]:
    """One feather along the x axis: its shape, its outline with the quill, and its fine barbs."""
    bend = 0.09 * length

    def curved(x: float, y: float) -> tuple[float, float]:
        return x * length, y * half + bend * x * x

    shape = polygon(smooth([curved(x, y) for x, y in (
        (0, -0.2), (0.2, -0.6), (0.55, -0.85), (0.86, -0.72), (0.985, -0.2), (1, 0.15), (0.93, 0.75), (0.7, 1), (0.35, 0.9),
        (0.12, 0.5), (0, 0.2))], closed=True))
    line, barbs = skia.Path(shape), skia.Path()
    line.addPath(polygon(smooth([curved(x, 0) for x in (0, 0.3, 0.6, 0.96)]), closed=False))
    for i in range(BARBS):
        x = 0.08 + 0.74 * i / BARBS
        for side in (-0.76, 0.88):
            reach = side * math.sin(math.pi * min(0.5, x * 0.85 + 0.14)) * (1 if x < 0.68 else 1 - (x - 0.68) * 1.6)
            start, middle, end = curved(x, 0), curved(x + 0.05, reach * 0.6), curved(x + 0.09, reach * 0.94)
            barbs.moveTo(*start)
            barbs.quadTo(*middle, *end)
    return shape, line, barbs


def wing(canvas: skia.Canvas, spread: float, shown: float, ink: skia.Shader) -> None:
    """The right wing. `spread` near 0 is at rest; it bends the feathers and lifts the arm a little."""
    arm = smooth(ARM, samples=30)
    canvas.save()
    canvas.rotate(-2.5 * spread, *ROOT)
    for row, (count, place, angle, length, half) in enumerate(ROWS):
        for i in range(count):
            u = i / (count - 1)
            part = ease(shown * 2.4 - 0.35 * row - (1 - u) * 0.9)
            if part <= 0:
                continue
            x, y = arm[round(mix(*place, u) * (len(arm) - 1))]
            shape, line, barbs = feather(round(mix(*length, u ** 0.8) * (0.93 + 0.07 * math.cos(i * 2.4))), round(mix(*half, u)))
            canvas.save()
            canvas.translate(x, y)
            canvas.rotate(mix(*angle, u ** 0.85) + spread * (4 - 6 * (1 - u)))
            canvas.drawPath(shape, skia.Paint(Color=FEATHER_FILL, AntiAlias=True, Alphaf=part))
            for path, width, alpha in ((line, LINE_WIDTHS[row], 0.95), (barbs, 0.8, 0.42)):
                canvas.drawPath(path, nib(width, part, alpha, ink))
            canvas.restore()
    canvas.restore()


def wings(canvas: skia.Canvas, t: float, shown: float, ink: skia.Shader) -> None:
    """Both wings, breathing slowly. The canvas origin is the middle of the egg."""
    spread = float(np.sin(t * 0.9))
    for side in (1, -1):
        canvas.save()
        canvas.scale(side, 1)
        wing(canvas, spread, shown, ink)
        canvas.restore()
