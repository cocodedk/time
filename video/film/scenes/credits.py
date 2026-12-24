"""Shot 21: a calm sky with the site's address at the top. The rest stays empty: YouTube lays the next film over it.

Who made the pictures and the sounds stands in the video's description (film/assemble.py writes it).
"""

import skia

from ..constants import CIRCLE_X
from ..stage import clear, ramp, text
from .night import wheeling_stars

STARLIGHT, SKY_PACE = 0.35, 0.2
ADDRESS, ADDRESS_SIZE, ADDRESS_Y = "time.cocode.dk", 96, 190
SHOWN_FROM, GONE_FROM, FADE = 0.3, 9.1, 0.6


def credits(canvas: skia.Canvas, t: float, seconds: float) -> None:
    clear(canvas)
    shown = 1 - ramp(t, GONE_FROM, FADE)
    wheeling_stars(canvas, t * SKY_PACE, STARLIGHT * shown)
    text(canvas, ADDRESS, CIRCLE_X, ADDRESS_Y, ADDRESS_SIZE, shown * ramp(t, SHOWN_FROM, FADE))
