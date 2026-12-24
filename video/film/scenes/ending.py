"""Shots 16 to 21: the old man, and again. The longer scenes live in their own modules."""

import skia

from ..constants import HEIGHT, WIDTH
from ..solid.egg_view import OPENS
from ..stage import clamp, clear, mix, ramp, vignette
from .brahma import brahma
from .credits import credits
from .egg import draw_opening
from .last_question import last_question
from .night import flood, wheeling_stars
from .relief import black_and_white, draw_relief, journey, quiet_corner

__all__ = ["begins_again", "brahma", "credits", "father_time", "last_question", "triumph"]

# Camera stops: second, focus x, focus y, how much of the picture's width fills the screen, and where the light falls.
TRIUMPH_PATH = ((0, 0.795, 0.41, 0.38, 0.52), (1.1, 0.735, 0.385, 0.46, 0.53), (2.3, 0.62, 0.375, 0.56, 0.54),
                (3.7, 0.41, 0.318, 0.62, 0.42), (6.1, 0.335, 0.80, 0.60, 0.44), (7.4, 0.335, 0.812, 0.58, 0.45),
                (9, 0.335, 0.82, 0.56, 0.46))
TRIUMPH_DEPTH = 0.07
FATHER_PATH = ((0, 0.34, 0.27, 0.74, 0.40), (2.5, 0.60, 0.335, 0.66, 0.58), (4.7, 0.67, 0.70, 0.62, 0.58),
               (6, 0.655, 0.855, 0.62, 0.54), (7.6, 0.43, 0.862, 0.62, 0.50), (9, 0.385, 0.86, 0.60, 0.48))
FATHER_DEPTH = 0.06

# Shot 19, in seconds: how long the light takes to fill the frame, which it does at the very end.
FLOOD_SECONDS = 1.2
FLOOD_FROM = 0.28  # its first size: just larger than the egg, which grows white in it
LONGEST_TRAIL = 26


def triumph(canvas: skia.Canvas, t: float, seconds: float) -> None:
    """From the stags to Time on his chariot, then down to the fallen Fame."""
    canvas.clear(skia.ColorBLACK)
    image = black_and_white("triumph.jpg", 0.12, 0.84, (0.024, 0.03, 0.982, 0.972), 0.05)
    *view, light = journey(TRIUMPH_PATH)(t)
    draw_relief(canvas, image, "16-near.png", view, TRIUMPH_DEPTH)
    vignette(canvas, 0.9, WIDTH * light, HEIGHT * 0.45, 1120)
    quiet_corner(canvas)


def father_time(canvas: skia.Canvas, t: float, seconds: float) -> None:
    """From the eagle down along the old man to his scythe."""
    canvas.clear(skia.ColorBLACK)
    image = black_and_white("father-time.jpg", 0.16, 0.97, (0.03, 0.025, 0.965, 0.97), 0.09)
    *view, light = journey(FATHER_PATH)(t)
    draw_relief(canvas, image, "17-near.png", view, FATHER_DEPTH)
    vignette(canvas, 0.94, WIDTH * light, HEIGHT * 0.45, 1080)
    quiet_corner(canvas)


def begins_again(canvas: skia.Canvas, t: float, seconds: float) -> None:
    """The stars wheel behind the dark egg of the beginning, light finds it, and it breaks open until there is only its light."""
    clear(canvas)
    wheeling_stars(canvas, t, 1 - 0.6 * ramp(t, OPENS, 1), LONGEST_TRAIL * ramp(t, -1, 6))
    draw_opening(canvas, t)
    grown = clamp(1 - (seconds - t) / FLOOD_SECONDS)
    flood(canvas, mix(FLOOD_FROM, 1, grown ** 1.7), clamp(grown * 1.4))
