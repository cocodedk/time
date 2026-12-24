"""Shot 14: the planet Jupiter alone in the night; then Brihaspati rises before it on his lotus."""

from functools import cache

import cv2
import numpy as np
import skia

from ..constants import CIRCLE_R, CIRCLE_X, CIRCLE_Y, HEIGHT, WIDTH
from ..solids import solid
from ..stage import (
    SMOOTH,
    camera,
    clear,
    cutout,
    draw_picture,
    ease,
    mix,
    ramp,
    stars,
    with_alpha,
)

GOD, GOD_MASK = "brihaspati.jpg", "14-brihaspati.png"
GOD_WIDTH_START, GOD_WIDTH_END = 0.268, 0.282  # parts of the screen's width
GOD_FOCUS = (0.487, 0.42)  # the point of the painting that ends up on the planet's centre
DROP, RISE = 10, 200  # where he ends below the planet's centre, and how far below that he starts
APPEARS, APPEAR_SECONDS = 0.9, 1.9  # the planet is alone first
PAPER_EDGE = 5  # pixels of the painting along the outline that still hold the light of the paper
SHADOW_BLUR, SHADOW_STRENGTH, SHADOW_PIXELS, SHADOW_MARGIN = 11, 0.7, 400, 40
SHADOW_OFFSET = (60, 52)  # away from the sun, which stands at the upper left
PLANET_HEIGHT = 0.935  # the planet is wider than it is high, as in film/solid/jupiter.py
SKY_BLUE = 0xFF04070F
STARS, STAR_LIGHT = 620, 0.8


@cache
def brihaspati_cutout() -> skia.Image:
    """The god without the paper's pale rim: a slightly smaller outline, its colour taken from just inside."""
    whole = cutout(GOD, GOD_MASK).toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType)
    colour, alpha = whole[:, :, :3].astype(np.float32), whole[:, :, 3]
    small = cv2.erode(alpha, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (PAPER_EDGE, PAPER_EDGE)))
    inside = cv2.erode(small, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))).astype(np.float32) / 255
    near = cv2.GaussianBlur(inside, (0, 0), 1.5)[:, :, None]
    spread = cv2.GaussianBlur(colour * inside[:, :, None], (0, 0), 1.5) / np.maximum(near, 1e-3)
    colour += (np.minimum(spread, colour) - colour) * (1 - inside[:, :, None])
    colour = np.clip(colour, 0, 255) * (small[:, :, None] / 255)
    rgba = np.dstack([colour, small]).astype(np.uint8)
    info = skia.ImageInfo.Make(rgba.shape[1], rgba.shape[0], skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)
    return skia.Image.MakeRasterCopy(skia.Pixmap(info, rgba, rgba.shape[1] * 4)).withDefaultMipmaps()


@cache
def shadow() -> skia.Image:
    """The god's soft shadow on the planet, small, because it has no detail."""
    god = brihaspati_cutout()
    size = (SHADOW_PIXELS, round(SHADOW_PIXELS * god.height() / god.width()))
    alpha = cv2.resize(god.toarray()[:, :, 3], size, interpolation=cv2.INTER_AREA)
    alpha = np.pad(alpha, SHADOW_MARGIN)  # room for the soft edge
    black = np.zeros((*alpha.shape, 4), np.uint8)
    black[:, :, 3] = cv2.GaussianBlur(alpha, (0, 0), SHADOW_BLUR)
    return skia.Image.fromarray(black, colorType=skia.kRGBA_8888_ColorType)


def night(canvas: skia.Canvas, t: float) -> None:
    """Black space with a trace of blue around the middle, and stars."""
    clear(canvas)
    blue = skia.GradientShader.MakeRadial((CIRCLE_X, CIRCLE_Y), WIDTH * 0.6, [SKY_BLUE, with_alpha(SKY_BLUE, 0)])
    canvas.drawPaint(skia.Paint(Shader=blue, Dither=True))
    stars(canvas, t, STAR_LIGHT, seed=14, count=STARS)


def brihaspati(canvas: skia.Canvas, t: float, seconds: float) -> None:
    """The stars pass behind the planet, his shadow falls on its clouds, and he comes up slowly and with dignity."""
    night(canvas, t)
    disc = skia.Path()
    disc.addOval(skia.Rect.MakeLTRB(CIRCLE_X - CIRCLE_R, CIRCLE_Y - CIRCLE_R * PLANET_HEIGHT,
                                    CIRCLE_X + CIRCLE_R, CIRCLE_Y + CIRCLE_R * PLANET_HEIGHT))
    solid(canvas, "jupiter", t)
    shown = ramp(t, APPEARS, APPEAR_SECONDS)
    if shown <= 0:
        return
    god, rise = brihaspati_cutout(), RISE * (1 - ease((t - APPEARS) / (seconds - APPEARS))) + DROP
    zoom = mix(GOD_WIDTH_START, GOD_WIDTH_END, ease(t / seconds)) * WIDTH / god.width()
    place = (god.width() * GOD_FOCUS[0], god.height() * GOD_FOCUS[1], zoom, CIRCLE_X, CIRCLE_Y + rise)
    canvas.save()
    canvas.clipPath(disc, True)
    camera(canvas, *place)
    margin = SHADOW_MARGIN * god.width() / SHADOW_PIXELS
    around = skia.Rect(0, 0, god.width(), god.height()).makeOutset(margin, margin)
    canvas.drawImageRect(shadow(), around.makeOffset(*SHADOW_OFFSET), SMOOTH,
                         skia.Paint(Alphaf=SHADOW_STRENGTH * shown))
    canvas.restore()
    canvas.save()
    camera(canvas, *place)
    draw_picture(canvas, god, shown)
    canvas.restore()
    top = HEIGHT * 0.8
    below = skia.GradientShader.MakeLinear([(0, top), (0, HEIGHT)], [0, with_alpha(0, 0.75 * shown)])
    canvas.drawRect(skia.Rect(0, top, WIDTH, HEIGHT), skia.Paint(Shader=below))
