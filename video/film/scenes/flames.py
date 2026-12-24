"""Shot 5: one white flame becomes two, a clean bright one and a dark, smoking red one."""

from concurrent.futures import ThreadPoolExecutor
from functools import cache

import cv2
import numpy as np
import skia

from ..constants import CIRCLE_X
from ..stage import clear, ramp, with_alpha
from .fire import (
    BRIGHT,
    CELL,
    DARK,
    HIGH,
    LEFT,
    SMOKE,
    TOP,
    WIDE,
    Fire,
    Hearth,
    Places,
)
from .ink import shining

BASE_Y, APART = 790, 300
BIRTH_SECONDS = 1.0
SPLIT_START, SPLIT_SECONDS = 2.4, 4.6
# The dark twin wakes inside the bright one, just before they part.
DARK_START, DARK_SECONDS = 1.9, 1.2
# The sheets of fire that stand behind each other, back to front: seed, how far aside in pixels, half width in cells.
SHEETS = ((8, 0, 44), (3, -56, 27), (5, 54, 27), (12, 6, 22))
# The foot of a fire is cooler: by how much of the heat scale, up to this many pixels above its base.
COOL_FOOT, FOOT_HIGH = 0.9, 190
# Smoke is black among the flames and turns grey between these heights.
SMOKE_LIT = (180, 520)
GLOW = 0.4
# Colours by heat: how hot, and red, green, blue. All sheets add up.
Heats = tuple[tuple[float, tuple[int, int, int]], ...]
WHITE_FIRE: Heats = (
    (0, (0, 0, 0)), (0.12, (6, 14, 44)), (0.35, (54, 80, 146)), (0.6, (106, 124, 168)), (0.95, (168, 176, 192)))
RED_FIRE: Heats = ((0, (0, 0, 0)), (0.2, (20, 1, 2)), (0.5, (54, 3, 3)), (0.8, (82, 5, 4)), (1, (108, 12, 7)))
SMOKE_GREY: Heats = ((0, (0, 0, 0)), (1, (52, 44, 46)))
# How much of the light behind it smoke takes away.
SMOKE_THICK = 0.9
# Sparks are drawn as far as they fly in this many seconds.
STREAK = 0.012
SPARK_COLORS = {BRIGHT: 0xFFDCE8FF, DARK: 0xFFE0301A}


def places(aside: float, wide: float) -> Places:
    """The two hearths of one sheet over time. They start as one and part."""
    def hearths(t: float) -> tuple[Hearth, ...]:
        away = APART * ramp(t, SPLIT_START, SPLIT_SECONDS)
        return (Hearth(BRIGHT, CIRCLE_X - away + aside, BASE_Y, wide, ramp(t, 0, BIRTH_SECONDS)),
                Hearth(DARK, CIRCLE_X + away + aside, BASE_Y, wide, ramp(t, DARK_START, DARK_SECONDS)))
    return hearths


@cache
def sheets() -> list[Fire]:
    return [Fire(seed, places(aside, wide)) for seed, aside, wide in SHEETS]


@cache
def palette(heats: Heats) -> np.ndarray:
    """The colour of each heat from 0 to 255."""
    hot, colors = zip(*heats, strict=True)
    parts = [np.interp(np.linspace(0, 1, 256), hot, part) for part in zip(*colors, strict=True)]
    return np.dstack(parts).round().astype(np.uint8)


def burning(fires: list[Fire]) -> np.ndarray:
    """The light of all sheets, the back one first; the smoke of each dims what is behind it."""
    size = round(WIDE * CELL), round(HIGH * CELL)
    light = np.zeros((size[1], size[0], 3), np.uint8)
    height = BASE_Y - TOP - np.arange(size[1], dtype=np.float32)
    lit = np.interp(height, SMOKE_LIT, (0, 1)).astype(np.float32)[:, None]
    low = np.clip(1 - height / FOOT_HIGH, 0, 2)
    cool = (COOL_FOOT * low ** 1.5)[:, None, None]
    for fire in fires:
        gas = cv2.resize(fire.gas, size, interpolation=cv2.INTER_CUBIC)
        gas = cv2.convertScaleAbs(np.maximum(gas - cool, 0), alpha=255)
        clear_air = cv2.merge([cv2.convertScaleAbs(gas[..., SMOKE], alpha=-SMOKE_THICK, beta=255)] * 3)
        light = cv2.multiply(light, clear_air, scale=1 / 255)
        # Smoke only shows where nothing burns; inside a fire it is a shadow.
        seen_smoke = (cv2.subtract(gas[..., SMOKE], cv2.add(gas[..., DARK], gas[..., BRIGHT])) * lit).astype(np.uint8)
        for heat, heats in ((seen_smoke, SMOKE_GREY), (gas[..., DARK], RED_FIRE), (gas[..., BRIGHT], WHITE_FIRE)):
            light = cv2.add(light, cv2.LUT(cv2.merge([heat] * 3), palette(heats)))
    return light


def sparks(canvas: skia.Canvas, fire: Fire) -> None:
    """Small burning specks that the wind of one sheet carries up."""
    for x, y, left, life, heat in fire.sparks:
        if left > 0:
            drift = fire.wind[int(y) % HIGH, int(x) % WIDE] * STREAK
            canvas.drawLine(LEFT + x * CELL, TOP + y * CELL, LEFT + (x - drift[0]) * CELL, TOP + (y - drift[1]) * CELL, skia.Paint(
                Color=with_alpha(SPARK_COLORS[int(heat)], (left / life) ** 0.7), StrokeWidth=0.6 + 0.6 * life,
                StrokeCap=skia.Paint.kRound_Cap, AntiAlias=True))


def twin_flames(canvas: skia.Canvas, t: float, seconds: float) -> None:
    """One tall flame parts into a bright one and a dark one."""
    clear(canvas)
    with ThreadPoolExecutor(len(SHEETS)) as pool:
        fires = list(pool.map(lambda fire: fire.at(t), sheets()))
    light = cv2.cvtColor(burning(fires), cv2.COLOR_RGB2RGBA)

    def scene(c: skia.Canvas) -> None:
        c.drawImage(skia.Image.fromarray(light, colorType=skia.kRGBA_8888_ColorType), LEFT, TOP)
        for fire in fires:
            sparks(c, fire)

    shining(canvas, scene, GLOW)
