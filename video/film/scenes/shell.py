"""The golden egg itself: its shell, the crack that opens in it, and the light that pours out."""

import math
from functools import cache

import numpy as np
import skia

from ..constants import PALE_GOLD
from ..stage import ease, glow, ramp
from .ink import nib, polygon

HALF_WIDTH, HALF_HEIGHT = 290, 357
LIGHT = 0xFFFFF0CC
WARM = 0xFFC87830
RAYS = 22
# The crack, from the top down, and its side branches: sideways and downward from the middle of the egg.
CRACK = ((36, -322), (8, -270), (44, -222), (-14, -168), (26, -110), (-30, -58), (22, -6), (-22, 52), (34, 104), (-8, 158),
         (20, 214), (-6, 262))
BRANCHES = (((-14, -168), (-66, -140), (-88, -92), (-142, -76)), ((26, -110), (84, -84), (102, -36), (158, -14)),
            ((-22, 52), (-78, 74), (-92, 126)), ((34, 104), (92, 122), (112, 172)), ((44, -222), (92, -214), (124, -172)))


def egg_width(y: np.ndarray | float) -> np.ndarray:
    """Half the egg's width at height y; the egg is fuller below."""
    u = np.clip(np.asarray(y, float) / HALF_HEIGHT, -1, 1)
    return HALF_WIDTH * np.sqrt(1 - u * u) * (1 + 0.13 * u)


@cache
def shell() -> skia.Path:
    a = np.linspace(0, math.tau, 160, endpoint=False)
    y = -HALF_HEIGHT * np.cos(a)
    return polygon(np.stack([egg_width(y) * np.sign(np.sin(a)), y], 1))


@cache
def shell_lines() -> skia.Path:
    """The engraver's curved lines that make the egg round."""
    path = skia.Path()
    for i in range(1, 60):
        y = -HALF_HEIGHT * math.cos(math.pi * i / 60)
        w, sag = float(egg_width(y)), 26
        path.moveTo(-w, y)
        path.cubicTo(-w * 0.6, y + sag, w * 0.6, y + sag, w, y)
    return path


def draw_shell(canvas: skia.Canvas, shown: float, ink: skia.Shader) -> None:
    metal = skia.GradientShader.MakeRadial((-90, -130), 520, [0xFFD79A3E, 0xFF8A5419, 0xFF3A200A, 0xFF120904],
                                           [0, 0.35, 0.72, 1])
    canvas.drawPath(shell(), skia.Paint(Color=0xFF050302, AntiAlias=True, Alphaf=ease(shown * 3)))
    canvas.drawPath(shell(), skia.Paint(Shader=metal, AntiAlias=True, Alphaf=ease(shown * 2 - 1)))
    lines = skia.GradientShader.MakeRadial((-90, -130), 470, [0xFFFFF3D0, 0xC0E8B95A, 0x508A5A1E], [0, 0.4, 1])
    canvas.save()
    canvas.clipPath(shell(), doAntiAlias=True)
    canvas.drawPath(shell_lines(), nib(1.5, ease(shown * 1.6 - 0.5), ink=lines))
    canvas.restore()
    canvas.drawPath(shell(), nib(4, ease(shown * 1.4), ink=ink))


def draw_crack(canvas: skia.Canvas, crack: float) -> None:
    """The jagged opening. First it runs down the shell, then it widens."""
    canvas.save()
    canvas.clipPath(shell(), doAntiAlias=True)
    for x, y in CRACK[1::2]:
        glow(canvas, x, y, 230, WARM, 0.3 * ramp(crack, 0.08 + 0.15 * (y / HALF_HEIGHT + 1) / 2, 0.2))
    width = 3 + 10 * ramp(crack, 0, 0.35) + 210 * ease(crack * 1.25 - 0.3) ** 2
    for i, points in enumerate((CRACK, *BRANCHES)):
        run = ease(crack * 4 - (0.5 + 0.3 * i if i else 0))
        if run <= 0:
            continue
        line = np.array(points, float)
        fine = np.stack([np.interp(np.linspace(0, len(line) - 1, 90), np.arange(len(line)), c) for c in line.T], 1)
        fine = fine[:max(2, round(90 * run))]
        taper = np.sin(np.linspace(0.25, math.pi, len(fine))) if i == 0 else np.linspace(1, 0, len(fine))
        off = np.stack([taper * width * (0.5 if i == 0 else 0.28), np.zeros(len(fine))], 1)
        opening = polygon(np.vstack([fine - off, (fine + off)[::-1]]))
        for blur, color in ((26, WARM), (9, PALE_GOLD), (0, LIGHT)):
            canvas.drawPath(opening, skia.Paint(Color=color, AntiAlias=True, BlendMode=skia.BlendMode.kPlus if blur else skia.BlendMode.kSrcOver,
                                                MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur) if blur else None))
    canvas.restore()


def pour(canvas: skia.Canvas, t: float, crack: float) -> None:
    """The light that leaves the crack: soft rays, a growing glow, and at the end nothing but light."""
    rays = skia.Path()
    for i in range(RAYS):
        a = i * 2.39996 + 0.06 * math.sin(t * 0.7 + i)
        x, y = CRACK[1 + i * 5 % (len(CRACK) - 2)]
        spread = 0.03 + 0.035 * math.sin(i * 1.7) ** 2
        rays.addPoly([skia.Point(x, y)] + [skia.Point(x + 1800 * math.cos(a + s), y + 1800 * math.sin(a + s))
                                           for s in (-spread, spread)], True)
    fade = skia.GradientShader.MakeRadial((0, -30), 420 + 1100 * crack, [0x50FFE9B8, 0x20E8B95A, 0x00E8B95A], [0, 0.5, 1])
    canvas.drawPath(rays, skia.Paint(Shader=fade, AntiAlias=True, BlendMode=skia.BlendMode.kPlus, Alphaf=ramp(crack, 0.08, 0.5),
                                     MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 5)))
    glow(canvas, 0, -30, 300 + 1500 * crack, WARM, 0.6 * ramp(crack, 0.05, 0.6))
    glow(canvas, 0, -30, 100 + 1900 * crack ** 2, LIGHT, ramp(crack, 0.3, 0.45))
