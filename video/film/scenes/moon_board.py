"""The Egyptian board: three rows of ten squares on a box, seen in perspective and drawn in gold."""

import math
from collections.abc import Iterable
from dataclasses import dataclass
from functools import cache

import skia

from ..constants import DEEP_GOLD, GOLD, PALE_GOLD
from ..stage import with_alpha

COLUMNS, ROWS = 10, 3
HALF_LENGTH, HALF_WIDTH = COLUMNS / 2, ROWS / 2
RIM, BOX_HEIGHT = 0.28, 1.28
INSET = 0.07  # the gap between a square's outline and its neighbour
DARK_WOOD, LIT_WOOD, MOONLIT_WOOD = 0xFF0C0806, 0xFF4A2E12, 0xFF7A5222
PETALS = 26  # lotus petals along the front of the box
PETAL_FOOT, PETAL_HEIGHT = -0.70, 0.52
GROOVES, BAR_STEP = (-0.14, -0.72, -0.82, -1.14), 0.2
Spot = tuple[float, float, float]


@dataclass(frozen=True)
class View:
    """A camera that looks down at the board: turned by `yaw` and `pitch`, with the board's middle at (x, y)."""

    x: float
    y: float
    yaw: float
    pitch: float
    size: float  # screen pixels for each square's side at the middle of the board
    distance: float = 17

    def spot(self, x: float, y: float, z: float) -> tuple[float, float]:
        """Where a point lands on the screen. x runs along the board, y up, z away from us."""
        turn, tip = math.radians(self.yaw), math.radians(self.pitch)
        right, away = x * math.cos(turn) + z * math.sin(turn), z * math.cos(turn) - x * math.sin(turn)
        up, deep = y * math.cos(tip) + away * math.sin(tip), away * math.cos(tip) - y * math.sin(tip)
        scale = self.size * self.distance / (self.distance + deep)
        return self.x + right * scale, self.y - up * scale

    def depth(self, x: float, z: float) -> float:
        """How far behind the board's middle a point on it lies."""
        turn = math.radians(self.yaw)
        return z * math.cos(turn) - x * math.sin(turn)

    def scale(self, x: float, z: float) -> float:
        """Screen pixels for one square's side at this point of the board."""
        return self.size * self.distance / (self.distance + self.depth(x, z) * math.cos(math.radians(self.pitch)))

    def path(self, lines: Iterable[Iterable[Spot]], closed: bool = False) -> skia.Path:
        made = skia.Path()
        for line in lines:
            made.addPoly([skia.Point(*self.spot(*p)) for p in line], closed)
        return made


def square_centre(number: int) -> tuple[float, float]:
    """x and z of a square; the way runs 1 to 10, back 11 to 20, and on 21 to 30."""
    row, column = divmod(number - 1, COLUMNS)
    column = COLUMNS - 1 - column if row == 1 else column
    return column + 0.5 - HALF_LENGTH, HALF_WIDTH - row - 0.5


def arc(x: float, z: float, wide: float, high: float, start: float = 0, end: float = 360) -> list[tuple[float, float]]:
    steps = 20
    angles = [math.radians(start + (end - start) * i / steps) for i in range(steps + 1)]
    return [(x + wide * math.cos(a), z + high * math.sin(a)) for a in angles]


@cache
def signs() -> dict[int, list[list[tuple[float, float]]]]:
    """What is drawn in the special squares, each in a box from -0.5 to 0.5."""
    waves = [[(-0.32 + 0.08 * i, z + (0.05 if i % 2 else -0.05)) for i in range(9)] for z in (-0.2, 0, 0.2)]
    return {
        15: [arc(0, 0.17, 0.11, 0.16, -80, 260), [(0, 0.02), (0, -0.34)], [(-0.2, -0.02), (0.2, -0.02)]],
        26: [arc(0, -0.2, 0.13, 0.15), [(0, -0.05), (0, 0.34)], [(-0.13, 0.2), (0.13, 0.2)],
             [(-0.09, 0.28), (0.09, 0.28)]],
        27: waves,
        28: [[(x, -0.25), (x, 0.25)] for x in (-0.18, 0, 0.18)],
        29: [[(x, -0.25), (x, 0.25)] for x in (-0.1, 0.1)],
        30: [arc(0, 0, 0.25, 0.25), arc(0, 0, 0.06, 0.06)],
    }


@cache
def petal() -> list[tuple[float, float]]:
    """A pointed lotus petal: across from -1 to 1, and up from its foot."""
    return [(math.sin(math.pi * k / 12), PETAL_HEIGHT * (1 - abs(k - 12) / 12) ** 0.75) for k in range(25)]


def outline(half_long: float, half_wide: float, y: float) -> list[Spot]:
    return [(-half_long, y, -half_wide), (half_long, y, -half_wide), (half_long, y, half_wide),
            (-half_long, y, half_wide)]


def stroke(canvas: skia.Canvas, path: skia.Path, width: float, color: int = GOLD, alpha: float = 1,
           blur: float = 0) -> None:
    canvas.drawPath(path, skia.Paint(
        Style=skia.Paint.kStroke_Style, StrokeWidth=width, Color=with_alpha(color, alpha), AntiAlias=True,
        StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join,
        BlendMode=skia.BlendMode.kPlus if blur else skia.BlendMode.kSrcOver,
        MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur) if blur else None))


def draw_box(canvas: skia.Canvas, view: View) -> None:
    """The box's long front, with a row of lotus petals and the grooves below it."""
    long, wide = HALF_LENGTH + RIM, HALF_WIDTH + RIM
    front = [(-long, 0, -wide), (long, 0, -wide), (long, -BOX_HEIGHT, -wide), (-long, -BOX_HEIGHT, -wide)]
    face = view.path([front], True)
    shader = skia.GradientShader.MakeLinear(
        [skia.Point(*view.spot(*front[0])), skia.Point(*view.spot(*front[3]))], [LIT_WOOD, DARK_WOOD])
    canvas.drawPath(face, skia.Paint(Shader=shader, AntiAlias=True))
    stroke(canvas, view.path([[(-long, y, -wide), (long, y, -wide)] for y in GROOVES]), 1.6, DEEP_GOLD)
    petals, veins, step = [], [], 2 * long / PETALS
    for i in range(PETALS):
        middle = -long + (i + 0.5) * step
        petals.append([(middle + a * step * 0.46, PETAL_FOOT + b, -wide) for a, b in petal()])
        veins.append([(middle + a * step * 0.2, PETAL_FOOT + b * 0.85, -wide) for a, b in petal()])
    stroke(canvas, view.path(petals), 1.6, GOLD, 0.8)
    stroke(canvas, view.path(veins), 1.1, DEEP_GOLD, 0.9)
    bars = [[(-long + BAR_STEP * i, -0.87, -wide), (-long + BAR_STEP * i, -1.09, -wide)]
            for i in range(1, int(2 * long / BAR_STEP) + 1)]
    stroke(canvas, view.path(bars), 1.2, DEEP_GOLD, 0.8)
    stroke(canvas, face, 2.4, GOLD, 0.95)


def draw_top(canvas: skia.Canvas, view: View, moon_x: float, lit: dict[int, float]) -> None:
    """The playing side: squares, signs, the Moon's light from the left, and the squares that glow (`lit`)."""
    long, wide = HALF_LENGTH + RIM, HALF_WIDTH + RIM
    top = view.path([outline(long, wide, 0)], True)
    near = view.spot(moon_x, 0, HALF_WIDTH)
    shader = skia.GradientShader.MakeRadial(near, view.size * 7.5, [MOONLIT_WOOD, LIT_WOOD, DARK_WOOD], [0, 0.35, 1])
    canvas.drawPath(top, skia.Paint(Shader=shader, AntiAlias=True))
    squares, half = [], 0.5 - INSET
    for number in range(1, COLUMNS * ROWS + 1):
        x, z = square_centre(number)
        face = [(x + a * half, 0, z + b * half) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        squares.append(face)
        shine = lit.get(number, 0)
        fill = with_alpha(GOLD, 0.6 * shine) if shine > 0 else 0x70060402
        canvas.drawPath(view.path([face], True), skia.Paint(Color=fill, AntiAlias=True))
    drawn = view.path(squares, True)
    stroke(canvas, drawn, 9, GOLD, 0.16, blur=7)
    stroke(canvas, drawn, 2.0)
    marks = [[(square_centre(n)[0] + a, 0, square_centre(n)[1] + b) for a, b in line]
             for n, lines in signs().items() for line in lines]
    stroke(canvas, view.path(marks), 2.6, PALE_GOLD)
    stroke(canvas, view.path([outline(HALF_LENGTH + 0.08, HALF_WIDTH + 0.08, 0)], True), 1.4, DEEP_GOLD)
    stroke(canvas, top, 7, GOLD, 0.2, blur=6)
    stroke(canvas, top, 2.8)
