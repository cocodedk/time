"""Real moving fire: hot gas on a grid of air that rises, whirls and burns out, and the sparks it carries."""

import math
from collections.abc import Callable
from typing import NamedTuple

import cv2
import numpy as np
from scipy import fft

from ..constants import FPS

# The piece of the picture the air fills, in pixels, and how many pixels go to one cell of the grid.
CELL, LEFT, TOP, WIDE, HIGH = 2.5, 320, -120, 512, 400
STEPS = 2
STEP = 1 / FPS / STEPS
# How hard heat rises, how strongly small whirls are kept alive, how fast the air slows, and how much burning gas swells.
RISE, WHIRL, DRAG, SWELL = 420, 5.5, 0.35, 3.4
WHIRL_SIZE, SPREADING, SMOKE_RISE = 1.5, 0.42, 0.12
# How much heat and smoke fade in a second, how much faster in thin places, and how far around a place counts for that.
BURN, THIN, NEAR = np.array([0.56, 0.60, 0.24], np.float32), 2.0, 7
# The draught over a hearth: its speed, half width and height, and how firmly it holds the air up and sideways.
DRAUGHT, DRAUGHT_WIDE, DRAUGHT_HIGH, HOLD_UP, HOLD_ASIDE = 300, 80, 110, 6.0, 2.4
# Gusts and threads of heat are sums of waves: strength, length of the longest, how much shorter each next one is, speed.
GUST, GUST_WAVE, GUST_FINER, GUST_PACE = 640, 0.06, 1.35, 5.5
THREAD_WAVE, THREAD_FINER, THREAD_PACE = 0.16, 1.38, 5
WAVES, EDGE = 6, 24
# A hearth is a bowl: how thick its rim is, and how much higher it stands at half its width than in the middle.
HEARTH_DEEP, BOWL = 7, 15
SPARKS, SPARK_LIFE, SPARK_HEIGHT = 12, (0.7, 2.2), 20
BRIGHT, DARK, SMOKE = range(3)


class Hearth(NamedTuple):
    """A place that burns: which heat it gives, its middle in pixels, half width in cells, and strength from 0 to 1."""

    heat: int
    x: float
    y: float
    wide: float
    strength: float


Places = Callable[[float], tuple[Hearth, ...]]


def slope(field: np.ndarray, across: int) -> np.ndarray:
    """How fast a field changes from cell to cell, to the right (1) or downwards (0)."""
    return cv2.Sobel(field, cv2.CV_32F, across, 1 - across, scale=1 / 8)


class Fire:
    """One sheet of fire at one moment. `at` runs it on; the same moment always looks the same."""

    def __init__(self, seed: int, places: Places) -> None:
        self.seed, self.places = seed, places
        ky, kx = fft.fftfreq(HIGH).astype(np.float32)[:, None], fft.rfftfreq(WIDE).astype(np.float32)[None]
        far = np.sqrt(kx * kx + ky * ky)
        far[0, 0] = 1
        self.across, self.down, self.spread = kx / far, ky / far, -1j / (math.tau * far)
        self.y, self.x = np.mgrid[:HIGH, :WIDE].astype(np.float32)
        rim = np.minimum(np.minimum(self.x, WIDE - 1 - self.x), np.minimum(self.y, HIGH - 1 - self.y)) / EDGE
        self.calm = np.clip(rim, 0, 1)[..., None] ** 0.25
        self.start()

    def start(self) -> None:
        """Back to still, cold air."""
        self.step = 0
        self.wind = np.zeros((HIGH, WIDE, 2), np.float32)
        self.gas = np.zeros((HIGH, WIDE, 3), np.float32)
        self.rng = np.random.default_rng(self.seed)
        # The threads and the gusts of each fire keep their own time, so that the twins never look alike.
        kinds = (2, SMOKE, WAVES)
        self.beat, self.pace = self.rng.uniform(0, math.tau, kinds), self.rng.uniform(0.7, 1.3, kinds)
        # Each spark: x, y, seconds left, its whole life, and the heat it came from.
        self.sparks = np.zeros((SPARKS, 5))

    def carried(self, field: np.ndarray) -> np.ndarray:
        """The field after the wind has blown it one step on."""
        return cv2.remap(field, self.x - STEP * self.wind[..., 0], self.y - STEP * self.wind[..., 1], cv2.INTER_CUBIC,
                         borderMode=cv2.BORDER_REPLICATE)

    def feed(self, t: float, hearth: Hearth) -> None:
        """Lights one hearth: threads of new heat at the foot of the fire, and the draught that pulls them up."""
        x, y = (hearth.x - LEFT) / CELL, (hearth.y - TOP) / CELL
        aside, up = self.x[0] - x, self.y[:, :1]
        threads, gust = np.zeros_like(aside), np.zeros_like(up)
        (thread_pace, gust_pace), (thread_beat, gust_beat) = self.pace[:, hearth.heat], self.beat[:, hearth.heat]
        for i in range(WAVES):
            thread = aside * THREAD_WAVE * THREAD_FINER ** i + t * THREAD_PACE
            threads += np.sin(thread * thread_pace[i] + thread_beat[i]) / (i + 2)
            wave = up * GUST_WAVE * gust_pace[i] + t * GUST_PACE
            gust += np.sin(wave * GUST_FINER ** i + gust_beat[i]) / (i + 1)
        rows = np.s_[round(y - 2 * HEARTH_DEEP - 2 * BOWL):round(y + 2 * HEARTH_DEEP) + 1]
        foot = np.exp(-(aside / hearth.wide) ** 2 - ((up[rows] - y + BOWL * (aside / hearth.wide) ** 2) / HEARTH_DEEP) ** 2)
        foot = np.clip(1.3 * foot - 0.1, 0, 1) * hearth.strength
        new = [(hearth.heat, 0.72 + 0.42 * threads)] + [(SMOKE, 0.7 - 0.8 * threads)] * (hearth.heat == DARK)
        for channel, amount in new:
            self.gas[rows][..., channel] = np.maximum(self.gas[rows][..., channel], foot * np.clip(amount, 0, 1))
        lift = hearth.strength * np.clip((y + 8 - up) / DRAUGHT_HIGH, 0, 1) * np.exp(-(aside / DRAUGHT_WIDE) ** 2)
        self.wind[..., 0] += STEP * lift * (GUST * gust - HOLD_ASIDE * self.wind[..., 0])
        self.wind[..., 1] -= STEP * lift * HOLD_UP * (self.wind[..., 1] + DRAUGHT)

    def push(self) -> None:
        """Heat lifts the air, and small whirls get back the strength the grid takes from them."""
        u, v = self.wind[..., 0], self.wind[..., 1]
        curl = cv2.GaussianBlur(slope(v, 1) - slope(u, 0), (0, 0), WHIRL_SIZE)
        size = cv2.GaussianBlur(np.abs(curl), (0, 0), WHIRL_SIZE)
        nx, ny = slope(size, 1), slope(size, 0)
        pull = STEP * WHIRL * curl / (np.sqrt(nx * nx + ny * ny) + 1e-2)
        u += ny * pull
        v -= nx * pull + STEP * RISE * self.gas @ np.array([1, 1, SMOKE_RISE], np.float32)

    def settle(self, heat: np.ndarray) -> None:
        """Lets the air swell where it burns, and takes out every other push that would squeeze it."""
        u, v, swell = (fft.rfft2(field, workers=2) for field in (self.wind[..., 0], self.wind[..., 1], SWELL * heat))
        squeeze = u * self.across + v * self.down - swell * self.spread
        self.wind = np.dstack([fft.irfft2(w - squeeze * k, s=(HIGH, WIDE), workers=2)
                               for w, k in ((u, self.across), (v, self.down))]) * self.calm * (1 - DRAG * STEP)

    def fly(self, hearths: tuple[Hearth, ...]) -> None:
        """Sparks go with the wind; one that has gone out starts again from a hearth, some time later."""
        for i, spark in enumerate(self.sparks):
            hearth = hearths[i % len(hearths)]
            if spark[2] > 0:
                x, y = np.clip(spark[:2], 0, (WIDE - 1, HIGH - 1)).astype(int)
                spark[:2] += STEP * self.wind[y, x]
                spark[2] -= STEP
            elif self.rng.random() < STEP * hearth.strength:
                life = self.rng.uniform(*SPARK_LIFE)
                x = (hearth.x - LEFT) / CELL + self.rng.normal(0, hearth.wide / 2)
                spark[:] = x, (hearth.y - TOP) / CELL - SPARK_HEIGHT, life, life, hearth.heat

    def at(self, t: float) -> "Fire":
        """The fire at time `t`: `gas` holds the bright heat, the dark heat and the smoke of every cell."""
        wanted = round(t * FPS) * STEPS
        if wanted < self.step:
            self.start()
        while self.step < wanted:
            self.step += 1
            gas, self.wind = cv2.GaussianBlur(self.carried(self.gas), (3, 3), SPREADING), self.carried(self.wind)
            heat = np.maximum(gas[..., BRIGHT], gas[..., DARK])
            thin = np.clip(1 - 1.4 * cv2.GaussianBlur(heat, (0, 0), NEAR), 0, 1)[..., None]
            self.gas = np.clip(gas - BURN * STEP * (1 + THIN * thin), 0, 1)
            hearths = self.places(self.step * STEP)
            for hearth in hearths:
                self.feed(self.step * STEP, hearth)
            self.push()
            self.settle(heat)
            self.fly(hearths)
        return self
