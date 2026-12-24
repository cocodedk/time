"""Shot 4: Time as a horse of stars whose stars open like eyes. The horse gallops to the right."""

import math
from functools import cache

import cv2
import numpy as np
import skia

from ..constants import HEIGHT, LINE, WHITE, WIDTH
from ..stage import camera, clear, mix, ramp, with_alpha
from .horse_eyes import draw_eyes, seats
from .horse_shape import (
    FAR_PARTS,
    NEAR_PARTS,
    TRUNK_JOINTS,
    Flesh,
    Part,
    dust,
    moved,
    running,
)
from .ink import Points, nib, polygon, shining, smooth

# The camera moves in as the eyes open, until the whole horse, tail and hoofs too, just fits above the caption: zoom, x, y.
FAR, NEAR = (1.26, 500, 266), (1.54, 494, 270)
HORSE_AT = (985, 440)
MOVE_START, MOVE_SECONDS = 4, (6.5, 4.5, 6.5)
# The dust gathers out of the sky: how far it comes from, when it starts, how long the last speck waits, how long one takes.
SCATTER, GATHER_START, GATHER_SPREAD, GATHER_SECONDS = 420, 0, 1.3, 2.2
# The light on the horse comes from above and in front; a weaker one from behind draws its lower edge.
KEY, RIM = (0.42, -0.62, 0.66), (-0.75, 0.45, 0.2)
DIM, KEY_LIGHT, RIM_LIGHT, FAR_SIDE = 0.05, 0.95, 0.5, 0.42
TURN = 0.16
BRIGHTNESS = 150
# Colours of the dust from faint to bright: black, deep blue, pale blue, white.
SHADES: tuple[tuple[int, tuple[int, int, int]], ...] = (
    (0, (0, 0, 0)), (60, (26, 36, 62)), (140, (134, 150, 184)), (215, (226, 234, 248)), (255, (255, 255, 255)))
INSIDE = 0xFF020309
MANE_ROOTS: Points = (
    (750, 42), (735, 46), (716, 58), (696, 74), (676, 90), (656, 108), (636, 126), (616, 144), (596, 162), (578, 176))
MANE_HAIRS, TAIL_HAIRS, TAIL_ROOT, FIRST_HAIR = 150, 130, (276, 218), 0.05
SKY_WIDE, SKY_DRIFT, SKY_STARS, SKY_SEED = WIDTH + 120, 9, 5200, 4


@cache
def sky() -> skia.Image:
    """The night: deep blue that falls off to black, and stars of every brightness, thicker along one faint band."""
    rng = np.random.default_rng(SKY_SEED)
    y, x = np.mgrid[:HEIGHT, :SKY_WIDE].astype(np.float32)
    band = np.exp(-((y - 760 + 0.42 * x) / 330) ** 2)
    cloud = np.zeros_like(band)
    for i in range(6):
        noise = rng.random((4 * 2 ** i, 7 * 2 ** i), np.float32)
        cloud += cv2.resize(noise, (SKY_WIDE, HEIGHT), interpolation=cv2.INTER_CUBIC) / 2 ** (i + 1)
    light = (0.35 + 0.9 * band * np.clip(cloud - 0.45, 0, 1) * 1.6)[..., None] * np.array([5, 9, 24], np.float32)
    places = rng.uniform((0, 0), (SKY_WIDE, HEIGHT), (SKY_STARS * 3, 2)).astype(int)
    places = places[rng.random(len(places)) < 0.16 + 0.6 * band[places[:, 1], places[:, 0]]][:SKY_STARS]
    shine = np.minimum(16 * (1 + rng.pareto(1.35, len(places))), 900)
    tint = np.stack([rng.uniform(0.78, 1, len(places)), rng.uniform(0.86, 0.96, len(places)), np.ones(len(places))], 1)
    for low, high, blur in ((0, 90, 0.55), (90, 400, 0.9), (400, 901, 1.3)):
        some, layer = (shine >= low) & (shine < high), np.zeros((HEIGHT, SKY_WIDE, 3), np.float32)
        layer[places[some, 1], places[some, 0]] = (shine[:, None] * tint)[some] * (1 + 3 * blur)
        light += cv2.GaussianBlur(layer, (0, 0), blur)
    pixels = np.dstack([np.clip(light + rng.uniform(0, 1, light.shape), 0, 255), np.full(y.shape, 255)]).astype(np.uint8)
    return skia.Image.fromarray(pixels, colorType=skia.kRGBA_8888_ColorType)


@cache
def shades() -> np.ndarray:
    levels, colors = zip(*SHADES, strict=True)
    parts = [np.interp(np.arange(256), levels, part) for part in (*zip(*colors, strict=True), (255,) * len(levels))]
    return np.dstack(parts).round().astype(np.uint8)


def lit(points: Flesh, t: float) -> np.ndarray:
    """How bright each point is under the two lights. The main one moves slowly forward along the horse."""
    key = np.array(KEY) + (0.05 * (t - 5), 0, 0)
    front = np.clip(points.facing @ (key / np.linalg.norm(key)), 0, 1)
    back = np.clip(points.facing @ (np.array(RIM) / np.linalg.norm(RIM)), 0, 1)
    return DIM + KEY_LIGHT * front ** 2.2 + RIM_LIGHT * back ** 2


def on_screen(places: np.ndarray, view: tuple[float, float, float]) -> np.ndarray:
    return (places - view[1:]) * view[0] + HORSE_AT


@cache
def scattered(count: int, seed: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """For each speck: where it comes from, how long it waits, and how bright it is by nature."""
    rng = np.random.default_rng(seed)
    return rng.normal(0, SCATTER, (count, 2)), rng.random(count), np.minimum(0.45 * (1 + rng.pareto(2.2, count)), 6)


def dusty(parts: tuple[Part, ...], seed: int, t: float, view: tuple[float, float, float], strength: float) -> skia.Image:
    """The star dust of these parts as a picture on black."""
    specks = dust(parts, seed)
    start, wait, bright = scattered(len(specks.spots), seed)
    there = np.clip((t - GATHER_START - GATHER_SPREAD * wait) / GATHER_SECONDS, 0, 1)
    there = 1 - (1 - there) ** 3
    places = moved(specks, parts, t)
    places[:, 0] += specks.height * math.sin(TURN * (t - 5)) * 0.25
    places = on_screen(places + start * (1 - there)[:, None], view)
    twinkle = 0.8 + 0.35 * np.sin(t * 2.2 + wait * 97)
    shine = BRIGHTNESS * view[0] ** 1.6 * strength * ramp(t, 0, 1.5) * bright * twinkle * lit(specks, t)
    shine *= 0.5 + 0.5 * there ** 4
    seen = (places > 0).all(1) & (places[:, 0] < WIDTH - 1) & (places[:, 1] < HEIGHT - 1)
    corner, shine = np.floor(places[seen]).astype(int), shine[seen]
    x, y = (places[seen] - corner).T
    cell, light = corner[:, 1] * WIDTH + corner[:, 0], np.zeros(WIDTH * HEIGHT)
    for step, share in ((0, (1 - x) * (1 - y)), (1, x * (1 - y)), (WIDTH, (1 - x) * y), (WIDTH + 1, x * y)):
        light += np.bincount(cell + step, shine * share, len(light))
    light = light.reshape(HEIGHT, WIDTH).astype(np.float32)
    small = cv2.resize(light, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA)
    light += 0.9 * cv2.resize(cv2.GaussianBlur(small, (0, 0), 2), (WIDTH, HEIGHT), interpolation=cv2.INTER_LINEAR)
    gray = np.minimum(light, 255).astype(np.uint8)
    return skia.Image.fromarray(cv2.LUT(cv2.merge([gray] * 4), shades()), colorType=skia.kRGBA_8888_ColorType)


def outline(parts: tuple[Part, ...], t: float) -> skia.Path:
    """The edge of these parts, joined."""
    shape = skia.Path()
    for part in parts:
        piece = polygon(running(smooth(part.outline, closed=True), part.joints, t))
        shape = skia.Op(shape, piece, skia.PathOp.kUnion_PathOp)
    return shape


def hairs(t: float) -> list[np.ndarray]:
    """The mane and the tail, blown back by the speed."""
    drawn = []
    rng = np.random.default_rng(9)
    for i, (u, long, loose, phase) in enumerate(rng.random((MANE_HAIRS, 4)).tolist()):
        u *= len(MANE_ROOTS) - 1
        x, y = (np.interp(u, range(len(MANE_ROOTS)), axis) for axis in zip(*MANE_ROOTS, strict=True))
        s, long = np.linspace(0, 1, 14), 70 + 115 * long
        wave = 15 * s * np.sin(s * 5.2 - t * 3.4 + u * 1.1 + phase) + 9 * s * s * np.sin(s * 9 - t * 5 + i)
        drawn.append(np.stack([x - long * s, y - 24 * np.sin(s * 2.2) * loose + 30 * s * s + wave], 1))
    for i, (spread, long, loose, phase) in enumerate(rng.random((TAIL_HAIRS, 4)).tolist()):
        s, spread, long = np.linspace(0, 1, 18), 2 * spread - 1, 150 + 130 * long
        wave = (8 + 22 * s) * s * np.sin(s * 5 - t * 3 + spread * 1.2 + phase) + 8 * s * s * np.sin(s * 11 - t * 5 + i)
        rise = -46 * np.sin(np.minimum(s * 2.6, 2.6)) + 40 * s * s + spread * (4 + (30 + 24 * loose) * np.sin(s * 2.3))
        drawn.append(np.stack([TAIL_ROOT[0] - long * s, TAIL_ROOT[1] + rise + wave], 1))
    return drawn


def draw_hair(canvas: skia.Canvas, t: float) -> None:
    """Every hair is a fine line of light that fades towards its tip."""
    for i, hair in enumerate(hairs(t)):
        line = running(smooth(hair, samples=4), TRUNK_JOINTS, t)
        shown, weight = ramp(t, 1.4 + 0.008 * i, 2), 0.25 + 0.75 * math.sin(i * 2.7) ** 2
        if shown < FIRST_HAIR:
            continue
        fade = skia.GradientShader.MakeLinear([tuple(line[0]), tuple(line[-1])], [with_alpha(WHITE, weight), with_alpha(LINE, 0)])
        canvas.drawPath(polygon(line, closed=False), nib(0.4 + 0.5 * weight, shown, shown, ink=fade))


def star_horse(canvas: skia.Canvas, t: float, seconds: float) -> None:
    """Star dust gathers into a galloping horse, and then its stars open like eyes."""
    clear(canvas)
    zoom, x, y = (mix(a, b, ramp(t, MOVE_START, seconds)) for a, b, seconds in zip(FAR, NEAR, MOVE_SECONDS, strict=True))
    solid = ramp(t, 1.2, 1.8)

    def layer(c: skia.Canvas, parts: tuple[Part, ...], seed: int, strength: float) -> None:
        edge = outline(parts, t)
        c.save()
        camera(c, x, y, zoom, *HORSE_AT)
        c.drawPath(edge, skia.Paint(Color=with_alpha(INSIDE, solid), AntiAlias=True))
        c.drawPath(edge, nib(0.7, alpha=0.55 * strength * ramp(t, 1.6, 1.8)))
        c.restore()
        light = dusty(parts, seed, t, (zoom, x, y), strength)
        c.drawImage(light, 0, 0, skia.SamplingOptions(), skia.Paint(BlendMode=skia.BlendMode.kPlus))
        c.save()
        camera(c, x, y, zoom, *HORSE_AT)
        draw_eyes(c, parts, t, lit(seats(parts)[0], t))
        c.restore()

    def scene(c: skia.Canvas) -> None:
        c.drawImage(sky(), -SKY_DRIFT * t, 0)
        layer(c, FAR_PARTS, 2, FAR_SIDE)
        c.save()
        camera(c, x, y, zoom, *HORSE_AT)
        draw_hair(c, t)
        c.restore()
        layer(c, NEAR_PARTS, 1, 1)

    shining(canvas, scene, 0.4)
