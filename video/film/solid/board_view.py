"""Where the board, its squares and the camera are: plain numbers, for Blender and for what is drawn on top."""

import math
from dataclasses import dataclass

COLUMNS, ROWS = 10, 3
HALF_LENGTH, HALF_WIDTH = COLUMNS / 2, ROWS / 2
RIM, BOX_HEIGHT = 0.30, 1.28
FLOOR = -BOX_HEIGHT - 0.10  # the box stands on small feet
Spot = tuple[float, float, float]


@dataclass(frozen=True)
class View:
    """A camera that looks down at the board: turned by `yaw` and `pitch`, with the board's middle at pixel (x, y).

    In space x runs along the board, y away from us and z up; the playing side is at z = 0.
    """

    x: float
    y: float
    yaw: float
    pitch: float
    size: float  # screen pixels for each square's side at the middle of the board
    distance: float = 30

    def scale(self, deep: float) -> float:
        """Screen pixels for one square's side, `deep` behind the board's middle."""
        return self.size * self.distance / (self.distance + deep)

    def spot(self, x: float, y: float, z: float) -> Spot:
        """Where a point lands on the screen, and how deep it lies."""
        turn, tip = math.radians(self.yaw), math.radians(self.pitch)
        right, away = x * math.cos(turn) + y * math.sin(turn), y * math.cos(turn) - x * math.sin(turn)
        up, deep = z * math.cos(tip) + away * math.sin(tip), away * math.cos(tip) - z * math.sin(tip)
        return self.x + right * self.scale(deep), self.y - up * self.scale(deep), deep

    def point(self, x: float, y: float, deep: float) -> Spot:
        """The point in space that is seen at pixel (x, y), `deep` behind the board's middle."""
        turn, tip = math.radians(self.yaw), math.radians(self.pitch)
        right, up = (x - self.x) / self.scale(deep), (self.y - y) / self.scale(deep)
        away, high = deep * math.cos(tip) + up * math.sin(tip), up * math.cos(tip) - deep * math.sin(tip)
        return (right * math.cos(turn) - away * math.sin(turn), right * math.sin(turn) + away * math.cos(turn), high)


def square_centre(number: int) -> tuple[float, float]:
    """x and y of a square; the way runs 1 to 10, back 11 to 20, and on 21 to 30."""
    row, column = divmod(number - 1, COLUMNS)
    column = COLUMNS - 1 - column if row == 1 else column
    return column + 0.5 - HALF_LENGTH, HALF_WIDTH - row - 0.5
