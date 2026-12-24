"""Shot 5: one flame becomes two, a clean bright one and a dark, smoking one with glowing red edges.

Blender works out the fire (film/solid/fire.py) and hands over how much each part shines; here it gets its colours."""

import math
from functools import cache

import cv2
import numpy as np
import skia

from ..constants import CIRCLE_X, HEIGHT, WIDTH
from ..solid.fire_way import BASE_Y, BRIGHT, DARK, UNIT, hearth, strength
from ..solids import solid
from ..stage import clear, with_alpha
from .ink import shining

GLOW = 0.3
# The foot of a fire is dark, unburnt gas: its light begins this far above its base, in pixels, and is full this much higher.
FOOT, FOOT_HIGH = 10, 210
# Smoke is black among the flames and turns grey between these heights.
SMOKE_LIT = (150, 480)
# How strongly each part shines, and how much every fine edge is sharpened, over how many pixels.
SHINES, SHARPER, EDGE = np.array([1.6, 0.8, 0.42], np.float32), 0.7, 1.6
# Colours by heat: how hot, and red, green, blue.
Heats = tuple[tuple[float, tuple[int, int, int]], ...]
BRIGHT_FIRE: Heats = (
    (0, (0, 0, 0)), (0.05, (46, 4, 0)), (0.14, (190, 44, 4)), (0.3, (255, 122, 18)), (0.48, (255, 204, 96)),
    (0.7, (255, 244, 206)), (1, (255, 255, 250)))
DARK_FIRE: Heats = (
    (0, (0, 0, 0)), (0.12, (14, 0, 0)), (0.35, (92, 5, 1)), (0.6, (196, 22, 3)), (0.82, (250, 74, 12)), (1, (255, 150, 60)))
SMOKE: Heats = ((0, (0, 0, 0)), (1, (150, 150, 156)))
# Sparks: how many each twin throws, how long one lives, how fast it flies up, and how it swings aside, in pixels.
SPARKS, LIFE, SPEED, SWING, SCATTER = 11, (0.7, 1.9), (260, 560), 26, 70
SLOWING, STREAK, FIRST_HIGH = 0.45, 0.022, 90
SPARK_COLORS = {BRIGHT: 0xFFFFA850, DARK: 0xFFE8381A}


@cache
def palette(heats: Heats) -> np.ndarray:
    """The colour of each heat from 0 to 255."""
    hot, colors = zip(*heats, strict=True)
    parts = [np.interp(np.linspace(0, 1, 256), hot, part) for part in zip(*colors, strict=True)]
    return np.dstack(parts).round().astype(np.uint8)


@cache
def true_light() -> np.ndarray:
    """What each step from 0 to 255 in Blender's picture means as an amount of light."""
    steps = np.linspace(0, 1, 256, dtype=np.float32)
    return np.where(steps < 0.04045, steps / 12.92, ((steps + 0.055) / 1.055) ** 2.4)


@cache
def heights() -> tuple[np.ndarray, np.ndarray]:
    """By row of the picture: how far the flames shine, and how far the smoke does."""
    high = BASE_Y - np.arange(HEIGHT, dtype=np.float32)
    foot = np.clip((high - FOOT) / FOOT_HIGH, 0, 1)
    lit = np.interp(high, SMOKE_LIT, (0, 1)).astype(np.float32)
    return (foot * foot * (3 - 2 * foot))[:, None, None], lit[:, None]


def burning(t: float) -> np.ndarray:
    """The fire at t in its colours."""
    raw = skia.Surface(WIDTH, HEIGHT)
    solid(raw.getCanvas(), "fire", t)
    foot, lit = heights()
    light = cv2.LUT(raw.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3], true_light()) * foot * SHINES
    heat = 1 - cv2.exp(-2.2 * light)
    heat += SHARPER * (heat - cv2.GaussianBlur(heat, (0, 0), EDGE))
    heat[..., 2] *= lit * (1 - heat[..., 1])
    parts = cv2.split(cv2.convertScaleAbs(np.maximum(heat, 0), alpha=255))
    bright, dark, smoke = (cv2.LUT(cv2.merge([part] * 3), palette(heats))
                           for part, heats in zip(parts, (BRIGHT_FIRE, DARK_FIRE, SMOKE), strict=True))
    return cv2.add(cv2.add(bright, dark), smoke)


def sparks(canvas: skia.Canvas, twin: int, t: float) -> None:
    """Small burning specks that fly up, slow down and go out. Each comes back from the hearth when its life is over."""
    for luck in np.random.default_rng(3 + twin).random((SPARKS, 6)).tolist():
        life, speed = (low + (high - low) * part for (low, high), part in zip((LIFE, SPEED), luck, strict=False))
        round_, age = divmod(t + luck[2] * life, life)
        born = t - age
        if strength(twin, born) < luck[3]:
            continue
        aside = CIRCLE_X + UNIT * hearth(twin, born) + SCATTER * math.sin(round_ * 2.4 + luck[4] * math.tau)
        ends = []
        for at in (age, max(0, age - STREAK)):
            swing = SWING * at * math.sin(at * (3 + 4 * luck[5]) + round_)
            ends += [aside + swing, BASE_Y - FIRST_HIGH - speed * at * (1 - SLOWING * at / life)]
        canvas.drawLine(*ends, skia.Paint(
            Color=with_alpha(SPARK_COLORS[twin], (1 - age / life) ** 0.7 * min(1, age * 8)), StrokeWidth=1.2 + 1.2 * luck[5],
            StrokeCap=skia.Paint.kRound_Cap, AntiAlias=True, BlendMode=skia.BlendMode.kPlus))


def twin_flames(canvas: skia.Canvas, t: float, seconds: float) -> None:
    """One tall flame parts into a bright one and a dark one."""
    clear(canvas)
    fire = skia.Image.fromarray(cv2.cvtColor(burning(t), cv2.COLOR_RGB2RGBA), colorType=skia.kRGBA_8888_ColorType)

    def scene(c: skia.Canvas) -> None:
        c.drawImage(fire, 0, 0)
        for twin in (BRIGHT, DARK):
            sparks(c, twin, t)

    shining(canvas, scene, GLOW)
