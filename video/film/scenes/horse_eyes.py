"""The thousand eyes of the horse of stars: where they sit, what an eye looks like, and how they open, look and blink."""

import math
from functools import cache
from typing import NamedTuple

import cv2
import numpy as np
import skia

from ..stage import clamp, mix, ramp, with_alpha
from .horse_shape import FAR_PARTS, NEAR_PARTS, Flesh, Part, flesh, moved, relief

HEAD_EYE, HEAD_SIZE = (772, 94), 13.0
# No eyes here: the muzzle with the lips, and the four hooves. x, y, radius.
BARE = ((815, 172, 46), (915, 368, 30), (628, 450, 27), (122, 484, 27), (97, 401, 27))
# None of the largest here, so that the horse's own eye rules its head.
HEAD = (775, 115, 80)
SEED = 5


class Kind(NamedTuple):
    """One size of eye: how many, from and to which half width, how far from others and from the horse's edge."""

    many: int
    small: float
    large: float
    apart: int
    from_edge: float


KINDS = (Kind(15, 12, 18, 52, 24), Kind(150, 5, 9, 20, 9), Kind(950, 2.0, 3.2, 7, 4))
# When the eyes of each kind open: the first one, how long until the last, and how long one takes. The head's eye
# leads. Before it opens, an eye shows for a moment as a line of light.
HEAD_OPENS, BORN_SECONDS, OPENINGS = 4.2, 0.5, ((5.0, 2.0, 1.3), (5.2, 2.6, 1.2), (7.0, 1.7, 0.7))
# An eye blinks once in about so many seconds, and looks elsewhere as often. From this moment on, all look at us,
# wide open.
BLINK_EVERY, BLINK_SECONDS, LOOK_EVERY, ALL_LOOK = 4.7, 0.34, 1.9, 8.2
# The sheet of drawn eyes: half width of an eye in pixels, one cell, how many steps of opening, and where they look.
DRAWN, CELL, STEPS, GAZES = 64, (176, 144), 12, (0.0, -0.2, 0.2)
IRIS, PUPIL = 0.43, 0.175
# How many degrees an eye may stand askew, and how bright the eyes on the far legs are.
TILT, FAR_SIDE = 18, 0.55
WHITE_OF_EYE = (0xFFE9EFF8, 0xFFB4C0D4, 0xFF4E5A74)
IRIS_COLORS = (0xFFBFD8F2, 0xFF7FA6D2, 0xFF3B5A88, 0xFF0C1630)
LID, COOL_LIGHT, SOCKET = 0xFFF4F8FF, 0xFF9FC4F4, 0xFF02030A


@cache
def seats(parts: tuple[Part, ...]) -> tuple[Flesh, np.ndarray, np.ndarray]:
    """The eyes on these parts of the horse: where they sit, their sizes, and which kind each one is."""
    _, deep, _ = relief(parts)
    deep, rng = deep.copy(), np.random.default_rng(SEED)
    for x, y, radius in BARE:
        cv2.circle(deep, (x, y), radius, 0, -1)
    spots, sizes, kinds = ([HEAD_EYE], [HEAD_SIZE], [0]) if parts is NEAR_PARTS else ([], [], [])
    for kind, (many, small, large, apart, from_edge) in enumerate(KINDS):
        taken = np.zeros(deep.shape, np.uint8)
        for spot, size in zip(spots, sizes, strict=True):
            cv2.circle(taken, spot, round(1.15 * size + 1.1 * large), 1, -1)
        if kind == 0:
            cv2.circle(taken, HEAD[:2], HEAD[2], 1, -1)
        free, left = np.argwhere(deep > from_edge)[:, ::-1], many
        for x, y in rng.permutation(free).tolist():
            if left and not taken[y, x]:
                size = rng.uniform(small, large)
                spots.append((x, y))
                sizes.append(size)
                kinds.append(kind)
                cv2.circle(taken, (x, y), apart, 1, -1)
                left -= 1
    return flesh(parts, np.array(spots, float)), np.array(sizes), np.array(kinds)


def lids(opened: float) -> skia.Path:
    """The almond between the lids of an eye that is 1 wide to each side."""
    up, low = 0.66 * opened, 0.42 * opened
    path = skia.Path()
    path.moveTo(-1, 0.07)
    path.cubicTo(-0.55, -up * 1.3, 0.35, -up * 1.42, 1, -0.02)
    path.cubicTo(0.55, low * 1.25, -0.4, low * 1.4, -1, 0.07)
    return path


def draw_eye(canvas: skia.Canvas, opened: float, gaze: float) -> None:
    """One eye around (0, 0), 1 wide to each side: a wet ball between two lids, with its own small cool light."""
    shape, soft = lids(opened), skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 0.13)
    canvas.drawPath(lids(opened * 0.6 + 0.4), skia.Paint(Color=with_alpha(SOCKET, 0.9), MaskFilter=soft, AntiAlias=True,
                                                         Style=skia.Paint.kStrokeAndFill_Style, StrokeWidth=0.16))
    canvas.drawPath(shape, skia.Paint(Color=with_alpha(COOL_LIGHT, 0.55), MaskFilter=soft, AntiAlias=True))
    canvas.save()
    canvas.clipPath(shape, doAntiAlias=True)
    ball = skia.GradientShader.MakeRadial((0, 0), 1, list(WHITE_OF_EYE), [0.35, 0.65, 1])
    canvas.drawPaint(skia.Paint(Shader=ball))
    canvas.translate(gaze, -0.05)
    iris = skia.GradientShader.MakeRadial((0, 0), IRIS, list(IRIS_COLORS), [0.38, 0.62, 0.86, 1])
    canvas.drawCircle(0, 0, IRIS, skia.Paint(Shader=iris, AntiAlias=True))
    rng = np.random.default_rng(SEED)
    for angle, long, light in rng.uniform((0, 0.6, -0.5), (math.tau, 0.92, 0.6), (90, 3)):
        x, y = math.cos(angle), math.sin(angle)
        canvas.drawLine(x * PUPIL, y * PUPIL, x * long * IRIS, y * long * IRIS, skia.Paint(
            Color=with_alpha(LID if light > 0 else SOCKET, abs(light) * 0.6), StrokeWidth=0.014, AntiAlias=True))
    canvas.drawCircle(0, 0, PUPIL, skia.Paint(Color=SOCKET, AntiAlias=True))
    canvas.drawOval(skia.Rect.MakeLTRB(-0.2, -0.27, -0.05, -0.13), skia.Paint(Color=skia.ColorWHITE, AntiAlias=True))
    canvas.drawCircle(0.15, 0.17, 0.035, skia.Paint(Color=with_alpha(LID, 0.7), AntiAlias=True))
    canvas.restore()
    canvas.save()
    canvas.clipPath(shape, doAntiAlias=True)
    canvas.translate(0, -0.72 * opened)
    canvas.drawPath(shape, skia.Paint(Color=with_alpha(SOCKET, 0.8), MaskFilter=soft))
    canvas.restore()
    canvas.drawPath(shape, skia.Paint(Color=with_alpha(LID, 0.9), Style=skia.Paint.kStroke_Style, StrokeWidth=0.05, AntiAlias=True))
    canvas.translate(0.02, -0.13 - 0.1 * opened)
    canvas.scale(1.04, 1)
    canvas.clipRect(skia.Rect.MakeLTRB(-1, -1, 1, -0.02), doAntiAlias=True)
    canvas.drawPath(lids(opened * 0.9 + 0.1), skia.Paint(
        Color=with_alpha(LID, 0.35), Style=skia.Paint.kStroke_Style, StrokeWidth=0.03, AntiAlias=True))


@cache
def sheet() -> skia.Image:
    """Eyes at every step of opening, from left to right, and one row for each place they look."""
    surface = skia.Surface(CELL[0] * STEPS, CELL[1] * len(GAZES))
    canvas = surface.getCanvas()
    for row, gaze in enumerate(GAZES):
        for step in range(STEPS):
            canvas.save()
            canvas.translate((step + 0.5) * CELL[0], (row + 0.5) * CELL[1])
            canvas.clipRect(skia.Rect.MakeXYWH(-CELL[0] / 2 + 1, -CELL[1] / 2 + 1, CELL[0] - 2, CELL[1] - 2))
            canvas.scale(DRAWN, DRAWN)
            draw_eye(canvas, (step + 1) / STEPS, gaze)
            canvas.restore()
    return surface.makeImageSnapshot().withDefaultMipmaps()


def openness(i: int, kind: int, t: float) -> tuple[float, float]:
    """How far one eye is born, and how far it is open: it opens once, and later blinks now and then."""
    start, spread, seconds = OPENINGS[kind]
    begins = HEAD_OPENS if i == 0 else start + spread * (i * 0.618 % 1)
    since = (t + i * 1.37) % (BLINK_EVERY + i * 0.31 % 2)
    may_blink = begins + seconds < t - since < ALL_LOOK
    blink = math.sin(math.pi * clamp(since / BLINK_SECONDS)) if may_blink else 0
    return ramp(t, begins, BORN_SECONDS), ramp(t, begins, seconds) * (1 - blink)


def draw_eyes(canvas: skia.Canvas, parts: tuple[Part, ...], t: float, light: np.ndarray) -> None:
    """All eyes on these parts, dimmer where the horse is in shadow. `light` is how bright each one's place is."""
    points, sizes, kinds = seats(parts)
    turns, cells, tints = [], [], []
    each = np.column_stack([moved(points, parts, t), sizes, light, kinds]).tolist()
    for i, (x, y, size, shine, kind) in enumerate(each):
        born, opened = openness(i, int(kind), t)
        if born <= 0:
            continue
        step = min(round(opened * STEPS), STEPS) - 1
        look = 0 if t > ALL_LOOK + 0.6 * (i * 0.382 % 1) else int((t + i * 0.77) / LOOK_EVERY + i) % len(GAZES)
        cells.append(skia.Rect.MakeXYWH(max(step, 0) * CELL[0], look * CELL[1], *CELL))
        scale, tilt = size / DRAWN * mix(0.5, 1, born), math.radians(TILT * math.sin(i * 1.3))
        turns.append(skia.RSXform.MakeFromRadians(scale, tilt, x, y, CELL[0] / 2, CELL[1] / 2))
        bright = round(255 * clamp(0.62 + 0.6 * shine) * (FAR_SIDE if parts is FAR_PARTS else 1))
        tints.append(skia.Color(bright, bright, bright, round(255 * born)))
    if turns:
        canvas.drawAtlas(sheet(), turns, cells, tints, skia.BlendMode.kModulate,
                         skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
