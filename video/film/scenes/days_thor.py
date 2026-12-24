"""Shot 15: Thor lifts his hammer in the storm, and the last lightning ends the drums."""

import math
from functools import cache

import cv2
import numpy as np
import skia

from ..constants import ASSETS, WIDTH
from ..stage import SMOOTH, camera, clear, draw_picture, ease, mix, vignette
from .days_lightning import bolt, draw_bolt

PAINTING = "thor.jpg"
PAINTING_PART = 0.42  # the part of the painting's height that the camera ever sees, with room to spare
# The camera: focus and width of view, as parts of the painting's width and height. It draws back from the hammer
# and his face until all of him down to his belt is there, and stays inside the picture frame.
VIEW_START, VIEW_END = (0.4355, 0.1500, 0.72), (0.4970, 0.2025, 0.94)

LAST_FLASH_BEFORE_END = 0.7
FLASHES = (1.5, 4.0)  # seconds; the third and last is counted from the end of the shot
FLASH_RISE, FLASH_FALL, BOLT_FALL = 0.07, 0.42, 0.20
# Where each flash lights the painting: x, y, size, all in parts of the painting's width, and its strength.
FLASH_PLACES = ((0.18, 0.16, 0.26, 0.62), (0.80, 0.20, 0.28, 0.95), (0.56, 0.08, 0.44, 0.62))
# The bolts of each flash: seed, start and end in parts of the painting's width, thickness. The last ones meet in the hammer.
BOLTS = (
    ((3, (0.16, 0.0), (0.085, 0.31), 1.0),),
    ((8, (0.68, 0.0), (0.775, 0.36), 1.1),),
    ((21, (0.84, 0.13), (0.497, 0.070), 1.2), (34, (0.62, 0.0), (0.492, 0.062), 0.7)),
)
BLUE_WHITE = np.array((0.70, 0.84, 1.0), np.float32)
PAINT_CATCHES, AIR_GLOWS = 0.95, 0.07  # how much of a flash the paint gives back, and how much hangs in the air
PAINTED_BOLTS = 0.30  # how much the lightning that the painter drew lights up as well


@cache
def painting() -> np.ndarray:
    """The upper part of the painting as it is. RGB from 0 to 1."""
    whole = cv2.cvtColor(cv2.imread(str(ASSETS / PAINTING)), cv2.COLOR_BGR2RGB)
    return whole[:round(whole.shape[0] * PAINTING_PART)].astype(np.float32) / 255


def image_of(colour: np.ndarray) -> skia.Image:
    """RGB from 0 to 1 as a picture that scales smoothly."""
    rgba = (np.clip(np.dstack([colour, np.ones(colour.shape[:2])]), 0, 1) * 255).astype(np.uint8)
    return skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType).withDefaultMipmaps()


@cache
def picture_of_thor() -> skia.Image:
    return image_of(painting())


@cache
def light_of(number: int) -> skia.Image:
    """The light one flash adds: the paint near it gives it back, the clouds swell, and the painted bolts most of all."""
    x, y, size, strength = FLASH_PLACES[number]
    paint = painting()
    grey = paint.mean(axis=2)
    height, width = grey.shape
    down, across = np.mgrid[0:height, 0:width].astype(np.float32) / width
    near = np.exp(-(((across - x) ** 2 + (down - y) ** 2) / size**2) * 1.6)
    calm = cv2.GaussianBlur(grey, (0, 0), width / 640)  # without the weave of the canvas
    painted = np.clip((calm - cv2.GaussianBlur(grey, (0, 0), width / 90) - 0.03) * 7, 0, 1)
    light = (near * strength)[:, :, None] * (paint * PAINT_CATCHES + AIR_GLOWS) * BLUE_WHITE
    return image_of(light + (near * painted * PAINTED_BOLTS)[:, :, None])


def flash(t: float, peak: float, fall: float) -> float:
    """Up fast but not hard, then a long soft fall."""
    return ease((t - peak + FLASH_RISE) / FLASH_RISE) * math.exp(-max(t - peak, 0) / fall)


def thor(canvas: skia.Canvas, t: float, seconds: float) -> None:
    """The painting, the light of the lightning on it, and the lightning: the view draws back until he is all there."""
    clear(canvas)
    image = picture_of_thor()
    back = mix(t / seconds, ease(t / seconds), 0.6)
    x, y, view = (mix(a, b, back) for a, b in zip(VIEW_START, VIEW_END, strict=True))
    place = (x * image.width(), y * image.height() / PAINTING_PART, WIDTH / (view * image.width()))
    canvas.save()
    camera(canvas, *place)
    draw_picture(canvas, image)
    canvas.restore()
    vignette(canvas, 0.85)  # under the lightning, which is as bright at the edge as in the middle
    canvas.save()
    camera(canvas, *place)
    for number, peak in enumerate((*FLASHES, seconds - LAST_FLASH_BEFORE_END)):
        if flash(t, peak, FLASH_FALL) <= 0.01:
            continue
        canvas.drawImage(light_of(number), 0, 0, SMOOTH,
                         skia.Paint(Alphaf=flash(t, peak, FLASH_FALL), BlendMode=skia.BlendMode.kPlus))
        for seed, start, end, thick in BOLTS[number]:
            draw_bolt(canvas, bolt(seed, start, end, image.width()), thick, flash(t, peak, BOLT_FALL))
    canvas.restore()
