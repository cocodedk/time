"""Shot 15: Thor lifts his hammer in the storm, and the last lightning ends the drums."""

import math
from functools import cache

import cv2
import numpy as np
import skia

from ..constants import ASSETS, MASKS, WIDTH
from ..stage import (
    SMOOTH,
    camera,
    clear,
    cutout,
    draw_picture,
    ease,
    glow,
    mix,
    ramp,
    vignette,
)

PAINTING, THOR_MASK = "thor.jpg", "15-thor.png"
SKY_PART = 0.42  # the part of the painting's height that the camera ever sees, with room to spare
FILL_WIDTH = 480  # the sky behind Thor is guessed at this small width: only its soft colour is needed
# The camera: focus and width of view, as parts of the painting's width and height. The view always ends above Thor's belt,
# whose ornament must never be seen, and his face stays to the right of the caption. At the start the view of Thor reaches
# higher than the painting; the sky is a layer of its own and does not, so the picture frame stays out.
THOR_START, THOR_END = (0.4355, 0.1422, 0.75), (0.438, 0.1597, 0.66)
SKY_START, SKY_END = (0.4355, 0.1555, 0.75), (0.437, 0.1590, 0.69)

LAST_FLASH_BEFORE_END = 0.7
FLASHES = (1.5, 4.0)  # seconds; the third and last is counted from the end of the shot
FLASH_RISE, FLASH_FALL = 0.09, 0.42
# Where each flash lights the clouds (x, y, size, all in parts of the painting's width) and how strong it is.
CLOUDS = ((0.22, 0.20, 0.24, 0.45), (0.80, 0.26, 0.26, 0.60), (0.47, 0.12, 0.42, 0.42))
STORM_SHADE = 0xFFB4B2BC  # the sky is held a little darker, so that the lightning has something to light
BOLT_COLOUR = (1.0, 0.95, 0.86)
CANVAS_GRAIN = 17  # the weave of the painted canvas, given to the guessed sky as well
HAMMER = (0.455, 0.0725)


@cache
def sky() -> np.ndarray:
    """The storm without Thor: the clouds around him flow into the place where he stands."""
    painting = cv2.cvtColor(cv2.imread(str(ASSETS / PAINTING)), cv2.COLOR_BGR2RGB)
    rows = round(painting.shape[0] * SKY_PART)
    mask = cv2.resize(cv2.imread(str(MASKS / THOR_MASK), cv2.IMREAD_GRAYSCALE), (painting.shape[1], painting.shape[0]))
    painting, mask = painting[:rows], mask[:rows]
    size = (FILL_WIDTH, round(FILL_WIDTH * rows / painting.shape[1]))
    hole = cv2.dilate((cv2.resize(mask, size) > 8).astype(np.uint8), np.ones((7, 7), np.uint8))
    filled = cv2.inpaint(cv2.resize(painting, size, interpolation=cv2.INTER_AREA), hole, 9, cv2.INPAINT_TELEA)
    filled = cv2.resize(cv2.GaussianBlur(filled, (0, 0), 4), (painting.shape[1], rows), interpolation=cv2.INTER_CUBIC)
    canvas_grain = np.random.default_rng(15).normal(0, CANVAS_GRAIN, filled.shape[:2])
    filled = np.clip(filled + cv2.GaussianBlur(canvas_grain, (0, 0), 1.1)[:, :, None], 0, 255)
    soft = cv2.GaussianBlur(cv2.resize(hole * 255, (painting.shape[1], rows)), (0, 0), 5)[:, :, None] / 255
    return (painting * (1 - soft) + filled * soft).astype(np.uint8)


def image_of(rgb: np.ndarray) -> skia.Image:
    return skia.Image.fromarray(cv2.cvtColor(rgb, cv2.COLOR_RGB2RGBA), colorType=skia.kRGBA_8888_ColorType)


@cache
def sky_image() -> skia.Image:
    return image_of(sky()).withDefaultMipmaps()


@cache
def flash_image(number: int) -> skia.Image:
    """The light one flash adds: the painted clouds around it swell, and the painted bolts most of all."""
    x, y, size, strength = CLOUDS[number]
    clouds = sky().astype(np.float32) / 255
    height, width = clouds.shape[:2]
    down, across = np.mgrid[0:height, 0:width].astype(np.float32) / width
    near = np.exp(-(((across - x) ** 2 + (down - y) ** 2) / size**2) * 1.6)
    grey = cv2.GaussianBlur(clouds.mean(axis=2), (0, 0), width / 640)  # without the weave of the canvas
    billow = cv2.GaussianBlur(grey, (0, 0), width / 160) / cv2.GaussianBlur(grey, (0, 0), width / 16)
    bolts = np.clip((grey - cv2.GaussianBlur(grey, (0, 0), width / 90) - 0.035) * 6, 0, 1)
    light = near * strength * (0.75 * grey * billow**2 + 0.10)
    added = light[:, :, None] * np.array(BOLT_COLOUR) + (near * bolts * 0.6)[:, :, None]
    return image_of((np.clip(added, 0, 1) * 255).astype(np.uint8))


def flash(t: float, peak: float) -> float:
    """Up fast but not hard, then a long soft fall."""
    return ease((t - peak + FLASH_RISE) / FLASH_RISE) * math.exp(-max(t - peak, 0) / FLASH_FALL)


def look(canvas: skia.Canvas, image: skia.Image, height: float, start: tuple[float, ...], end: tuple[float, ...],
         push: float) -> None:
    """The camera of one layer. `height` is the whole painting's, also when the layer holds only its upper part."""
    x, y, view = (mix(a, b, push) for a, b in zip(start, end, strict=True))
    camera(canvas, x * image.width(), y * height, WIDTH / (view * image.width()))


def thor(canvas: skia.Canvas, t: float, seconds: float) -> None:
    """Sky, lightning, Thor: three layers, and the view closes in on the hammer."""
    clear(canvas)
    figure, clouds = cutout(PAINTING, THOR_MASK), sky_image()
    push = mix(t / seconds, ease(t / seconds), 0.6)
    peaks = (*FLASHES, seconds - LAST_FLASH_BEFORE_END)
    canvas.save()
    look(canvas, clouds, figure.height(), SKY_START, SKY_END, push)
    canvas.drawImage(clouds, 0, 0, SMOOTH, skia.Paint(
        ColorFilter=skia.ColorFilters.Blend(STORM_SHADE, skia.BlendMode.kModulate)))
    for number, peak in enumerate(peaks):
        power = flash(t, peak)
        if power > 0.01:
            canvas.drawImage(flash_image(number), 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear),
                             skia.Paint(Alphaf=power, BlendMode=skia.BlendMode.kPlus))
    canvas.restore()

    canvas.save()
    look(canvas, figure, figure.height(), THOR_START, THOR_END, push)
    draw_picture(canvas, figure)
    near_hammer = 0.10 * ramp(t, 0.5, 5) + 0.14 * flash(t, peaks[-1])
    glow(canvas, HAMMER[0] * figure.width(), HAMMER[1] * figure.height(), 0.26 * figure.width(), alpha=near_hammer)
    canvas.restore()
    vignette(canvas, 0.85)
