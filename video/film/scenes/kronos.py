"""Shot 10: Kronos comes out of the dark, his three stars turn into years, and his sickle swallows them."""

import math

import skia

from ..constants import HEIGHT, WIDTH
from ..stage import (
    camera,
    clamp,
    clear,
    cutout,
    draw_picture,
    mix,
    picture,
    ramp,
    stars,
    vignette,
    with_alpha,
)
from .sickle import draw_sickle
from .years import (
    FIRST_X,
    STEP,
    SWALLOW_SECONDS,
    YEARS,
    draw_far_years,
    draw_year,
    row_y,
    year_x,
)

# The mask leaves only his hair, brow, eyes, arm and the sky. What he holds is never in the film.
PICTURE, SAFE_MASK = "saturn.jpg", "10-saturn.png"
EYES, EYES_AT = (0.735, 0.335), (1190, 700)
STARS = ((0.392, 0.053), (0.462, 0.051), (0.531, 0.053))
STARS_AT = (960, 215)
ZOOM_IN, ZOOM_OUT = 1.24, 1.0
TILT_START, TILT_SECONDS = 1.4, 2.0
LIGHT_FROM, LIGHT_TO = (1170, 640, 760), (820, 380, 1200)

KINDLE, KINDLE_SECONDS = 2.7, 0.8
FALL, FALL_SECONDS = 3.5, 1.1
GOD_GONE, GOD_GONE_SECONDS = 3.4, 0.9
OTHERS_LIT, OUTWARD = 3.9, 0.12
FAR_LIT = 4.0
STAR_SIZE = 0.62

FIRST_SWALLOWED, BETWEEN = 5.4, 0.5
MOUTH_Y = 520
SWING = 7


def mouth_at(t: float) -> float:
    """Where the sickle's mouth is: over each year at the moment it goes out."""
    return FIRST_X + (t - FIRST_SWALLOWED) / BETWEEN * STEP


def view(t: float) -> tuple[float, float, float, float, float]:
    """The camera on the painting: from his eyes up along his arm to the three stars."""
    art, up = picture(PICTURE), ramp(t, TILT_START, TILT_SECONDS)
    focus_x, focus_y = (mix(EYES[k], STARS[1][k], up) for k in (0, 1))
    zoom = WIDTH / art.width() * mix(ZOOM_IN, ZOOM_OUT, up) * (1 + 0.012 * min(t, FALL))
    return (focus_x * art.width(), focus_y * art.height(), zoom, mix(EYES_AT[0], STARS_AT[0], up),
            mix(EYES_AT[1], STARS_AT[1], up))


def god(canvas: skia.Canvas, t: float) -> None:
    """Rubens' Saturn, lit only where the light falls."""
    shown = 1 - ramp(t, GOD_GONE, GOD_GONE_SECONDS)
    if shown <= 0:
        return
    canvas.drawColor(with_alpha(0, shown))
    canvas.save()
    camera(canvas, *view(t))
    draw_picture(canvas, cutout(PICTURE, SAFE_MASK), shown)
    canvas.restore()
    up = ramp(t, TILT_START, TILT_SECONDS)
    x, y, radius = (mix(a, b, up) for a, b in zip(LIGHT_FROM, LIGHT_TO, strict=True))
    vignette(canvas, 1, x, y, radius)


def place(i: int, t: float) -> tuple[float, float, float, float]:
    """Where year `i` is, its size and how lit it is. The middle three begin as the stars in the painting."""
    x, y = year_x(i), row_y(year_x(i))
    middle = i - YEARS // 2
    if abs(middle) > 1:
        return x, y, 1, ramp(t, OTHERS_LIT + OUTWARD * (abs(middle) - 1), 0.7)
    art, star = picture(PICTURE), STARS[middle + 1]
    focus_x, focus_y, zoom, at_x, at_y = view(t)
    star_x = at_x + (star[0] * art.width() - focus_x) * zoom
    star_y = at_y + (star[1] * art.height() - focus_y) * zoom
    down = ramp(t, FALL, FALL_SECONDS)
    size = mix(STAR_SIZE if middle == 0 else STAR_SIZE * 0.75, 1, down)
    return mix(star_x, x, down), mix(star_y, y, down), size, ramp(t, KINDLE + 0.1 * abs(middle), KINDLE_SECONDS)


def kronos(canvas: skia.Canvas, t: float, seconds: float) -> None:
    """The god's eyes, his stars, and the years he eats."""
    clear(canvas)
    stars(canvas, t, 0.3 * ramp(t, GOD_GONE, GOD_GONE_SECONDS), seed=10)
    god(canvas, t)
    mouth = mouth_at(t)
    draw_far_years(canvas, t, ramp(t, FAR_LIT, 0.9), mouth)
    for i in range(YEARS):
        draw_year(canvas, i, t, place(i, t), clamp((t - FIRST_SWALLOWED - i * BETWEEN) / SWALLOW_SECONDS))
    across = clamp(mouth / WIDTH)
    canvas.save()
    canvas.translate(mouth, MOUTH_Y)
    canvas.rotate(mix(SWING, -SWING, across))
    draw_sickle(canvas, mix(1, 0.6, across), 0.5 + 0.5 * math.sin(t * 1.6))
    canvas.restore()
    vignette(canvas, 0.7, WIDTH / 2, HEIGHT / 2)
