"""Shot 8: the Moon rises over the board while the pieces glide from square to square."""

from types import SimpleNamespace

from .board_box import build_board, build_table
from .board_light import Eye
from .board_moves import Move
from .board_pieces import Pieces
from .board_view import View
from .moon_ball import Moon
from .moon_way import FULL_EDGE, game_moon, mix

SECONDS = 7
SQUARES = (3, 5, 6, 10, 9, 12, 14, 17, 21, 23)  # cone, reel, cone, ...
MOVES = (Move(3, 0.8, 1.2, 11), Move(5, 1.9, 1.2, 13), Move(9, 3.0, 1.4, 25), Move(2, 4.1, 1.3, 8),
         Move(7, 5.2, 1.3, 19))
made = SimpleNamespace()


def build() -> None:
    build_board()
    vars(made).update(eye=Eye(build_table()), moon=Moon(), pieces=Pieces(SQUARES, MOVES))


def pose(t: float) -> None:
    way = t / SECONDS
    view = View(mix(1060, 1035, way), mix(660, 645, way), mix(25, 17, way), mix(25, 22, way), mix(108, 116, way))
    eye = made.eye.pose(view)
    made.moon.pose(view, eye, *game_moon(t, SECONDS), FULL_EDGE)
    made.pieces.pose(t)
