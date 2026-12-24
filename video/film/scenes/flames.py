"""Shot 5: one flame becomes two, a bright one and a dark one with a black heart."""

import math

import numpy as np
import skia

from ..constants import CIRCLE_X, EMBER, GOLD
from ..stage import clamp, clear, ease, glow, mix, ramp, with_alpha
from .ink import nib, polygon, shining

BASE_Y, TALL, SPREAD = 800, 690, 100
APART, LEAN = 300, 190
SPLIT_START, SPLIT_SECONDS = 2.4, 4.6
SPARKS = 80
# The light inside the bright flame: size, colour, strength.
HEARTS = ((420, 0xFFC87A28, 0.26), (200, 0xFFD8B0A0, 0.36))
# The tongues of a flame, back to front: how far to the side (-1 to 1), height, half width, phase of its dance.
TONGUES = (
    (0.0, 1.00, 74, 0.0), (-0.5, 0.86, 60, 1.9), (0.55, 0.80, 60, 4.1), (-1.1, 0.66, 48, 3.2), (1.15, 0.60, 48, 5.6),
    (0.2, 0.76, 58, 2.6), (-0.75, 0.50, 42, 0.8), (0.8, 0.46, 42, 2.2), (-0.3, 0.60, 52, 5.0), (0.35, 0.50, 48, 1.2),
    (0.0, 0.36, 44, 3.8),
)
HEART = 5
STRANDS = np.linspace(-1, 1, 11)
# Heights along a tongue, closer together at its base and at its tip.
RISE = (1 - np.cos(np.linspace(0, math.pi, 56))) / 2
# Colours of the lines from the middle of a tongue to its edge, and of its body from the base to the tip. The dark flame
# is ember red in the tongues behind, and black in those from HEART on.
Shades = tuple[tuple[int, int, int], ...]
BRIGHT_LINES: Shades = ((255, 238, 208), (250, 204, 128), (240, 172, 72))
DARK_LINES: Shades = ((120, 20, 10), (172, 38, 18), (255, 98, 44))
BRIGHT_BODY: Shades = ((196, 104, 40), (188, 92, 20), (84, 28, 6))
EMBER_BODY: Shades = ((52, 6, 4), (108, 20, 8), (54, 8, 4))
BLACK_BODY: Shades = ((10, 1, 2), (3, 0, 1), (14, 2, 2))


def blend(one: Shades, other: Shades, x: float) -> list[int]:
    """The colours of one flame on its way to becoming the other."""
    return [skia.Color(*(round(mix(a, b, x)) for a, b in zip(p, q, strict=True))) for p, q in zip(one, other, strict=True)]


def tongue(t: float, side: int, split: float, shape: tuple[float, float, float, float]) -> tuple[np.ndarray, np.ndarray]:
    """The middle line of one tongue of fire and half its width, from the base up. Waves run up along it."""
    aside, height, half, phase = shape
    phase += side * 1.1 * split
    tall = height * (1 + 0.07 * math.sin(t * 2.3 + phase * 3) + 0.05 * math.sin(t * 3.9 + phase))
    up = RISE * tall
    # The flame parts from its tips down to its base.
    apart = np.clip(split * 2 - (1 - np.clip(up, 0, 1)), 0, 1)
    apart = apart * apart * (3 - 2 * apart)
    x = CIRCLE_X + side * (APART * apart + LEAN * split * up ** 1.6)
    x = x + aside * SPREAD * (np.sin(np.pi * np.minimum(up, 1) ** 0.62) + 0.55 * up * RISE ** 2)
    x = x + 50 * up ** 0.9 * np.sin(6.2 * up - 3.1 * t + phase * 0.5) + 16 * RISE * np.sin(11 * up - 5.2 * t + phase * 2)
    width = half * 2.0 * RISE ** 0.6 * (1 - RISE) ** 0.95 * (1 + 0.12 * np.sin(8 * up - 4.4 * t + phase))
    return np.stack([x, BASE_Y - up * TALL], 1), width


def flame(canvas: skia.Canvas, t: float, side: int, split: float, birth: float) -> None:
    """One flame, engraved in lines that rise along its tongues. The right one (`side` 1) darkens as they part."""
    evil = ease(split * 1.5 - 0.3) if side > 0 else 0
    lines = blend(BRIGHT_LINES, DARK_LINES, evil)
    canvas.save()
    canvas.translate(CIRCLE_X, BASE_Y)
    canvas.scale(birth, birth)
    canvas.translate(-CIRCLE_X, -BASE_Y)
    for i, shape in enumerate(TONGUES):
        middle, width = tongue(t, side, split, shape)
        body = blend(BRIGHT_BODY, BLACK_BODY if i >= HEART else EMBER_BODY, evil)
        fade = skia.GradientShader.MakeLinear([(0, BASE_Y), (0, BASE_Y - TALL * shape[1])], body, [0, 0.4, 1])
        sideways = np.outer(width, (1, 0))
        edge = np.vstack([middle - sideways, (middle + sideways)[::-1]])
        canvas.drawPath(polygon(edge), skia.Paint(Shader=fade, AntiAlias=True, Alphaf=birth * mix(0.55, 0.92, evil)))
        for strand in STRANDS:
            rim = abs(strand)
            color = lines[0] if rim < 0.3 else lines[1] if rim < 0.9 else lines[2]
            # Lines near the middle of a tongue end lower, so its tip stays fine.
            end = len(RISE) if rim > 0.9 else round(len(RISE) * (0.94 - 0.34 * abs(math.sin(strand * 9 + shape[3]))))
            line = (middle + np.outer(strand * width, (1, 0)))[:end]
            canvas.drawPath(polygon(line, closed=False), nib(2.2 if rim > 0.9 else 1.1, alpha=birth * (1 if rim > 0.9 else 0.7), color=color))
    canvas.restore()


def sparks(canvas: skia.Canvas, t: float, split: float, birth: float) -> None:
    """Small embers that rise from the flames and go out."""
    for i in range(SPARKS):
        life = (t * (0.14 + 0.05 * math.sin(i * 3.1)) + i * 0.618) % 1
        side = -1 if i % 2 else 1
        drift = 120 * math.sin(i * 5.3) + 30 * math.sin(t * 1.3 + i)
        x = CIRCLE_X + side * (APART + LEAN * life) * split + drift * (0.4 + life)
        color = EMBER if side > 0 and split > 0.5 else GOLD
        canvas.drawCircle(x, BASE_Y - 60 - 840 * life, 1.1 + 1.6 * (math.sin(i * 1.9) ** 2), skia.Paint(
            Color=with_alpha(color, birth * math.sin(math.pi * life) ** 1.5), AntiAlias=True))


def twin_flames(canvas: skia.Canvas, t: float, seconds: float) -> None:
    """One tall flame parts into a bright one and a dark one, and they lean away from each other."""
    clear(canvas)
    split, birth = ramp(t, SPLIT_START, SPLIT_SECONDS), ramp(t, 0, 2.2)
    flicker = 1 + 0.06 * math.sin(t * 5.1) + 0.04 * math.sin(t * 7.7)
    place = APART * ease(split * 2 - 0.75) + LEAN * split * 0.15

    def scene(c: skia.Canvas) -> None:
        glow(c, CIRCLE_X - place, 560, 800, 0xFFC07A28, 0.34 * birth * flicker)
        glow(c, CIRCLE_X + place, 560, 640, 0xFFB02A14, 0.30 * birth * clamp(split * 1.5) * flicker)
        if split > 0:
            flame(c, t, 1, split, birth)
        flame(c, t, -1, split, birth)
        for size, color, alpha in HEARTS:
            glow(c, CIRCLE_X - place, BASE_Y - 190 * birth, size * birth + 1, color, alpha * birth * flicker)
        sparks(c, t, split, birth)

    shining(canvas, scene, 0.5)
