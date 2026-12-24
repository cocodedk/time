"""The golden egg and the winged, three-headed serpent of time around it (shots 2 and 19)."""

import math
from itertools import pairwise

import numpy as np
import skia

from ..constants import CIRCLE_X, CIRCLE_Y, DEEP_GOLD, GOLD, PALE_GOLD
from ..stage import clamp, ease, glow, mix, ramp
from .heads import head
from .ink import polygon, shining, smooth
from .serpent import body
from .shell import HALF_HEIGHT, LIGHT, draw_crack, draw_shell, egg_width, pour, shell
from .wings import wings

EGG_Y = CIRCLE_Y + 25
TURNS = 3
BODY = 43
TAIL = ((120, 262), (240, 318), (360, 326), (470, 290), (518, 210), (480, 146), (412, 162), (404, 218), (446, 232))
NECKS = (((-150, -215), (-250, -190), (-338, -222), (-366, -290), (-372, -345)),
         ((150, -215), (250, -190), (338, -222), (366, -290), (372, -330)))
BLOOM = 0.6
BEHIND = 26
GROWING_TIP = 26

Turn = tuple[np.ndarray, np.ndarray, np.ndarray]


def crossing(start: tuple[float, float], end: tuple[float, float], sag: float, half: float) -> Turn:
    """One half turn, from side to side: its middle line, half its thickness, and how much it faces us. At both ends it
    is rounded, because there it bends out of sight."""
    u = np.sin(np.linspace(-math.pi / 2, math.pi / 2, 90))
    curve = np.outer((1 - u) / 2, start) + np.outer((1 + u) / 2, end)
    curve[:, 1] += sag * (1 - u * u)
    to_end = np.minimum(np.abs(curve[:, 0] - start[0]), np.abs(curve[:, 0] - end[0]))
    bend = np.clip(1 - to_end / half, 0, 1)
    return curve, half * np.sqrt(1.002 - bend ** 2), 1 - 0.8 * bend ** 1.5


def coils(coil: float, t: float) -> list[Turn]:
    """The body from the lowest turn up; even ones pass in front of the egg, odd ones behind it."""
    loose, breath = 1 - coil, math.sin(t * 1.2)
    ends = []
    for i in range(2 * TURNS):
        y = mix(0.62, -0.62, i / (2 * TURNS - 1)) * HALF_HEIGHT + loose * 14 * math.sin(i * 2 + t)
        out = float(egg_width(y)) + 24 + 2 * breath + loose * (50 + 16 * math.sin(i * 1.7 + t * 0.9))
        ends.append((-out if i % 2 == 0 else out, y))
    turns = []
    for i, ((x0, y0), (x1, y1)) in enumerate(pairwise(ends)):
        half = BODY + 4 * coil - 1.5 * i
        if i % 2:
            turns.append(crossing((x0 - 5, y0 - BEHIND), (x1 + 5, y1 - BEHIND), -20, half * 0.94))
        else:
            turns.append(crossing((x0, y0), (x1, y1), 26 * (1 + loose), half))
    return turns


def growing(curve: np.ndarray, half: np.ndarray, shown: float) -> tuple[np.ndarray, np.ndarray]:
    """The first part of a piece of the body, with a pointed end while it still grows."""
    seen = round(len(curve) * clamp(shown))
    if seen == len(curve):
        return curve, half
    return curve[:seen], half[:seen] * np.sqrt(np.clip(np.arange(seen, 0, -1) / GROWING_TIP, 0.01, 1))


def draw_body(canvas: skia.Canvas, coil: float, t: float, shown: float, ink: skia.Shader, in_front: bool) -> None:
    slide, turns = 60 * coil + 5 * t, coils(coil, t)
    order = shown * (len(turns) + 1)
    if not in_front:
        tail = smooth(tuple((x, y + 6 * math.sin(t * 0.8 + i * 0.5)) for i, (x, y) in enumerate(TAIL)), samples=20)[::-1]
        tail, half = growing(tail, BODY * np.linspace(0, 1, len(tail)) ** 0.7 + 1, order)
        body(canvas, tail, half, slide, ink, np.full(len(tail), 0.95))
    for i, (curve, half, facing) in enumerate(turns):
        if (i % 2 == 0) != in_front:
            continue
        curve, half = growing(curve, half, order - 1 - i)
        if in_front and len(curve) > 1:
            canvas.save()
            canvas.clipPath(shell(), doAntiAlias=True)
            canvas.drawPath(polygon(curve + (10, 20), closed=False), skia.Paint(
                Color=0xB0000000, Style=skia.Paint.kStroke_Style, StrokeWidth=2 * BODY + 10,
                MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14)))
            canvas.restore()
        body(canvas, curve, half, slide, ink, facing[:len(curve)] * (1 if in_front else 0.6))


def draw_egg(canvas: skia.Canvas, t: float, coil: float, crack: float, alpha: float = 1, shown: float = 1) -> None:
    """The egg on the shared circle. `coil` 0 to 1 tightens the snake, `crack` 0 to 1 opens the egg until light fills
    the frame, and `shown` 0 to 1 draws the lines as if by hand. Draws over what is there; clear the canvas first."""
    ink = skia.GradientShader.MakeRadial((0, -60), 1000, [PALE_GOLD, GOLD, 0xFFB57F33, DEEP_GOLD], [0, 0.35, 0.7, 1])

    def scene(c: skia.Canvas) -> None:
        c.translate(CIRCLE_X, EGG_Y)
        glow(c, 0, 0, 760, GOLD, 0.16 * shown)
        wings(c, t, shown * 1.6 - 0.35 if shown < 1 else 2, ink)
        draw_body(c, coil, t, shown * 1.5, ink, in_front=False)
        sway = 3 * math.sin(t * 0.7)
        for points in NECKS:
            neck = smooth(tuple((x + sway * i / 2, y) for i, (x, y) in enumerate(points)), samples=20)
            neck = neck[:round(len(neck) * ease(shown * 2.5 - 1))]
            body(c, neck, np.linspace(42, 26, len(neck)), 5 * t, ink, np.full(len(neck), 0.9))
        draw_shell(c, ease(shown * 2), ink)
        if crack > 0:
            draw_crack(c, crack)
        draw_body(c, coil, t, shown * 1.5, ink, in_front=True)
        faces = ease(shown * 2 - 1)
        head(c, "bull", -372 + sway, -360, 178, -7 + sway * 0.4, faces, ink)
        head(c, "lion", 372 + sway, -352, 170, 7 + sway * 0.4, faces, ink)
        head(c, "man", 0, -388, 200, sway * 0.3, faces, ink)
        if crack > 0:
            pour(c, t, crack)

    shining(canvas, scene, BLOOM, alpha)
    canvas.drawPaint(skia.Paint(Color=LIGHT, Alphaf=alpha * ramp(crack, 0.72, 0.28)))
