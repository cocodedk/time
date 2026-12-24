"""The wheeling night sky of shots 18 and 19, and the light that ends 19 and begins 20."""

import math
from functools import cache

import numpy as np
import skia

from ..constants import CIRCLE_R, CIRCLE_X, CIRCLE_Y, GOLD, HEIGHT, PALE_GOLD, WIDTH
from ..stage import mix, with_alpha

STAR_COUNT, STAR_SEED = 640, 19
WHEEL_DEGREES = 6
SKY_RADIUS = math.hypot(max(CIRCLE_X, WIDTH - CIRCLE_X), max(CIRCLE_Y, HEIGHT - CIRCLE_Y)) + 10
TWINKLE = 0.22
TRAIL_ALPHA = 0.5

# The light, from its middle out: its colours, and where they stand when it fills the frame. Its solid part, up to
# FLOOD_SOLID, then reaches past the screen's corners.
FLOOD_COLORS = (0xFFFFFCF0, 0xFFFFF0CC, 0xFFF6CE80)
FLOOD_CREAM, FLOOD_SOLID = 0.3, 0.7
FLOOD_SMALL, FLOOD_FULL = CIRCLE_R * 2, SKY_RADIUS / FLOOD_SOLID


@cache
def polar_stars() -> tuple[tuple[float, float, float, float], ...]:
    """Distance from the pole, angle, size and twinkle phase of each star."""
    rng = np.random.default_rng(STAR_SEED)
    return tuple(zip(SKY_RADIUS * np.sqrt(rng.uniform(0, 1, STAR_COUNT)), rng.uniform(0, 360, STAR_COUNT),
                     np.minimum(0.7 + rng.pareto(3, STAR_COUNT), 3.2), rng.uniform(0, math.tau, STAR_COUNT),
                     strict=True))


def wheeling_stars(canvas: skia.Canvas, t: float, alpha: float = 1, trail: float = 0) -> None:
    """Stars turning clockwise around the shared circle's middle, each drawing `trail` degrees of light behind it."""
    if alpha <= 0:
        return
    for distance, start, size, phase in polar_stars():
        angle = start + t * WHEEL_DEGREES
        shine = alpha * (0.75 + TWINKLE * math.sin(phase + t * 1.3))
        x = CIRCLE_X + distance * math.cos(math.radians(angle))
        y = CIRCLE_Y + distance * math.sin(math.radians(angle))
        canvas.drawCircle(x, y, size, skia.Paint(Color=with_alpha(PALE_GOLD, shine), AntiAlias=True))
        if trail > 0:
            box = skia.Rect(CIRCLE_X - distance, CIRCLE_Y - distance, CIRCLE_X + distance, CIRCLE_Y + distance)
            canvas.drawArc(box, angle - trail, trail, False, skia.Paint(
                Color=with_alpha(PALE_GOLD, shine * TRAIL_ALPHA), StrokeWidth=size, AntiAlias=True,
                Style=skia.Paint.kStroke_Style))


def golden(color: int, amount: float) -> int:
    """The colour mixed with gold, so that a light growing weaker turns warm and not grey."""
    return int.from_bytes(round(mix(a, b, amount)) for a, b in zip(color.to_bytes(4), GOLD.to_bytes(4), strict=True))


def flood(canvas: skia.Canvas, size: float, alpha: float) -> None:
    """The light of the opened egg around the shared circle's middle: a soft glow at `size` 0, the whole frame at 1."""
    if alpha <= 0:
        return
    radius, stops = mix(FLOOD_SMALL, FLOOD_FULL, size), (0, FLOOD_CREAM * size, FLOOD_SOLID * size, 1)
    colors = [*(golden(color, 1 - size) for color in FLOOD_COLORS), with_alpha(GOLD, 0)]
    light = skia.GradientShader.MakeRadial((CIRCLE_X, CIRCLE_Y), radius, colors, stops)
    canvas.drawPaint(skia.Paint(Shader=light, Alphaf=alpha))
