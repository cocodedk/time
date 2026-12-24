"""When the one flame of shot 5 becomes two, and where the twins stand: plain numbers, shared with the drawn scene.

One unit is UNIT pixels across and TALL times that upwards: flames are pulled long, as a long lens and a draught do."""

from .board_moves import ease

UNIT, TALL = 100, 1.7
BASE_Y, APART = 790, 3.0
BIRTH_SECONDS = 1.0
SPLIT_START, SPLIT_SECONDS = 2.4, 4.6
# The dark twin wakes inside the bright one, just before they part.
DARK_START, DARK_SECONDS = 1.9, 1.2
BRIGHT, DARK = -1, 1  # which way each twin goes


def hearth(twin: int, t: float) -> float:
    """How far right of the middle this twin burns."""
    return twin * APART * ease((t - SPLIT_START) / SPLIT_SECONDS)


def strength(twin: int, t: float) -> float:
    """How strongly it burns, from 0 to 1."""
    return ease(t / BIRTH_SECONDS) if twin == BRIGHT else ease((t - DARK_START) / DARK_SECONDS)
