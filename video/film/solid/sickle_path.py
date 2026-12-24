"""When each year goes out and where the sickle is. Shared by the solid sickle, the drawn suns and the music."""

import math

from ..constants import WIDTH

YEARS, FIRST_X, STEP = 9, 230, 170
ROW_Y, ROW_SAG = 505, 36
FIRST_SWALLOWED, BETWEEN = 5.4, 0.5
OUT_SECONDS = 0.2
SICKLE_FROM = 4.1
# How far the sickle hangs back between two strokes before it falls on the next, as a share of its speed.
SURGE = 0.5
# It comes in from outside the picture faster than this and slows down as it reaches the row.
RUSH = 0.5
# After the last year it stops dead, this many years further on.
REST = 0.36


def year_x(i: float) -> float:
    return FIRST_X + i * STEP


def row_y(x: float) -> float:
    """The row hangs a little, like lamps on a chain."""
    return ROW_Y + ROW_SAG * (1 - ((x - WIDTH / 2) / (WIDTH / 2)) ** 2)


def strokes(t: float) -> float:
    """The years cut so far: a whole number at the moment the edge meets a sun, where the sickle is fastest."""
    beat = (t - FIRST_SWALLOWED) / BETWEEN
    over = beat - (YEARS - 1)
    if over > 0:
        return YEARS - 1 + REST * (1 - math.exp(-over * (1 + SURGE) / REST))
    if beat < -1:
        beat -= RUSH * (beat + 1) ** 2
    return beat + SURGE * math.sin(math.tau * beat) / math.tau


def swallowed(i: int, t: float) -> float:
    """How far year `i` has gone out: 0 before the edge meets it, 1 when it is dark."""
    return max(0.0, min(1.0, (t - FIRST_SWALLOWED - i * BETWEEN) / OUT_SECONDS))
