"""The sun of shot 18, as large as the shared circle: a boiling surface, a darker limb and a thin white corona."""

import math
from functools import cache

import cv2
import numpy as np
import skia
from scipy import fft

from ..constants import CIRCLE_R
from ..stage import SMOOTH

SEED = 18
# The surface is a square of noise, wrapped over the near half of a ball. Its waves drift, so it boils. Three sizes of
# wave, in noise pixels: the bright threads, the fine grain, and the large lighter and darker regions.
GRID = 1024
THREAD, THREAD_SPREAD = 26.0, 0.75
GRAIN, GRAIN_SPREAD = 8.0, 0.5
REGION, REGION_SPREAD, REGION_SHARE = 210.0, 0.6, 0.9
BOIL = 0.13
SPIN = 0.012
LIMB = 0.54
# How bright a place is, from 0 to 1, and its colour (red, green, blue).
HEAT = (0.0, 0.3, 0.52, 0.72, 0.88, 1.0)
HEAT_COLORS = ((255, 158, 24), (255, 208, 84), (255, 234, 142), (255, 247, 194), (255, 252, 232), (255, 255, 253))

# The corona is worked out in rows of angle and columns of distance, then bent around the sun.
REACH = 1.75
ANGLES, STEPS = 1440, 320
STREAMERS = 110
CORONA_NEAR, CORONA_FAR = (255, 236, 176), (226, 234, 255)


def band(pace: np.ndarray, size: float, spread: float) -> np.ndarray:
    """The strength of waves about `size` long, scaled so that together they swing by 1."""
    strength = np.exp(-(np.log(pace * size) / spread) ** 2) / pace
    return strength / np.sqrt((strength ** 2).sum())


@cache
def waves() -> tuple[np.ndarray, np.ndarray]:
    """The strength (with a random phase) of every wave in the surface, and how fast each one drifts."""
    rng = np.random.default_rng(SEED)
    steps = np.fft.fftfreq(GRID)
    pace = np.maximum(np.hypot(steps[:, None], steps[None, :]), 1 / GRID)
    phase, other_phase = np.exp(1j * rng.uniform(0, math.tau, (2, GRID, GRID)))
    blots = band(pace, GRAIN, GRAIN_SPREAD) + REGION_SHARE * band(pace, REGION, REGION_SPREAD)
    strength = band(pace, THREAD, THREAD_SPREAD) * phase + blots * other_phase
    drift = rng.normal(0, BOIL, pace.shape) * np.sqrt(pace * THREAD)
    return (strength * GRID * GRID).astype(np.complex64), drift.astype(np.float32)


@cache
def ball() -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """For every pixel of the disc: its place in the noise (x, y), how squarely it faces us, and the disc's edge."""
    side = 2 * CIRCLE_R + 4
    steps = (np.arange(side, dtype=np.float32) + 0.5 - side / 2) / CIRCLE_R
    x, y = np.meshgrid(steps, steps)
    away = np.hypot(x, y)
    inside = np.minimum(away, 0.9995)
    stretch = np.arcsin(inside) / np.maximum(inside, 1e-6) * GRID / math.pi
    facing = np.sqrt(1 - inside ** 2)
    edge = np.clip((1 - away) * CIRCLE_R + 0.5, 0, 1)
    return x * stretch, y * stretch, facing, edge


@cache
def heat_table() -> np.ndarray:
    """The colour of each of 256 levels of brightness."""
    level = np.linspace(0, 1, 256)
    return np.stack([np.interp(level, HEAT, channel) for channel in zip(*HEAT_COLORS, strict=True)],
                    axis=1).astype(np.uint8)


def surface(t: float) -> np.ndarray:
    """The disc's pixels: a net of white-hot threads over a grainy glow, dimmer towards the limb."""
    strength, drift = waves()
    noise = fft.ifft2(strength * np.exp(1j * drift * t))
    x, y, facing, edge = ball()
    turned = x + GRID / 2 + SPIN * t * GRID / math.pi
    fields = cv2.remap(np.dstack([noise.real, noise.imag]).astype(np.float32), turned, y + GRID / 2,
                       cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    threads, blots = np.exp(-2.2 * np.abs(fields[:, :, 0])), fields[:, :, 1]
    level = (0.68 + 0.32 * threads + 0.08 * blots) * (1 - LIMB * (1 - facing) ** 0.8)
    rgba = np.empty((*level.shape, 4), np.uint8)
    rgba[:, :, :3] = heat_table()[(np.clip(level, 0, 1) * 255).astype(np.uint8)] * edge[:, :, None]
    rgba[:, :, 3] = edge * 255
    return rgba


@cache
def ripples() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """How strong, how fast and from where each ripple runs around the corona."""
    rng = np.random.default_rng(SEED)
    strength = rng.normal(0, 1, STREAMERS) / np.arange(1, STREAMERS + 1) ** 0.6
    return (strength / np.sqrt((strength ** 2).sum()), rng.normal(0, 0.35, STREAMERS),
            rng.uniform(0, math.tau, STREAMERS))


def corona(t: float) -> np.ndarray:
    """A thin bright skin of light, and fine streamers that thin out into the dark."""
    strength, speed, phase = ripples()
    angle = np.linspace(0, math.tau, ANGLES, endpoint=False)[:, None]
    ripple = (strength * np.cos(angle * np.arange(1, STREAMERS + 1) + phase + speed * t)).sum(axis=1)[:, None]
    streamer = np.exp(0.38 * ripple)
    out = np.linspace(0, REACH - 1, STEPS)[None, :]
    ending = np.clip((REACH - 1 - out) / (REACH - 1), 0, 1) ** 2
    skin = 0.8 * np.exp(-out / 0.022)
    veil = 0.3 * streamer * np.exp(-out / (0.13 * streamer)) * ending
    light = skin[:, :, None] * np.array(CORONA_NEAR) + veil[:, :, None] * np.array(CORONA_FAR)
    return np.clip(light, 0, 255).astype(np.float32)


@cache
def around() -> tuple[np.ndarray, np.ndarray]:
    """For every pixel of the corona's square: its column (distance) and row (angle) in the corona's table."""
    side = round(2 * CIRCLE_R * REACH)
    steps = (np.arange(side, dtype=np.float32) + 0.5 - side / 2) / CIRCLE_R
    x, y = np.meshgrid(steps, steps)
    distance = (np.hypot(x, y) - 1) / (REACH - 1) * (STEPS - 1)
    row = (np.arctan2(y, x) % math.tau) / math.tau * ANGLES
    return np.clip(distance, 0, STEPS - 1).astype(np.float32), row.astype(np.float32)


def draw_square(canvas: skia.Canvas, rgba: np.ndarray, x: float, y: float, blend: skia.BlendMode) -> None:
    """Draws premultiplied pixels with their middle at (x, y)."""
    image = skia.Image.fromarray(rgba, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)
    canvas.drawImage(image, x - image.width() / 2, y - image.height() / 2, SMOOTH, skia.Paint(BlendMode=blend))


def draw_sun(canvas: skia.Canvas, x: float, y: float, t: float) -> None:
    """The sun with its middle at (x, y)."""
    light = cv2.remap(corona(t), *around(), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    halo = np.zeros((*light.shape[:2], 4), np.uint8)
    halo[:, :, :3] = light
    draw_square(canvas, halo, x, y, skia.BlendMode.kPlus)
    draw_square(canvas, surface(t), x, y, skia.BlendMode.kSrcOver)
