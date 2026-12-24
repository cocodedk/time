"""The moves of the game: plain numbers and times."""

import math
from dataclasses import dataclass

from .board_view import Spot, square_centre

HOP = 0.20  # how high a gliding piece lifts


@dataclass(frozen=True)
class Move:
    """One piece's step: which piece, from which second, for how long, and to which square."""

    piece: int
    start: float
    seconds: float
    square: int


def ease(x: float) -> float:
    """0 to 1 with a soft start and stop, as in film/stage.py, which Blender cannot load."""
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def place(piece: int, square: int, moves: tuple[Move, ...], t: float) -> Spot:
    """Where a piece that began on `square` stands at t."""
    x, y = square_centre(square)
    lift = 0.0
    for move in moves:
        if move.piece == piece:
            done = ease((t - move.start) / move.seconds)
            to_x, to_y = square_centre(move.square)
            x, y = x + (to_x - x) * done, y + (to_y - y) * done
            lift += HOP * math.sin(math.pi * done)
    return x, y, lift
