"""The serpent's body as lines in space: one long body wound round the egg with its tail, and three necks."""

import math

import numpy as np
from mathutils import Matrix, Vector

from film.solid.egg_view import egg_width, soft

TURNS = 3
UNEVEN = 0.16  # no two turns lie quite alike
THICK, NECK_THICK, TIP_THICK = 0.47, 0.40, 0.44
TOP, BOTTOM = 2.05, -2.15  # where the winding meets the egg, behind it
HELIX_POINTS, STEP = 400, 0.035
# The serpent lies this far off the shell before it tightens, and sags this much; second it begins, and seconds it takes.
SLACK, DROOP = 0.62, 0.34
TIGHTEN_AT, TIGHTEN_SECONDS = 1.0, 8.0
# The tail leaves the egg behind on the right and curls towards us.
TAIL = ((1.75, 1.45, -2.95), (2.95, 0.75, -3.30), (4.05, 0.05, -3.12), (4.85, -0.35, -2.35), (4.78, -0.45, -1.50),
        (4.15, -0.50, -1.28), (3.72, -0.62, -1.70), (3.98, -0.80, -2.12), (4.28, -0.95, -1.98))
TAIL_TAPER = 6.4
SWELL = 0.05
# Each neck is one sweep: it leaves this place behind the egg towards the second point, and comes to its head from straight
# below, as if from the point this far down the middle line of the head's own neck.
NECKS = {"bull": ((-0.9, 1.9, 1.75), (-2.6, 1.9, 1.5)),
         "god": ((0.1, 2.4, 1.0), (0.0, 2.3, 1.8)),
         "lion": ((0.9, 1.9, 1.75), (2.6, 1.9, 1.5))}
FROM_BELOW = 1.3
SWEEP = np.linspace(0, 1, 16)[:, None]

Tube = tuple[np.ndarray, np.ndarray, np.ndarray]
"""Middle line, thickness, and the direction in which the serpent's back looks."""


def through(points: np.ndarray, step: float = STEP) -> np.ndarray:
    """A smooth curve through the points with even steps."""
    p = np.vstack([2 * points[0] - points[1], points, 2 * points[-1] - points[-2]])
    a, b, c, d = p[:-3, None], p[1:-2, None], p[2:-1, None], p[3:, None]
    u = np.linspace(0, 1, 24, endpoint=False)[None, :, None]
    curve = b + 0.5 * u * (c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a)))
    curve = np.vstack([curve.reshape(-1, 3), p[-2]])
    length = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(curve, axis=0), axis=1))])
    even = np.linspace(0, length[-1], int(length[-1] / step))
    return np.stack([np.interp(even, length, axis) for axis in curve.T], 1)


def tightness(t: float) -> float:
    return soft((t - TIGHTEN_AT) / TIGHTEN_SECONDS)


def winding(t: float) -> np.ndarray:
    """The turns round the egg, from the necks down. They lie on the shell once the serpent has tightened."""
    turn = np.linspace(math.pi, math.pi - TURNS * math.tau - 0.6, HELIX_POINTS)
    down = np.linspace(0, 1, HELIX_POINTS)
    touch = TOP + (BOTTOM - TOP) * down + UNEVEN * np.sin(turn * 0.77 + 0.6) * np.sin(math.pi * down)
    slope = np.gradient(egg_width(touch), touch)
    lean = 1 / np.sqrt(1 + slope ** 2)
    loose = (1 - tightness(t)) * np.sin(math.pi * np.clip(down * 1.05, 0, 1)) ** 0.5
    breath = 0.012 * math.sin(t * 1.5)
    away = THICK * 0.985 + breath + loose * SLACK * (0.75 + 0.25 * np.sin(turn * 0.63 + 0.4 * t))
    around = egg_width(touch) + away * lean
    height = touch - away * slope * lean - loose * DROOP * (0.6 + 0.4 * np.cos(turn)) - 0.07 * np.cos(turn)
    return np.stack([around * np.sin(turn), -around * np.cos(turn), height], 1)


def body(t: float) -> Tube:
    """The body from where the necks meet to the tip of the tail."""
    swing = np.linspace(0, 1, len(TAIL))[:, None] * np.array(
        [0.10 * math.sin(t * 0.7), 0.05 * math.sin(t * 0.5), 0.09 * math.sin(t * 0.9 + 1)])
    line = through(np.vstack([winding(t)[::8], np.array(TAIL) + swing]))
    left = np.linspace(np.linalg.norm(np.diff(line, axis=0), axis=1).sum(), 0, len(line))
    thick = THICK * np.clip(left / TAIL_TAPER, 0, 1) ** 0.75 + 0.012
    thick *= 1 + SWELL * np.sin(left * 0.31 + 0.8)
    outward = line * (1, 1, 0) + (0, 0, 0.25)
    outward /= np.linalg.norm(outward, axis=1, keepdims=True)
    on_tail = np.clip((TAIL_TAPER * 1.25 - left) / 2.5, 0, 1)[:, None]
    return line, thick, outward * (1 - on_tail) + np.array((0.0, -0.8, 0.6)) * on_tail


def neck(name: str, head: Matrix, top: float) -> Tube:
    """One neck, from behind the egg up to `top` inside its head."""
    below, begin, end = (np.array(head @ Vector((0, 0, z))) for z in (-FROM_BELOW, 0, top))
    start, towards = np.array(NECKS[name])
    back, u = 1 - SWEEP, SWEEP
    line = through(np.vstack([back ** 3 * start + 3 * back * back * u * towards + 3 * back * u * u * below + u ** 3 * begin, end]))
    thick = np.linspace(NECK_THICK, TIP_THICK, len(line))
    return line, thick, np.tile(head.to_3x3() @ Vector((0, -1, 0)), (len(line), 1))


def slid(t: float) -> float:
    """How far the skin has moved along the body: it crawls always, and more while it tightens."""
    return 0.10 * t + 2.6 * tightness(t)
