"""Shots 16 to 20: the old man, and again. The longer scenes live in their own modules."""

import skia

from ..constants import HEIGHT, LINE, WIDTH
from ..stage import clamp, clear, glow, ramp, vignette
from .brahma import brahma
from .credits import credits
from .egg import draw_egg
from .night import flood, wheeling_stars
from .relief import draw_relief, dust, journey, toned

__all__ = ["begins_again", "brahma", "credits", "father_time", "triumph"]

# Camera stops: second, focus x, focus y, how much of the picture's width fills the screen, and where the light falls.
TRIUMPH_PATH = ((0, 0.795, 0.41, 0.38, 0.52), (1.1, 0.735, 0.385, 0.46, 0.53), (2.3, 0.62, 0.375, 0.56, 0.54),
                (4.4, 0.41, 0.318, 0.62, 0.42), (7.3, 0.335, 0.83, 0.60, 0.44), (9, 0.335, 0.855, 0.56, 0.46))
TRIUMPH_DEPTH = 0.07
FATHER_PATH = ((0, 0.34, 0.27, 0.74, 0.40), (2.5, 0.60, 0.335, 0.66, 0.58), (5.1, 0.565, 0.77, 0.61, 0.50),
               (6.5, 0.42, 0.85, 0.62, 0.50), (9, 0.375, 0.86, 0.60, 0.48))
FATHER_DEPTH = 0.06

# Shot 19, in seconds: when the egg comes out of the night, and when the crack opens, and how long its light takes to
# fill the frame, which it does at the very end.
EGG_IN, EGG_IN_SECONDS = 2.2, 2
COIL_IN, COIL_SECONDS = 3.0, 4.5
CRACK_IN, CRACK_SECONDS = 5.6, 4.6
FLOOD_SECONDS = 1.5
LONGEST_TRAIL = 26


def triumph(canvas: skia.Canvas, t: float, seconds: float) -> None:
    """From the stags to Time on his chariot, then down to the fallen Fame."""
    canvas.clear(skia.ColorBLACK)
    image = toned("triumph.jpg", 0.12, 0.95, (0.024, 0.03, 0.982, 0.962), 0.05)
    *view, light = journey(TRIUMPH_PATH)(t)
    draw_relief(canvas, image, "16-near.png", view, TRIUMPH_DEPTH)
    glow(canvas, WIDTH * light, HEIGHT * 0.4, 900, LINE, 0.10)
    vignette(canvas, 0.9, WIDTH * light, HEIGHT * 0.45, 1120)
    dust(canvas, t, 0.5)


def father_time(canvas: skia.Canvas, t: float, seconds: float) -> None:
    """From the eagle down along the old man to his scythe."""
    canvas.clear(skia.ColorBLACK)
    image = toned("father-time.jpg", 0.16, 0.97, (0.03, 0.025, 0.965, 0.97), 0.09)
    *view, light = journey(FATHER_PATH)(t)
    draw_relief(canvas, image, "17-near.png", view, FATHER_DEPTH)
    vignette(canvas, 0.94, WIDTH * light, HEIGHT * 0.45, 1080)
    dust(canvas, t, 0.5)


def begins_again(canvas: skia.Canvas, t: float, seconds: float) -> None:
    """The stars wheel, the egg of the beginning comes back, and it opens again."""
    clear(canvas)
    wheeling_stars(canvas, t, 1, LONGEST_TRAIL * ramp(t, -1, 6))
    egg = ramp(t, EGG_IN, EGG_IN_SECONDS)
    if egg > 0:
        draw_egg(canvas, t, ramp(t, COIL_IN, COIL_SECONDS), clamp((t - CRACK_IN) / CRACK_SECONDS), egg)
    flood(canvas, 1, clamp(1 - (seconds - t) / FLOOD_SECONDS) ** 2)
