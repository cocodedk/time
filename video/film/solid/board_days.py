"""Shot 9: Thoth plays, and five slivers of the Moon's light cross the board and become five small suns."""

from types import SimpleNamespace

from .board_box import build_board, build_table
from .board_light import Eye
from .board_moves import Move
from .board_pieces import Pieces
from .board_thoth import Thoth
from .moon_ball import Moon
from .moon_slivers import Slivers
from .moon_way import ages, born, days_moon, days_view, shadow_edge, slivers

SECONDS = 9
SQUARES = (3, 5, 8, 11, 9, 13, 14, 19, 21, 25)  # cone, reel, cone, ...
MOVES = (Move(1, 0.5, 1.3, 7), Move(9, 1.9, 1.3, 27), Move(0, 3.2, 1.3, 5), Move(7, 4.5, 1.1, 20),
         Move(4, 5.8, 1.1, 10))
made = SimpleNamespace()


def build() -> None:
    build_board()
    table = build_table()
    vars(made).update(eye=Eye(table), moon=Moon(), pieces=Pieces(SQUARES, MOVES), thoth=Thoth(table), slivers=Slivers())
    made.eye.spare(made.thoth.things)


def pose(t: float) -> None:
    view, moon = days_view(t, SECONDS), days_moon(t, SECONDS)
    eye = made.eye.pose(view)
    made.moon.pose(view, eye, *moon, shadow_edge(t))
    made.pieces.pose(t)
    made.thoth.pose(view, t, MOVES, [born(age) for age in ages(t)])
    made.slivers.pose(view, t, slivers(view, t, moon))
