"""Shot 20: the light goes out, the egg stands whole in the dark, and the film's first question comes back with another."""

import skia

from ..constants import CIRCLE_X
from ..solids import solid
from ..stage import clamp, clear, mix, ramp, text
from ..words import WORDS
from .beginning import QUESTION_SIZE, QUESTION_Y
from .night import flood, wheeling_stars

# In seconds: the light shrinks to a spark, the spark goes out, and the sky goes with it.
LIGHT_SECONDS, SPARK_OUT, FADE = 1.5, 0.9, 0.6
SKY_PACE, STARLIGHT = 0.2, 0.9
SKY_OUT, SKY_SECONDS = 1.2, 1.6
EGG_FROM = 3
QUESTION_AT, SECOND_AT = 4.6, 8.0  # the bell strikes with the second question
QUESTION_IN = 1.4
FIRST_STAYS = 0.55  # how bright the first question stays under the second
LINE_STEP = 100
WORDS_OUT, WORDS_FADE = 11.9, 0.9


def last_question(canvas: skia.Canvas, t: float, seconds: float) -> None:
    clear(canvas)
    wheeling_stars(canvas, t * SKY_PACE, STARLIGHT * (1 - ramp(t, SKY_OUT, SKY_SECONDS)))
    if t >= EGG_FROM:
        solid(canvas, "egg_whole", t - EGG_FROM)
    flood(canvas, clamp(1 - t / LIGHT_SECONDS) ** 2, 1 - ramp(t, SPARK_OUT, FADE))
    gone, second = ramp(t, WORDS_OUT, WORDS_FADE), ramp(t, SECOND_AT, QUESTION_IN)
    first = ramp(t, QUESTION_AT, QUESTION_IN) * mix(1, FIRST_STAYS, second)
    text(canvas, WORDS["question"], CIRCLE_X, QUESTION_Y, QUESTION_SIZE, first * (1 - gone), italic=True)
    text(canvas, WORDS["last_question"], CIRCLE_X, QUESTION_Y + LINE_STEP, QUESTION_SIZE, second * (1 - gone), italic=True)
