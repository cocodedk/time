"""The great gold sickle of Kronos, jagged as Hesiod tells it. Its open side leads, like a mouth."""

from functools import cache
from itertools import pairwise

import numpy as np
import skia

from ..constants import DEEP_GOLD, GOLD, PALE_GOLD
from ..stage import SMOOTH, gold_line, with_alpha

# The blade is two chains of cubic curves from the handle to the tip. (0, 0) is the middle of its mouth.
BACK = (((-30, -462), (-270, -455), (-455, -260), (-450, -20)), ((-444, 220), (-190, 400), (215, 318)))
EDGE = (((12, -404), (-150, -384), (-282, -220), (-280, -40)), ((-276, 130), (-90, 282), (215, 318)))
SAMPLES = 1400
TEETH, TOOTH = 44, 15
SCALES = 58
NECK = 60
SPINE, BAND = 0.10, 0.30
HANDLE = ((-22, -418), (190, -900))
HANDLE_WIDTHS, COLLARS = (40, 48), (0.0, 0.035, 0.125, 0.15, 0.24, 0.265, 0.355, 0.38)
HATCHES, CONTOURS = 230, (0.36, 0.40, 0.45, 0.51)
SHEET = skia.Rect(-520, -920, 300, 420)
BLADE_DARK, BLADE_LIGHT = 0xFF0E0906, 0xFF4A2D0C
SHEEN_WIDTH = 300


def curve(chain: tuple) -> np.ndarray:
    """Points along joined cubic curves; a later curve starts where the one before it ended."""
    first, second = chain
    parts = []
    for a, b, c, d in (first, (first[3], *second)):
        s = np.linspace(0, 1, SAMPLES // 2)[:, None]
        p = [np.array(v, float) for v in (a, b, c, d)]
        parts.append((1 - s) ** 3 * p[0] + 3 * s * (1 - s) ** 2 * p[1] + 3 * s * s * (1 - s) * p[2] + s**3 * p[3])
    return np.concatenate(parts)


def line(points: np.ndarray, closed: bool = False) -> skia.Path:
    return skia.Path().addPoly([skia.Point(float(x), float(y)) for x, y in points], closed)


@cache
def across(share: float) -> np.ndarray:
    """The line at `share` of the way from the blade's back to its cutting edge."""
    return curve(BACK) * (1 - share) + curve(EDGE) * share


@cache
def toothed_edge() -> np.ndarray:
    """The cutting edge with small backward teeth that grow smaller towards the tip."""
    edge, back = across(1), across(0)
    place = np.linspace(0, TEETH, len(edge))
    inward = back - edge
    length = np.linalg.norm(inward, axis=1, keepdims=True)
    depth = (place % 1)[:, None] * np.minimum(TOOTH, length * 0.2)
    return edge + inward / np.maximum(length, 1) * depth


@cache
def blade() -> skia.Path:
    return line(np.concatenate([across(0), toothed_edge()[::-1]]), closed=True)


@cache
def bare_blade() -> skia.Path:
    """The blade without the end that sits in the handle."""
    return line(np.concatenate([across(0)[NECK:], toothed_edge()[:NECK:-1]]), closed=True)


def engrave(canvas: skia.Canvas) -> None:
    """Rules, a band of scales and fine strokes that follow the curve."""
    for share, width in ((SPINE, 2.2), (BAND, 2.2), (BAND + 0.045, 1)):
        gold_line(canvas, line(across(share)[30:-round(SAMPLES * 0.1)]), width, alpha=0.9)
    upper, lower = across(SPINE), across(BAND)
    steps = np.linspace(30, len(upper) * 0.88, SCALES).astype(int)
    for here, there in pairwise(steps):
        top, bottom, end = upper[here], lower[here], (upper[there] + lower[there]) / 2
        bend = skia.Path().moveTo(*top)
        bend.cubicTo(*(top * 0.3 + upper[there] * 0.7), *(end * 0.9 + upper[there] * 0.1), *end)
        bend.cubicTo(*(end * 0.9 + lower[there] * 0.1), *(bottom * 0.3 + lower[there] * 0.7), *bottom)
        gold_line(canvas, bend, 1.5, alpha=0.85)
        gold_line(canvas, line(np.array([(top + bottom) / 2, end * 0.75 + (top + bottom) / 2 * 0.25])), 1, alpha=0.6)
    for n, share in enumerate(CONTOURS):
        gold_line(canvas, line(across(share)[60 + 50 * n:-round(SAMPLES * (0.12 + 0.05 * n))]), 1, alpha=0.6 - 0.1 * n)
    deep, edge = across(0.56), toothed_edge()
    for n, i in enumerate(np.linspace(40, len(deep) * 0.95, HATCHES).astype(int)):
        reach = 0.5 + 0.5 * (n % 2) * np.sin(n * 0.37) ** 2
        gold_line(canvas, line(np.array([edge[i], edge[i] + (deep[i] - edge[i]) * reach])), 1, alpha=0.5)


def handle(canvas: skia.Canvas) -> None:
    """A turned handle that leaves the picture at the top, where the hand would be."""
    start, end = (np.array(p, float) for p in HANDLE)
    side = np.array([-(end - start)[1], (end - start)[0]]) / np.linalg.norm(end - start)
    a, b = side * HANDLE_WIDTHS[0], side * HANDLE_WIDTHS[1]
    shape = line(np.array([start - a, end - b, end + b, start + a]), closed=True)
    shade = skia.GradientShader.MakeLinear([skia.Point(*(start - b)), skia.Point(*(start + b))],
                                           [BLADE_DARK, BLADE_LIGHT, BLADE_DARK])
    canvas.drawPath(shape, skia.Paint(Shader=shade, AntiAlias=True))
    gold_line(canvas, shape, 3)
    for share in COLLARS:
        middle, half = start + (end - start) * share, a + (b - a) * share
        ring = skia.Path().moveTo(*(middle - half * 1.12))
        ring.quadTo(*(middle + (start - end) * 0.03), *(middle + half * 1.12))
        gold_line(canvas, ring, 3.5)


@cache
def sheet() -> skia.Image:
    """The whole sickle, drawn once."""
    surface = skia.Surface.MakeRasterN32Premul(round(SHEET.width()), round(SHEET.height()))
    canvas = surface.getCanvas()
    canvas.translate(-SHEET.left(), -SHEET.top())
    fill = skia.GradientShader.MakeRadial((-40, -60), 480, [BLADE_LIGHT, BLADE_LIGHT, BLADE_DARK], [0, 0.45, 1])
    canvas.drawPath(blade(), skia.Paint(Shader=fill, AntiAlias=True))
    engrave(canvas)
    gold_line(canvas, line(across(0)), 5)
    gold_line(canvas, line(toothed_edge()), 2.6, color=PALE_GOLD)
    handle(canvas)
    return surface.makeImageSnapshot().withDefaultMipmaps()


def draw_sickle(canvas: skia.Canvas, light: float, sheen: float) -> None:
    """The sickle with its mouth at (0, 0). `light` is how lit it is; `sheen` from 0 to 1 slides a gleam down it."""
    dim = skia.ColorFilters.Blend(skia.ColorSetRGB(*[round(255 * light)] * 3), skia.BlendMode.kModulate)
    canvas.drawImage(sheet(), SHEET.left(), SHEET.top(), SMOOTH, skia.Paint(ColorFilter=dim))
    y = SHEET.top() / 2 + (SHEET.bottom() - SHEET.top() / 2) * sheen
    gleam = skia.GradientShader.MakeLinear(
        [skia.Point(-450, y - SHEEN_WIDTH), skia.Point(-300, y + SHEEN_WIDTH)],
        [with_alpha(DEEP_GOLD, 0), with_alpha(GOLD, 0.32 * light), with_alpha(DEEP_GOLD, 0)])
    canvas.drawPath(bare_blade(), skia.Paint(Shader=gleam, BlendMode=skia.BlendMode.kPlus, AntiAlias=True))
