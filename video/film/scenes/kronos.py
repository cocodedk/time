"""Shot 10: Kronos comes out of the dark, his three stars turn into years, and his iron sickle puts them out."""

from functools import cache

import cv2
import numpy as np
import skia

from ..constants import MASKS, WIDTH
from ..solid.sickle_path import (
    BETWEEN,
    FIRST_SWALLOWED,
    SICKLE_FROM,
    YEARS,
    row_y,
    swallowed,
    year_x,
)
from ..solids import solid
from ..stage import (
    camera,
    clear,
    draw_picture,
    mix,
    picture,
    ramp,
    stars,
    vignette,
    with_alpha,
)
from .years import draw_sparks, draw_year

# What he holds is never in the film: the light mask sinks into the dark under his eyes, and the arm that reaches up
# beside his face lies in the shadow of his hair.
PICTURE, LIGHT_MASK, ARM_MASK = "saturn.jpg", "10-saturn.png", "10-arm.png"
HAIR_SHADOW, ARM_SOFT = (56, 48, 40), 10
EYES, EYES_AT = (0.735, 0.335), (1190, 700)
STARS = ((0.392, 0.053), (0.462, 0.051), (0.531, 0.053))
STARS_AT = (960, 215)
ZOOM_IN, ZOOM_OUT = 1.24, 1.0
TILT_START, TILT_SECONDS = 1.4, 2.0
LIGHT_FROM, LIGHT_TO = (1150, 510, 580), (820, 380, 1200)

KINDLE, KINDLE_SECONDS = 2.7, 0.8
FALL, FALL_SECONDS = 3.5, 1.1
GOD_GONE, GOD_GONE_SECONDS = 3.4, 0.9
OTHERS_LIT, OUTWARD = 3.9, 0.12
STAR_SIZE = 0.62
SKY = 0.45

# The last year swells while it is alone, so that everybody sees it go.
LAST = YEARS - 1
LAST_CUT = FIRST_SWALLOWED + LAST * BETWEEN
SWELL, SWELL_SECONDS = 0.5, 1.0


@cache
def alone() -> skia.Image:
    """The painting with only him in it, lit from his hair down to his eyes."""
    art = picture(PICTURE).toarray(colorType=skia.kRGBA_8888_ColorType)
    size = art.shape[1], art.shape[0]
    light, arm = (cv2.resize(cv2.imread(str(MASKS / file), cv2.IMREAD_GRAYSCALE), size)
                  for file in (LIGHT_MASK, ARM_MASK))
    soft = cv2.GaussianBlur(arm, (0, 0), ARM_SOFT)[:, :, None] / 255
    rgb = art[:, :, :3] * (1 - soft) + np.array(HAIR_SHADOW) * soft
    return skia.Image.fromarray(np.dstack([rgb.astype(np.uint8), light]),
                                colorType=skia.kRGBA_8888_ColorType).withDefaultMipmaps()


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
    draw_picture(canvas, alone(), shown)
    canvas.restore()
    up = ramp(t, TILT_START, TILT_SECONDS)
    x, y, radius = (mix(a, b, up) for a, b in zip(LIGHT_FROM, LIGHT_TO, strict=True))
    vignette(canvas, 1, x, y, radius)


def place(i: int, t: float) -> tuple[float, float, float, float]:
    """Where year `i` is, its size and how lit it is. The middle three begin as the stars in the painting."""
    x, y = year_x(i), row_y(year_x(i))
    middle = i - YEARS // 2
    if abs(middle) > 1:
        swell = SWELL * ramp(t, LAST_CUT - SWELL_SECONDS, SWELL_SECONDS) if i == LAST else 0
        return x, y, 1 + swell, ramp(t, OTHERS_LIT + OUTWARD * (abs(middle) - 1), 0.7)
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
    stars(canvas, t, SKY * ramp(t, GOD_GONE, GOD_GONE_SECONDS), seed=10)
    god(canvas, t)
    years = [place(i, t) for i in range(YEARS)]
    for i, year in enumerate(years):
        draw_year(canvas, i, t, year, swallowed(i, t))
    if t >= SICKLE_FROM:
        solid(canvas, "sickle", t - SICKLE_FROM)
    for i, (x, y, _, _) in enumerate(years):
        draw_sparks(canvas, i, t, x, y)
