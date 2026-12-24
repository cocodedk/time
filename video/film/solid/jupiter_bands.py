"""What is where on Jupiter: tables from the north pole (90) to the south pole (-90)."""

from collections.abc import Sequence
from typing import NamedTuple

import numpy as np


class Oval(NamedTuple):
    """A round storm: its place and half sizes in degrees, its colour, the ring around it, and its edge."""

    longitude: float
    latitude: float
    across: float
    down: float
    colour: tuple[float, float, float] = (0.86, 0.85, 0.82)
    rim: float = 0  # how white the ring is
    crisp: float = 2.2  # how sharply its colour begins


# Latitude and colour of the belts and zones, as the eye sees them (sRGB, 0 to 1).
CREAM, WHITE_ZONE = (0.90, 0.85, 0.76), (0.94, 0.92, 0.88)
RUST, DEEP_RUST = (0.74, 0.49, 0.36), (0.62, 0.36, 0.26)
GREY, BLUE_GREY = (0.62, 0.61, 0.61), (0.50, 0.52, 0.55)
BANDS = (
    (90, (0.44, 0.45, 0.48)), (68, (0.51, 0.52, 0.54)), (56, (0.61, 0.60, 0.60)), (51, (0.72, 0.70, 0.67)),
    (47, (0.60, 0.56, 0.54)), (43, (0.80, 0.77, 0.72)), (39, (0.66, 0.59, 0.54)), (35, (0.86, 0.82, 0.76)),
    (31, (0.84, 0.77, 0.68)), (28, (0.76, 0.54, 0.40)), (25, (0.80, 0.62, 0.48)), (23, WHITE_ZONE), (19.5, CREAM),
    (17, (0.82, 0.62, 0.47)), (15, RUST), (11, DEEP_RUST), (8.5, (0.66, 0.39, 0.27)), (6.8, BLUE_GREY),
    (5, (0.84, 0.80, 0.74)), (2, WHITE_ZONE), (-1, CREAM), (-4, WHITE_ZONE), (-6.5, (0.88, 0.80, 0.69)),
    (-8, DEEP_RUST), (-11, RUST), (-13, (0.84, 0.70, 0.57)), (-15, (0.70, 0.45, 0.32)), (-18, DEEP_RUST),
    (-20, (0.78, 0.63, 0.51)), (-22, WHITE_ZONE), (-27, CREAM), (-30, (0.70, 0.60, 0.53)), (-33, GREY),
    (-36, (0.85, 0.82, 0.77)), (-40, (0.68, 0.63, 0.60)), (-45, (0.78, 0.75, 0.72)), (-50, (0.60, 0.58, 0.58)),
    (-58, (0.59, 0.59, 0.61)), (-70, (0.49, 0.50, 0.53)), (-90, (0.42, 0.43, 0.46)),
)
# Latitude and the eastward wind, in parts of the strongest.
WIND = ((90, 0), (60, 0.1), (47, -0.1), (39, 0.25), (31, -0.25), (23.5, 0.9), (17, -0.25), (7, 0.85), (0, 0.6), (-7, 1.0),
        (-19.5, -0.45), (-26.5, 0.35), (-32, -0.15), (-37, 0.3), (-50, 0.2), (-60, 0), (-90, 0))
# Latitude and how rough the air is. The belts are ruffled, the pale zones and the poles nearly still.
WHIRLS = ((90, 0.10), (60, 0.16), (45, 0.24), (36, 0.22), (28, 0.30), (22, 0.08), (15, 0.42), (9, 0.46), (4, 0.12), (0, 0.06),
          (-4, 0.10), (-9, 0.42), (-16, 0.55), (-22, 0.10), (-30, 0.22), (-40, 0.26), (-55, 0.18), (-90, 0.10))
# Where two bands rub against each other small curls form: the latitude, and how strong they are.
EDGES = ((47, 0.35), (33, 0.35), (25.5, 0.6), (17, 0.7), (7.2, 1.0), (-7.2, 0.9), (-14, 0.5), (-20.5, 0.8), (-31, 0.5),
         (-38, 0.4), (-47, 0.3))
EDGE_WIDTH = 1.3
# The great red spot, the rough water west of it, then the small white ovals.
SPOT = Oval(0, -22.5, 8.6, 5.6, (0.76, 0.40, 0.29), 0.85, 6)
WAKE, WAKE_STRENGTH = Oval(-20, -9.5, 17, 5), 1.5
RIM = (0.93, 0.90, 0.85)
OVALS = tuple(Oval(longitude, latitude, 2.6, 1.9) for longitude, latitude in (
    (14, -33.4), (-31, -40.5), (-14, -40.8), (3, -40.2), (24, -41), (43, -40.4), (-58, -33), (37, 41), (-44, 40), (-8, 43)))


def table(rows: Sequence[tuple[float, float]], latitude: np.ndarray) -> np.ndarray:
    """Reads a table that runs from north to south, smoothly between its lines."""
    places, values = zip(*reversed(rows), strict=True)
    return np.interp(latitude, places, values).astype(np.float32)
