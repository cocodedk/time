"""How the light leaves the Moon in shot 9, crosses the board and becomes five days: plain numbers and times."""

import math

from ..scenes.motion import Path, along
from .board_moves import ease
from .board_view import View

MOON_DEEP = 12.5  # she hangs this far behind the board, just clear of the table
BEFORE_MOON = MOON_DEEP * 0.6  # how deep a sliver starts: between her and the board
LEAN = math.radians(14)  # how far the line between her light and dark sides leans
FULL_EDGE = 0.80  # where the shadow begins before the game, in parts of her radius to the right of her middle
GAME_SECONDS = 7  # shot 8, as SECONDS in board_game.py
PULL = 3.2  # seconds: shot 9 begins as shot 8 ends, and the camera draws back
SUNS = 5
FIRST_SLIVER, SLIVER_EVERY, SLIVER_WAY = 0.9, 1.12, 2.1  # seconds: first start, time between, time under way
SLIVER_LENGTH, SLIVER_POINTS, SLIVER_WIDTH = 0.26, 40, 9  # in parts of the way, points, pixels
LOST_LIGHT = 0.10  # how far each sliver moves the shadow's edge
EDGE_WAY = ((0, -74), (0.08, -45), (0.17, -12))  # when a sliver passes which angle of the shadow's edge
LEAVES = (0.28, 0.90, 0.48)  # when it leaves the Moon, and where, in parts of her radius from her middle
OVER = 1.3  # how high a sliver passes over the board: just clear of the pieces
SUN_X, SUN_STEP, SUN_Y = 610, 150, 330
Points = list[tuple[float, ...]]


def mix(a: float, b: float, x: float) -> float:
    """As in film/stage.py, which Blender cannot load."""
    return a + (b - a) * x


def game_moon(t: float, seconds: float) -> tuple[float, float, float]:
    """The Moon's place and radius in shot 8, in pixels: she rises."""
    way = t / seconds
    return mix(700, 760, way), mix(330, 275, way), 250


def game_view(t: float, seconds: float) -> View:
    way = t / seconds
    return View(mix(1060, 1035, way), mix(660, 645, way), mix(25, 17, way), mix(25, 22, way), mix(108, 116, way))


def drawn_back(t: float, before: tuple[float, ...], after: tuple[float, ...]) -> list[float]:
    """From what shot 8 would show if it went on to what shot 9 shows."""
    return [mix(old, new, ease(t / PULL)) for old, new in zip(before, after, strict=True)]


def days_view(t: float, seconds: float) -> View:
    way, before = t / seconds, game_view(GAME_SECONDS + t, GAME_SECONDS)
    after = mix(930, 905, way), 670, mix(17, 11, way), 23, mix(86, 89, way)
    return View(*drawn_back(t, (before.x, before.y, before.yaw, before.pitch, before.size), after))


def days_moon(t: float, seconds: float) -> tuple[float, float, float]:
    """The Moon's place and radius in shot 9, in pixels."""
    x, y, radius = drawn_back(t, game_moon(GAME_SECONDS + t, GAME_SECONDS), (mix(330, 312, t / seconds), 258, 190))
    return x, y, radius


def ages(t: float) -> list[float]:
    """How far each sliver is on its way: 0 as it leaves the Moon, 1 as it becomes a sun."""
    return [(t - FIRST_SLIVER - i * SLIVER_EVERY) / SLIVER_WAY for i in range(SUNS)]


def shadow_edge(t: float) -> float:
    """Where the Moon's shadow begins: every sliver takes a strip of her light along."""
    return FULL_EDGE - LOST_LIGHT * sum(ease(age / 0.35) for age in ages(t))


def born(age: float) -> float:
    """How far the sun at the end of the way has opened."""
    return ease((age - 0.93) / 0.35)


def sun_place(number: int) -> tuple[float, float]:
    return SUN_X + number * SUN_STEP, SUN_Y


def sliver_way(view: View, number: int, moon: tuple[float, float, float]) -> Path:
    """Down the shadow's edge on the Moon, over the board, and up to the sun's place: pixels, and how deep."""
    x, y, radius = moon
    edge = FULL_EDGE - LOST_LIGHT * (number + 0.5)
    down = []
    for at, angle in EDGE_WAY:
        right, up = edge * math.cos(math.radians(angle)), -math.sin(math.radians(angle))
        down.append((at, x + radius * (right * math.cos(LEAN) + up * math.sin(LEAN)),
                     y - radius * (up * math.cos(LEAN) - right * math.sin(LEAN)), BEFORE_MOON))
    touch = -2.6 + number * 1.25
    at, right, under = LEAVES
    return (*down, (at, x + right * radius, y + under * radius, BEFORE_MOON), (0.46, *view.spot(-3.9, 0.3, OVER + 0.3)),
            (0.66, *view.spot(touch, 0.1, OVER)), (1, *sun_place(number), 0))


def slivers(view: View, t: float, moon: tuple[float, float, float]) -> dict[int, Points]:
    """The slivers under way at t, each as points from its head to its tail: pixels, and how deep."""
    found = {}
    for i, age in enumerate(ages(t)):
        if 0 < age < 1 + SLIVER_LENGTH:
            path = sliver_way(view, i, moon)
            head, tail = min(1, age), max(0, age - SLIVER_LENGTH)
            found[i] = [along(path, mix(head, tail, k / (SLIVER_POINTS - 1))) for k in range(SLIVER_POINTS)]
    return found
