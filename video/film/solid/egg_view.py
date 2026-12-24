"""Where the egg and the serpent stand and how the camera moves: shared by Blender and the drawn scenes.

One unit is UNIT pixels at zoom 1. x goes right, y away from us and z up; the origin is the middle of the egg."""

import numpy as np

UNIT = 100
EGG_DOWN = 0.25  # the egg's middle hangs this far below the shared circle's
HALF_WIDTH, HALF_HEIGHT = 2.9, 3.57
FULLER_BELOW = 0.13

OPENS = 8.0  # the second of shot 19 at which the egg breaks open; the music strikes there

# Shot 1 creeps towards the egg; shot 2 draws back until the whole serpent is in view, then all but stands still.
PUSH = (0.96, 0.006)
# It begins where shot 1 ends, and rises a little to give the heads room.
DRAW_BACK, DRAW_BACK_SECONDS, DRIFT, RISE = (0.996, 0.895), 4.6,0.0015, 0.35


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


def rise(t: float) -> float:
    """How far the camera has risen in shots 2 and 3."""
    return RISE * soft(t / DRAW_BACK_SECONDS)


def egg_width(z: np.ndarray) -> np.ndarray:
    """The egg's radius at height z; it is fuller below."""
    u = np.clip(z / HALF_HEIGHT, -1, 1)
    return HALF_WIDTH * np.sqrt(1 - u * u) * (1 - FULLER_BELOW * u)
