"""Shot 4: Time as a horse of stars whose stars open like eyes. The horse runs to the right."""

import math
from functools import cache

import cv2
import numpy as np
import skia

from ..constants import DEEP_GOLD, GOLD, NIGHT_BLUE, PALE_GOLD
from ..stage import camera, clear, glow, mix, ramp, stars, with_alpha
from .ink import Points, nib, polygon, shining, smooth

# The camera starts on the whole horse and moves in on its shoulder as the eyes open: zoom, x, y.
FAR, NEAR = (1.42, 500, 262), (1.66, 590, 262)
HORSE_AT = (985, 440)
BODY: Points = (
    (262, 226), (290, 202), (330, 190), (375, 196), (430, 211), (490, 211), (535, 196), (572, 176), (610, 144), (652, 102),
    (696, 66), (736, 46), (744, 18), (756, 46), (770, 64), (796, 104), (824, 146), (835, 166), (831, 182), (819, 188),
    (810, 197), (794, 193), (778, 180), (756, 176), (734, 170), (716, 176), (703, 204), (695, 240), (683, 272),
    (640, 310), (600, 331), (550, 343), (490, 343), (430, 332), (380, 340), (320, 330), (282, 290))
# Near fore, far fore, near hind, far hind.
LEGS: tuple[Points, ...] = (
    ((676, 256), (704, 269), (736, 279), (772, 285), (800, 289), (816, 299), (850, 319), (880, 334), (893, 343), (906, 353), (931, 373),
     (930, 379), (902, 377), (896, 368), (884, 358), (867, 353), (857, 343), (836, 331), (806, 317), (790, 315), (740, 322),
     (690, 336), (640, 328), (622, 300)),
    ((664, 300), (704, 336), (730, 364), (739, 380), (732, 392), (716, 398), (690, 408), (664, 419), (652, 428), (645, 439),
     (639, 462), (633, 463), (613, 446), (618, 440), (630, 430), (637, 416), (648, 405), (676, 395), (700, 385), (704, 376),
     (676, 352), (640, 334), (612, 316)),
    ((420, 312), (398, 342), (352, 360), (306, 367), (268, 381), (244, 395), (222, 411), (196, 433), (171, 453), (158, 465),
     (148, 477), (130, 501), (124, 501), (109, 479), (115, 475), (130, 463), (138, 447), (150, 438), (180, 413), (206, 387),
     (217, 361), (228, 352), (246, 350), (268, 336), (278, 306), (269, 270), (284, 240)),
    ((330, 356), (290, 353), (250, 349), (218, 351), (190, 363), (158, 379), (135, 389), (122, 397), (103, 415), (97, 415),
     (80, 394), (86, 389), (106, 382), (115, 369), (128, 362), (156, 349), (186, 331), (199, 312), (212, 304), (232, 308),
     (262, 304), (290, 300)),
)
MUSCLES: tuple[Points, ...] = (
    ((734, 168), (756, 156), (764, 130), (752, 100)), ((754, 48), (768, 28), (768, 56)), ((816, 176), (806, 178), (798, 184)),
    ((690, 92), (672, 134), (640, 176), (622, 214)), ((572, 182), (596, 218), (628, 246), (664, 262)),
    ((572, 188), (570, 230), (590, 276), (622, 304)), ((640, 268), (672, 284), (726, 296), (786, 302)),
    ((330, 196), (352, 226), (356, 268), (330, 306)), ((390, 312), (400, 280), (420, 250), (450, 228)),
    ((276, 252), (310, 270), (336, 300), (330, 336)), ((560, 330), (520, 322), (470, 322), (430, 318)),
)
MANE_ROOTS: Points = ((750, 42), (735, 46), (716, 58), (696, 74), (676, 90), (656, 108), (636, 126), (616, 144), (596, 162), (578, 176))
TAIL_ROOT = (276, 220)
HEAD_EYE = (772, 92)
OPENING, OPENING_SPREAD = 5.0, 2.6
EYES = 150
INSIDE = 0xFF090B18
HIDDEN_NODES = 8
# Dim clouds of light in the sky: x, y, size, colour, strength.
CLOUDS = ((300, 760, 620, 0xFF5A3A78, 0.20), (820, 560, 560, 0xFF8A5A1E, 0.14), (1500, 240, 700, 0xFF2C4A8C, 0.30), (1880, 60, 520, 0xFF8A5A1E, 0.18))
HAIR = ((1.5, PALE_GOLD), (0.7, DEEP_GOLD), (0.7, GOLD))


def running(points: np.ndarray, t: float) -> np.ndarray:
    """Sways the horse as it runs: the body rises and falls, and the legs swing more the lower they hang."""
    low = np.clip((points[:, 1] - 300) / 160, 0, 1.2)
    fore = np.where(points[:, 0] > 500, 1, -1)
    x = points[:, 0] + low * fore * 16 * math.sin(t * 2.4)
    y = points[:, 1] + 6 * np.sin(t * 2.4 + (points[:, 0] - 500) / 260) - low * 8 * math.cos(t * 2.4)
    return np.stack([x, y], 1)


def strands(t: float) -> list[np.ndarray]:
    """The mane and the tail, blown back by the speed."""
    hairs = []
    for i in range(46):
        u = i / 45 * (len(MANE_ROOTS) - 1)
        x, y = (np.interp(u, range(len(MANE_ROOTS)), axis) for axis in zip(*MANE_ROOTS, strict=True))
        s, long = np.linspace(0, 1, 12), 112 + 60 * math.sin(i * 2.4) ** 2
        wave = 13 * s * np.sin(s * 5.2 - t * 3.4 + i * 0.32)
        hairs.append(np.stack([x - long * s, y - 20 * np.sin(s * 2.2) + 26 * s * s + wave + i % 3 * 5 * s], 1))
    for i in range(38):
        s, spread = np.linspace(0, 1, 16), (i - 19) / 19
        long = 262 - 60 * abs(spread) + 22 * math.sin(i * 1.9)
        wave = (8 + 20 * s) * s * np.sin(s * 5 - t * 3 + spread * 1.2)
        rise = -46 * np.sin(np.minimum(s * 2.6, 2.6)) + 34 * s * s
        hairs.append(np.stack([TAIL_ROOT[0] - long * s, TAIL_ROOT[1] + rise + spread * (5 + 40 * np.sin(s * 2.4)) + wave], 1))
    return hairs


@cache
def star_places() -> tuple[np.ndarray, np.ndarray]:
    """Small stars that fill the horse, thicker near its edges, and among them the ones that become eyes."""
    inside = np.zeros((560, 1000), np.uint8)
    for part in (BODY, *LEGS):
        cv2.fillPoly(inside, [smooth(part, closed=True).astype(np.int32)], 255)
    depth = cv2.distanceTransform(inside, cv2.DIST_L2, 5)
    rng = np.random.default_rng(5)
    spots = rng.uniform((60, 10), (960, 500), (26000, 2))
    deep = depth[spots[:, 1].astype(int), spots[:, 0].astype(int)]
    dust = spots[(deep > 1) & (rng.random(len(spots)) < 0.10 + 0.55 * np.exp(-deep / 9))]
    eyes: list[np.ndarray] = []
    for spot, room in zip(spots, deep, strict=True):
        if room > 9 and len(eyes) < EYES and all(np.hypot(*(spot - e)) > 21 for e in eyes) and np.hypot(*(spot - HEAD_EYE)) > 30:
            eyes.append(spot)
    return dust, np.array(eyes)


def eye(canvas: skia.Canvas, x: float, y: float, size: float, opened: float, tilt: float) -> None:
    """A star that opens: two lids, a golden iris and a dark pupil with a spark in it."""
    canvas.save()
    canvas.translate(x, y)
    canvas.rotate(tilt)
    canvas.scale(size, size)
    lid, low = 0.62 * opened, 0.44 * opened
    shape = skia.Path()
    shape.moveTo(-1, 0.05)
    shape.cubicTo(-0.5, -lid * 1.35, 0.45, -lid * 1.35, 1, 0)
    shape.cubicTo(0.5, low * 1.2, -0.45, low * 1.3, -1, 0.05)
    canvas.drawPath(shape, skia.Paint(Color=0xFF0B0A12, AntiAlias=True))
    canvas.save()
    canvas.clipPath(shape, doAntiAlias=True)
    iris = skia.GradientShader.MakeRadial((0, -0.04), 0.46, [0xFFFFF3CF, GOLD, 0xFF7A4A14], [0.35, 0.65, 1])
    canvas.drawCircle(0, -0.04, 0.46, skia.Paint(Shader=iris, AntiAlias=True))
    canvas.drawCircle(0, -0.04, 0.2, skia.Paint(Color=0xFF050308, AntiAlias=True))
    canvas.drawCircle(-0.1, -0.16, 0.08, skia.Paint(Color=0xFFFFFFFF, AntiAlias=True))
    canvas.restore()
    canvas.drawPath(shape, skia.Paint(Color=PALE_GOLD, Style=skia.Paint.kStroke_Style, StrokeWidth=0.1, AntiAlias=True))
    canvas.restore()


def draw_lines(canvas: skia.Canvas, t: float) -> None:
    """Fine gold lines run from star to star until the horse is there."""
    body = skia.GradientShader.MakeRadial((560, 190), 470, [0xA0375694, 0x70243766, 0x38182448], [0, 0.55, 1])
    for i, hair in enumerate(strands(t)):
        width, color = HAIR[i % len(HAIR)]
        canvas.drawPath(polygon(running(smooth(hair, samples=4), t), closed=False),
                        nib(width, ramp(t, 1.6 + 0.02 * i, 2), 0.75, color=color))
    near_fore, far_fore, near_hind, far_hind = LEGS
    for i, parts in enumerate(((far_hind,), (far_fore,), (BODY, near_hind, near_fore))):
        joined = [np.array(part, float) for part in parts]
        shape = polygon(running(smooth(joined[0], closed=True), t))
        for part in joined[1:]:
            shape = skia.Op(shape, polygon(running(smooth(part, closed=True), t)), skia.PathOp.kUnion_PathOp)
        shown = ramp(t, 0.8 - 0.3 * i, 3.6)
        canvas.drawPath(shape, skia.Paint(Color=INSIDE, AntiAlias=True, Alphaf=ramp(t, 1.5, 2)))
        canvas.drawPath(shape, skia.Paint(Shader=body, AntiAlias=True, Alphaf=ramp(t, 2.2, 2)))
        canvas.drawPath(shape, nib(1.7, shown, 0.95 if i == 2 else 0.55))
        for k, (x, y) in enumerate(running(np.vstack(joined), t)):
            if i == 2 and k >= len(BODY) - HIDDEN_NODES and shape.contains(x, y - 4) and shape.contains(x, y + 4):
                continue
            lit = ramp(t, 0.6 + 0.045 * k, 0.8)
            size = 1.2 + 1.7 * (math.sin(k * 7.3 + i) ** 2)
            canvas.drawCircle(x, y, size * (0.5 + 0.5 * lit), skia.Paint(Color=with_alpha(PALE_GOLD, 0.35 + 0.65 * lit), AntiAlias=True))
    for i, line in enumerate(MUSCLES):
        canvas.drawPath(polygon(running(smooth(line), t), closed=False), nib(1, ramp(t, 2.2 + 0.1 * i, 1.4), 0.5))


def star_horse(canvas: skia.Canvas, t: float, seconds: float) -> None:
    """Stars join into a galloping horse, and then open like eyes."""
    clear(canvas)
    glow(canvas, 960, 420, 1100, NIGHT_BLUE, 0.75)
    for x, y, size, color, alpha in CLOUDS:
        glow(canvas, x - 14 * t, y, size, color, alpha * ramp(t, 0, 3))
    canvas.save()
    canvas.translate(-9 * t, 0)
    stars(canvas, t, ramp(t, 0, 1.5), seed=4, count=520)
    canvas.restore()
    dust, eyes = star_places()

    def scene(c: skia.Canvas) -> None:
        zoom, x, y = (mix(a, b, ramp(t, 4, 6.5)) for a, b in zip(FAR, NEAR, strict=True))
        camera(c, x, y, zoom, *HORSE_AT)
        draw_lines(c, t)
        shine = ramp(t, 1.8, 2.5)
        for group in range(4):
            twinkle = shine * (0.42 + 0.3 * math.sin(t * 1.7 + group * 1.6))
            spots = [skia.Point(x, y) for x, y in running(dust[group::4], t).tolist()]
            c.drawPoints(skia.Canvas.PointMode.kPoints_PointMode, spots, skia.Paint(
                Color=with_alpha(PALE_GOLD, twinkle), StrokeWidth=0.9 + 0.35 * group, StrokeCap=skia.Paint.kRound_Cap, AntiAlias=True))
        places = running(np.vstack([[HEAD_EYE], eyes]), t)
        for i, (x, y) in enumerate(places.tolist()):
            opened = ramp(t, OPENING - 0.8 if i == 0 else OPENING + OPENING_SPREAD * (i * 0.618 % 1), 1.3)
            size = 9.5 if i == 0 else 5.5 + 4 * math.sin(i * 2.1) ** 2
            if opened > 0:
                eye(c, x, y, size * (0.5 + 0.5 * opened), opened, 20 * math.sin(i * 1.3))
            else:
                c.drawCircle(x, y, 1.6, skia.Paint(Color=with_alpha(PALE_GOLD, shine), AntiAlias=True))

    shining(canvas, scene, 0.65)
