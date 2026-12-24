"""The sun of shot 18, low over the earth: too bright to have a surface, in its own glare, behind a hazy, curved horizon."""

import math
from functools import cache

import cv2
import numpy as np

from ..constants import CIRCLE_R, CIRCLE_X, HEIGHT, WIDTH

# The light at each distance from the sun's middle (1 is its edge). The disc is DISC times too bright for the film, so it
# turns white; only its rim, which is dimmer, keeps a little colour (red, green, blue).
DISC, LIMB, SOFT_EDGE = 5.5, 0.35, 0.006
RIM_COLOR, RIM_NARROW = np.array([1.0, 0.70, 0.40]), 30
# The glare round it: how strong, and in how many radii it fades. The middle one breaks up into fine streamers.
SKIN, CORONA, VEIL = (1.5, 0.035), (0.36, 0.16), (0.10, 0.8)
SKIN_COLOR, GLARE_COLOR = np.array([1.0, 0.94, 0.84]), np.array([0.95, 0.97, 1.0])
REACH, STEPS = 6, 12000

# The streamers: so many waves run round the sun, each at its own pace.
SEED, WAVES, ANGLES = 18, 140, 4096
STREAMER_DEPTH, STREAMER_PACE = 0.26, 0.25

# The horizon in pixels: its highest point, how round the earth is, and how softly its edge ends.
CREST, EARTH_R, EARTH_EDGE = 846, 15400, 2.5
# Haze takes light from the sun near the horizon: how much, and over how many pixels. It takes all colours alike.
AIR, AIR_DEEP = 2.4, 95
# The air shines along the horizon: how strong and how deep, first a thin line and then a haze. The shine thins out
# sideways from the sun, down to EVERYWHERE of it, and comes and goes with the sun over TWILIGHT pixels.
LINE, HAZE = (2.2, 5), (0.5, 46)
LINE_COLOR, HAZE_COLOR = np.array([1.0, 0.97, 0.93]), np.array([0.46, 0.66, 1.0])
SIDEWAYS, EVERYWHERE, TWILIGHT = 430, 0.05, 210
BELOW = 4


def fading(strength_and_reach: tuple[float, float], away: np.ndarray) -> np.ndarray:
    strength, reach = strength_and_reach
    return strength * np.exp(-away / reach)


@cache
def profile() -> tuple[np.ndarray, np.ndarray]:
    """The sun's light, and its corona's, at STEPS distances from its middle to REACH radii."""
    away = np.linspace(0, REACH, STEPS)
    inside, outside = np.minimum(away, 1), np.maximum(away - 1, 0)
    limb = 1 - LIMB * (1 - np.sqrt(1 - inside ** 2))
    color = 1 - (inside ** RIM_NARROW)[:, None] * (1 - RIM_COLOR)
    shown = np.clip((1 - away) / SOFT_EDGE + 0.5, 0, 1)[:, None]
    glare = fading(SKIN, outside)[:, None] * SKIN_COLOR + fading(VEIL, outside)[:, None] * GLARE_COLOR
    light = DISC * limb[:, None] * color * shown + glare
    corona = fading(CORONA, outside)[:, None] * GLARE_COLOR * (1 - shown)
    return light.astype(np.float32), corona.astype(np.float32)


def streamers(t: float) -> np.ndarray:
    """How strong the corona is in each of ANGLES directions."""
    rng = np.random.default_rng(SEED)
    count = np.arange(1, WAVES + 1)
    strength = rng.normal(0, 1, WAVES) / np.sqrt(count)
    phase, pace = rng.uniform(0, math.tau, WAVES), rng.normal(0, STREAMER_PACE, WAVES)
    angle = np.linspace(0, math.tau, ANGLES, endpoint=False)[:, None]
    ripple = (strength * np.cos(angle * count + phase + pace * t)).sum(axis=1) / np.linalg.norm(strength)
    return np.exp(STREAMER_DEPTH * ripple).astype(np.float32)


@cache
def above_horizon() -> np.ndarray:
    """How many pixels each place of the screen lies above the horizon."""
    bend = (np.arange(WIDTH, dtype=np.float32) - CIRCLE_X) ** 2 / (2 * EARTH_R)
    return CREST + bend[None, :] - np.arange(HEIGHT, dtype=np.float32)[:, None]


@cache
def air() -> np.ndarray:
    """How much of the sun's light comes through the air at each place; none through the earth."""
    above = above_horizon()[:, :, None]
    return (np.exp(-fading((AIR, AIR_DEEP), np.maximum(above, 0))) * np.clip(above / EARTH_EDGE + 0.5, 0, 1)).astype(np.float32)


@cache
def shining_air() -> np.ndarray:
    """The light along the horizon, as it is right above the sun."""
    above = above_horizon()
    up = np.maximum(above, 0)
    light = fading(LINE, up)[:, :, None] * LINE_COLOR + fading(HAZE, up)[:, :, None] * HAZE_COLOR
    return (light * np.exp(np.minimum(above, 0) / BELOW)[:, :, None]).astype(np.float32)


def sunlight(x: float, y: float, t: float) -> tuple[np.ndarray, np.ndarray]:
    """The light on the whole screen (red, green, blue, 0 to 1) with the sun's middle at (x, y), and what hides the stars."""
    away, angle = cv2.cartToPolar(*np.meshgrid(np.arange(WIDTH, dtype=np.float32) - x,
                                               np.arange(HEIGHT, dtype=np.float32) - y))
    step = np.minimum(away * (STEPS / (REACH * CIRCLE_R)), STEPS - 1).astype(np.int32)
    ray = (angle * (ANGLES / math.tau)).astype(np.int32) % ANGLES
    direct, corona = profile()
    light = (direct[step] + corona[step] * streamers(t)[ray][:, :, None]) * air()
    risen = np.clip((CREST - (y - CIRCLE_R)) / TWILIGHT + 1, 0, 1) ** 2
    beside = EVERYWHERE + (1 - EVERYWHERE) * np.exp(-np.abs(np.arange(WIDTH) - x) / SIDEWAYS)
    light += shining_air() * (risen * beside).astype(np.float32)[None, :, None]
    return 1 - np.exp(-light), (away < CIRCLE_R) | (above_horizon() < 0)
