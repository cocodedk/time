"""Where the egg and the serpent stand and how the camera moves: shared by Blender and by the lines drawn on top.

One unit is UNIT pixels at zoom 1. x goes right, y away from us and z up; the origin is the middle of the egg."""

import math

import numpy as np

UNIT = 100
EGG_DOWN = 0.25  # the egg's middle hangs this far below the shared circle's
HALF_WIDTH, HALF_HEIGHT = 2.9, 3.57
FULLER_BELOW = 0.13

OPENS = 8.0  # the second of shot 19 at which the egg breaks open; the music strikes there

# Shot 1 creeps towards the egg; shot 2 draws back until the whole serpent is in view, then all but stands still.
PUSH = (0.96, 0.006)
DRAW_BACK, DRAW_BACK_SECONDS, DRIFT = (1.10, 1.0), 5.5, 0.0015
# The tips of the serpent's three necks, where the drawn heads sit.
NECK_TIPS = {"bull": (-3.74, 3.02), "man": (0.0, 3.5), "lion": (3.74, 2.98)}


def soft(x: float) -> float:
    """0 to 1 with a soft start and stop."""
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def mix(a: float, b: float, x: float) -> float:
    return a + (b - a) * x


def push(t: float) -> float:
    """The zoom of shots 1 and 19."""
    return PUSH[0] + PUSH[1] * t


def draw_back(t: float) -> float:
    """The zoom of shots 2 and 3."""
    return mix(*DRAW_BACK, soft(t / DRAW_BACK_SECONDS)) - DRIFT * t


def egg_width(z: np.ndarray) -> np.ndarray:
    """The egg's radius at height z; it is fuller below."""
    u = np.clip(z / HALF_HEIGHT, -1, 1)
    return HALF_WIDTH * np.sqrt(1 - u * u) * (1 - FULLER_BELOW * u)


def sway(name: str, t: float) -> tuple[float, float]:
    """How far a head and the tip of its neck have swung from their place."""
    phase = {"bull": 0.0, "man": 1.9, "lion": 3.4}[name]
    return 0.07 * math.sin(t * 0.62 + phase), 0.045 * math.sin(t * 0.83 + phase * 1.7)
