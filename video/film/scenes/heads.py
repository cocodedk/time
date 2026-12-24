"""The three heads of the serpent of time: a man's, a bull's and a lion's, each facing us, about 200 units high."""

import math
from functools import cache

import cv2
import numpy as np
import skia

from ..constants import BLACK, LINE
from ..stage import SMOOTH, clamp, mix, ramp
from .ink import Points, mirror, pen, polygon, smooth, whole

Strokes = tuple[tuple[float, Points], ...]
Layer = tuple[Points, Strokes]
Head = tuple[tuple[Layer, ...], Points]
# The lines of each layer are drawn after those of the layer behind it; then, at STONE_AT, the stone comes in.
LAYER_LINES, STONE_AT = 0.6, 0.62
# The stone: the size of its picture and the pixels in one unit, how far in its rim is rounded, how the lines model it (how
# soft, how high), where the lamp is, and how bright its matt light, its gloss and its lines in and out of the light are.
FRAME, DETAIL = 960, 3.2
ROUND, RIDGES = 34, ((7, 16), (2.2, 4.5), (0.7, 1.6))
SHADOW = (15, 11, 9, 9)  # on the egg and the necks: right, down, and how soft
LAMP = (-0.62, -0.45, 0.64)
SKIN, SHINE, LINE_LIGHT, LINE_DARK = 0.20, 0.30, 0.84, 0.26
MANE = ((26, 84, 134), (24, 64, 108), (20, 46, 82))


def both(*strokes: tuple[float, Points]) -> Strokes:
    """The strokes and their mirror images: a face."""
    return tuple(s for width, points in strokes for s in ((width, points), (width, mirror(points))))


@cache
def man() -> Head:
    face = both(
        (3.2, ((-45, -42), (-47, -15), (-42, 8), (-37, 22))),
        (2.4, ((-6, -20), (-6, -4), (-8, 8), (-12, 14), (-10, 20), (-4, 19))),
        (1.3, ((-30, 14), (-22, 20), (-17, 28))),
        (5.0, ((0, 27), (-12, 26), (-24, 34), (-34, 48), (-46, 52))),
        (3.6, ((-2, 31), (-13, 32), (-22, 41), (-30, 56), (-40, 62))),
        (2.4, ((0, 43), (-7, 41), (-14, 43))),
        (1.8, ((0, 49), (-6, 49), (-10, 47))),
        (3.4, ((-52, -57), (-30, -63), (0, -66))),
        (3.4, ((-51, -43), (-30, -49), (0, -52))),
        (3.0, ((-52, -57), (-56, -78), (-47, -72), (-40, -61))),
        (3.0, ((-34, -62), (-34, -92), (-24, -80), (-18, -65))),
        (3.0, ((-14, -65), (-9, -90), (0, -112))),
        (1.6, ((-10, -72), (-6, -84), (0, -94))),
        (2.0, ((0, -64), (-6, -59), (0, -54))),
        (1.6, ((-26, -61), (-31, -56), (-26, -51), (-21, -56), (-26, -61))),
        (5.5, ((-39, -20), (-29, -31), (-17, -30), (-6, -21))),
        (4.0, ((-37, -8), (-28, -17), (-18, -17), (-9, -8))),
        (1.8, ((-36, -7), (-26, -1), (-16, -2), (-9, -7))),
        (1.4, ((-36, -15), (-26, -23), (-14, -22), (-8, -15))),
        (1.5, ((-35, 1), (-26, 7), (-15, 5))),
    )
    beard = tuple((3.4 - 0.22 * i, ((-43 + 5 * i, 12 + 5.5 * i), (-47 + 6 * i, 40 + 4 * i), (-37 + 4.6 * i, 66 + 5 * i),
                                    (-35 + 4.4 * i, 86 + 5 * i), (-24 + 3.2 * i, 102 + 6 * i), (-26 + 4 * i, 112 + 6 * i)))
                  for i in range(8))
    hair = tuple((4.6 - 0.35 * i, ((-48 - 3 * i, -44), (-55 - 5 * i, -18), (-49 - 5 * i, 8), (-59 - 6 * i, 34),
                                   (-52 - 6 * i, 58), (-62 - 7 * i, 80 - i * 3), (-54 - 8 * i, 96 - i * 5)))
                 for i in range(7))
    shape: Points = ((0, -112), (-20, -78), (-34, -92), (-40, -62), (-56, -78), (-56, -44), (-86, -18), (-82, 30), (-96, 62),
                     (-68, 92), (-44, 76), (-34, 100), (-14, 122), (0, 132))
    return ((shape + mirror(shape[:0:-1]), face + both(*beard) + both(*hair)),), ((-22, -10), (22, -10))


@cache
def bull() -> Head:
    face = both(
        (3.6, ((-34, -58), (-46, -40), (-49, -24), (-38, -4), (-29, 22), (-28, 44), (-35, 58), (-32, 74), (-16, 86), (0, 88))),
        (5.0, ((-32, -56), (-62, -60), (-92, -76), (-106, -104), (-98, -138), (-84, -158))),
        (4.2, ((-28, -72), (-56, -80), (-76, -94), (-84, -112), (-84, -134), (-84, -158))),
        (1.4, ((-48, -58), (-46, -68), (-44, -77))),
        (1.4, ((-60, -60), (-59, -71), (-56, -81))),
        (1.4, ((-73, -65), (-70, -76), (-66, -86))),
        (1.4, ((-85, -72), (-81, -82), (-75, -93))),
        (1.4, ((-96, -83), (-90, -91), (-81, -102))),
        (1.4, ((-103, -98), (-95, -103), (-84, -112))),
        (3.4, ((-46, -44), (-72, -48), (-100, -36), (-108, -22), (-84, -16), (-60, -20), (-48, -26))),
        (2.0, ((-54, -36), (-76, -36), (-98, -26))),
        (1.2, ((-60, -28), (-76, -28), (-90, -23))),
        (4.4, ((-46, -30), (-36, -38), (-24, -32), (-18, -20))),
        (3.0, ((-43, -22), (-34, -29), (-25, -24), (-20, -14))),
        (1.8, ((-43, -21), (-34, -14), (-24, -13), (-20, -14))),
        (2.2, ((-17, -18), (-15, 4), (-17, 26), (-22, 44))),
        (1.2, ((-24, -4), (-23, 14), (-24, 34))),
        (1.2, ((-31, -4), (-28, 12), (-27, 26))),
        (4.6, ((-24, 52), (-13, 50), (-8, 58), (-14, 66), (-20, 63))),
        (2.0, ((0, 54), (-5, 62), (0, 70))),
        (3.0, ((0, 71), (-14, 75), (-28, 70))),
        (1.4, ((0, 80), (-10, 81), (-18, 78))),
        (3.0, ((0, 60), (-10, 78), (-10, 98), (0, 106))),
    )
    curls = tuple((2.6, ((x, y), (x - 9, y + 5), (x - 8, y + 15), (x + 1, y + 15), (x + 1, y + 7), (x - 4, y + 8)))
                  for x, y in ((-2, -78), (-16, -74), (-28, -70), (-6, -62), (-20, -58), (-3, -46), (-14, -43)))
    shape: Points = ((0, -80), (-28, -72), (-76, -94), (-84, -158), (-106, -104), (-62, -60), (-48, -46), (-100, -36),
                     (-108, -22), (-48, -24), (-29, 22), (-35, 60), (-16, 86))
    return ((shape + ((0, 88),) + mirror(shape[:0:-1]), face + both(*curls)),), ((-32, -21), (32, -21))


def ring_shape(radius: float) -> Points:
    return tuple((radius * math.sin(math.tau * i / 24), radius * math.cos(math.tau * i / 24)) for i in range(24))


def locks(count: int, inner: float, outer: float, start: float) -> Strokes:
    """One ring of the mane: flame-shaped locks that fall towards the chin."""
    strokes: Strokes = ()
    for i in range(count):
        a = math.tau * (i + start) / count
        far = outer * (1 + 0.05 * math.sin(i * 2.7) + 0.14 * max(0, math.cos(a)))
        fall, half = -0.30 * math.sin(a), 0.62 * math.pi / count
        tip = (far * math.sin(a + fall), far * math.cos(a + fall))
        for width, side in ((3.0, -1.0), (3.0, 1.0), (1.4, -0.35), (1.4, 0.3)):
            reach = tuple((r * math.sin(a + turn), r * math.cos(a + turn)) for r, turn in (
                (inner, side * half), (mix(inner, far, 0.4), side * half * 1.15 + fall * 0.15),
                (mix(inner, far, 0.75), side * half * 0.6 + fall * 0.6)))
            strokes += ((width, (*reach, tip) if abs(side) == 1 else reach),)
    return strokes


@cache
def lion() -> Head:
    face = both(
        (3.0, ((-34, -52), (-46, -30), (-44, -4), (-36, 18))),
        (3.6, ((-32, -52), (-42, -72), (-58, -68), (-56, -50), (-46, -38))),
        (1.8, ((-38, -54), (-46, -62), (-51, -56), (-46, -46))),
        (5.2, ((-41, -24), (-32, -30), (-18, -24), (-9, -10))),
        (3.6, ((-38, -16), (-29, -22), (-19, -16), (-11, -4))),
        (2.0, ((-38, -15), (-29, -8), (-19, -6), (-11, -4))),
        (2.4, ((-9, -12), (-8, 6), (-14, 18))),
        (1.4, ((-4, -42), (-7, -28), (-5, -12))),
        (1.4, ((-13, -46), (-18, -36), (-15, -27))),
        (4.0, ((0, 18), (-9, 16), (-16, 19), (-8, 29), (0, 33))),
        (3.0, ((0, 32), (-2, 44), (-13, 50), (-27, 44), (-34, 32))),
        (2.0, ((-16, 21), (-28, 22), (-36, 32))),
        (2.6, ((0, 55), (-10, 57), (-16, 52))),
        (2.2, ((-16, 54), (-13, 66), (0, 71))),
        (1.0, ((-20, 34), (-46, 32), (-68, 38))),
        (1.0, ((-20, 38), (-44, 41), (-62, 51))),
        (1.0, ((-19, 42), (-38, 50), (-52, 62))),
    )
    layers: tuple[Layer, ...] = tuple((ring_shape(inner + 14), locks(count, inner, outer, ring / 2))
                                      for ring, (count, inner, outer) in enumerate(MANE))
    return (*layers, (ring_shape(56), face)), ((-26, -13), (26, -13))


HEADS = {"man": man, "bull": bull, "lion": lion}


@cache
def relief(kind: str) -> skia.Image:
    """The head as dark, rounded stone lit from the upper left, with its lines as fine bright ridges."""
    surfaces = skia.Surface(FRAME, FRAME), skia.Surface(FRAME, FRAME)
    for surface in surfaces:
        surface.getCanvas().translate(FRAME / 2, FRAME / 2)
        surface.getCanvas().scale(DETAIL, DETAIL)
    for shape, strokes in HEADS[kind]()[0]:
        surfaces[0].getCanvas().drawPath(polygon(smooth(shape, closed=True)), skia.Paint(AntiAlias=True))
        surfaces[1].getCanvas().drawPath(whole(strokes), skia.Paint(AntiAlias=True))
    skin, lines = (surface.toarray()[:, :, 3].astype(np.float32) / 255 for surface in surfaces)
    body = np.maximum(skin, lines)
    inside = np.clip(cv2.distanceTransform((body > 0.5).astype(np.uint8), cv2.DIST_L2, 5) / (ROUND * DETAIL), 0, 1)
    height = ROUND * np.sqrt(1 - (1 - inside) ** 2)
    for blur, lift in RIDGES:
        height += lift * cv2.GaussianBlur(lines, (0, 0), blur * DETAIL)
    down, across = np.gradient(cv2.GaussianBlur(height, (0, 0), 0.5 * DETAIL) * DETAIL)
    facing = np.clip((LAMP[2] - across * LAMP[0] - down * LAMP[1]) / np.sqrt(1 + across ** 2 + down ** 2), 0, 1)
    tone = SKIN * facing ** 1.4 + SHINE * facing ** 18 + lines * (LINE_DARK + (1 - LINE_DARK) * facing) * LINE_LIGHT
    tone = np.clip(tone, 0, 1) * body
    return skia.Image.fromarray((np.dstack([tone, tone, tone, body]) * 255).astype(np.uint8),
                                colorType=skia.kRGBA_8888_ColorType).withDefaultMipmaps()


def head(canvas: skia.Canvas, kind: str, x: float, y: float, size: float, turn: float, shown: float, ink: skia.Shader) -> None:
    """One head, `size` high: first its lines, drawn as if by hand, then the stone under them."""
    layers, eyes = HEADS[kind]()
    canvas.save()
    canvas.translate(x, y)
    canvas.rotate(turn)
    canvas.scale(size / 200, size / 200)
    stone, pace = ramp(shown, STONE_AT, 1 - STONE_AT), shown / STONE_AT
    for i, (_, strokes) in enumerate(layers if stone < 1 else ()):
        lines = LAYER_LINES if len(layers) > 1 else 1
        drawn = clamp((pace - (1 - lines) * i / max(1, len(layers) - 1)) / lines)
        canvas.drawPath(pen(strokes, drawn), skia.Paint(Shader=ink, AntiAlias=True, Alphaf=1 - stone))
    half = FRAME / 2 / DETAIL
    canvas.drawImageRect(relief(kind), skia.Rect(-half, -half, half, half), SMOOTH, skia.Paint(
        Alphaf=stone, ImageFilter=skia.ImageFilters.DropShadow(*SHADOW, BLACK)))
    for ex, ey in eyes:
        canvas.drawCircle(ex, ey, 3.6, skia.Paint(Color=LINE, AntiAlias=True, Alphaf=stone))
        canvas.drawCircle(ex, ey, 1.8, skia.Paint(Color=BLACK, AntiAlias=True, Alphaf=stone))
    canvas.restore()
