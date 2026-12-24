"""Shot 15: Thor lifts his hammer in the storm, and the last lightning ends the drums."""

import math
from functools import cache

import cv2
import numpy as np
import skia

from ..constants import ASSETS, MASKS, WIDTH
from ..stage import SMOOTH, camera, clear, draw_picture, ease, mix, vignette
from .days_lightning import bolt, draw_bolt

PAINTING, THOR_MASK = "thor.jpg", "15-thor.png"
PAINTING_PART = 0.42  # the part of the painting's height that the camera ever sees, with room to spare
SMOOTHING, COLOUR_BLUR = (7, 24, 1.6), 3  # calms the grit of the canvas, and more so its specks of colour, not the drawing
# Old varnish has yellowed the painting. These are its colours on a grey cloud; dividing by them brings the grey back.
VARNISH = np.array((1.0, 0.80, 0.57), np.float32)
SKIN_CLEANED, PAINT_FROM, PAINT_FULL = 0.66, 0.04, 0.24  # greys lose all the yellow, but skin and tunic stay alive
HAMMER_HEAD = (0.432, 0.055, 0.52, 0.165)  # left, top, right, bottom in parts of the width: iron, whatever shines on it
SLATE, SKY_OWN_COLOUR = np.array((0.945, 0.985, 1.055), np.float32), 0.12  # the storm is cold grey
FUR_OWN_COLOUR = 0.5  # and the fur nearly white
# Thor stands in a wide pool of light and the storm around it is darker. The pool is so soft that it has no edge to see.
STORM_DEPTH, STORM_LIGHT, THOR_DEPTH, THOR_LIGHT = 2.0, 0.85, 1.40, 1.38
POOL_BLUR = 0.045  # in parts of the width
# The camera: focus and width of view, as parts of the painting's width and height. The view always ends above the ornament
# on Thor's belt, which must never be seen, begins under the picture frame, and keeps his face to the right of the caption.
VIEW_START, VIEW_END = (0.4355, 0.1500, 0.72), (0.4375, 0.1597, 0.66)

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


def clean(rgb: np.ndarray, amount: float) -> np.ndarray:
    """Takes the yellow of old varnish away, without making the picture lighter. RGB from 0 to 1."""
    cast = VARNISH**amount
    return np.clip(rgb.astype(np.float32) / 255 / cast * cast.mean(), 0, 1)


@cache
def painting() -> np.ndarray:
    """The upper part of the painting, whole and uncut: only its colour and light change. The storm loses its yellow, Thor
    keeps his colours, and because the drawing is the painter's own there is no edge between them. RGB from 0 to 1."""
    whole = cv2.cvtColor(cv2.imread(str(ASSETS / PAINTING)), cv2.COLOR_BGR2RGB)
    mask = cv2.resize(cv2.imread(str(MASKS / THOR_MASK), cv2.IMREAD_GRAYSCALE), whole.shape[1::-1])
    rows, width = round(whole.shape[0] * PAINTING_PART), whole.shape[1]
    light, *hues = cv2.split(cv2.cvtColor(whole[:rows], cv2.COLOR_RGB2LAB))
    calm = cv2.merge([cv2.bilateralFilter(light, *SMOOTHING), *(cv2.GaussianBlur(hue, (0, 0), COLOUR_BLUR) for hue in hues)])
    varnished = cv2.cvtColor(calm, cv2.COLOR_LAB2RGB)
    thor_here = mask[:rows, :, None].astype(np.float32) / 255
    grey, skin = clean(varnished, 1), clean(varnished, SKIN_CLEANED)
    strong = (grey.max(axis=2) - grey.min(axis=2)) / (grey.max(axis=2) + 0.01)
    strong = np.clip((strong - PAINT_FROM) / (PAINT_FULL - PAINT_FROM), 0, 1)
    left, top, right, bottom = (round(part * width) for part in HAMMER_HEAD)
    strong[top:bottom, left:right] = 0
    slate = grey.mean(axis=2, keepdims=True) * SLATE
    pale = slate + (grey - slate) * FUR_OWN_COLOUR
    figure = pale + (skin - pale) * cv2.GaussianBlur(strong, (0, 0), 3)[:, :, None]
    storm = slate + (grey - slate) * SKY_OWN_COLOUR
    colour = np.clip(storm + (figure - storm) * thor_here, 0, 1)
    pool = cv2.GaussianBlur(thor_here, (0, 0), POOL_BLUR * width)[:, :, None]
    bright = colour.max(axis=2, keepdims=True) + 1e-3
    depth, power = STORM_DEPTH + (THOR_DEPTH - STORM_DEPTH) * pool, STORM_LIGHT + (THOR_LIGHT - STORM_LIGHT) * pool
    return np.clip(colour * bright ** (depth - 1) * power, 0, 1)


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
    """The painting, the light of the lightning on it, and the lightning: the view closes in on the hammer."""
    clear(canvas)
    image = picture_of_thor()
    push = mix(t / seconds, ease(t / seconds), 0.6)
    x, y, view = (mix(a, b, push) for a, b in zip(VIEW_START, VIEW_END, strict=True))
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
