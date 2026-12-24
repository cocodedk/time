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
SKY_PART = 0.42  # the part of the painting's height that the camera ever sees, with room to spare
FILL_WIDTH = 480  # the sky behind Thor is guessed at this small width: only its soft light is needed
FILL_REACHES = (3, 6, 12, 24, 48)  # how far, at that width, the guess looks for real sky: first near, then farther
ENOUGH_SKY = 0.15  # the part of real sky within reach that a guess needs
CANVAS_GRAIN = 13  # the weave of the painted canvas, given to the guessed sky as well
EDGE = 5  # pixels along Thor's outline that still hold the old sky
# Old varnish has yellowed the painting. These are its colours on a grey cloud; dividing by them brings the grey back.
VARNISH = np.array((1.0, 0.80, 0.57), np.float32)
SKIN_CLEANED, PAINT_FROM, PAINT_FULL = 0.60, 0.16, 0.42  # greys lose all the yellow, but skin and tunic stay alive
THOR_LIGHT = 1.12
HAMMER_HEAD = (0.432, 0.055, 0.52, 0.165)  # left, top, right, bottom in parts of the width: iron, whatever shines on it
SLATE, SKY_OWN_COLOUR = np.array((0.945, 0.985, 1.055), np.float32), 0.15  # the storm is cold grey
SMOOTHING = (5, 26, 3)  # calms the grit of the canvas, not the drawing
SKY_DEPTH, SKY_LIGHT = 1.45, 0.86  # darker clouds, so that the lightning has something to light
# The camera: focus and width of view, as parts of the painting's width and height. The view always ends above Thor's belt,
# whose ornament must never be seen, and his face stays to the right of the caption. At the start the view of Thor reaches
# higher than the painting; the sky is a layer of its own and does not, so the picture frame stays out.
THOR_START, THOR_END = (0.4355, 0.1422, 0.75), (0.438, 0.1597, 0.66)
SKY_START, SKY_END = (0.4355, 0.1555, 0.75), (0.437, 0.1590, 0.69)

LAST_FLASH_BEFORE_END = 0.7
FLASHES = (1.5, 4.0)  # seconds; the third and last is counted from the end of the shot
FLASH_RISE, FLASH_FALL, BOLT_FALL = 0.07, 0.42, 0.20
# Where each flash lights the clouds: x, y, size, all in parts of the painting's width, and its strength.
CLOUDS = ((0.18, 0.16, 0.26, 0.62), (0.80, 0.20, 0.28, 0.95), (0.56, 0.08, 0.44, 0.62))
# The bolts of each flash: seed, start and end in parts of the painting's width, thickness. The last ones meet in the hammer.
BOLTS = (
    ((3, (0.16, 0.0), (0.085, 0.31), 1.0),),
    ((8, (0.68, 0.0), (0.775, 0.36), 1.1),),
    ((21, (0.84, 0.13), (0.497, 0.070), 1.2), (34, (0.62, 0.0), (0.492, 0.062), 0.7)),
)
BLUE_WHITE = np.array((0.70, 0.84, 1.0), np.float32)
RIM_BLUR, RIM_STRENGTH = 9, 0.8
PAINTED_BOLTS = 0.30  # how much the lightning that the painter drew lights up as well


def clean(rgb: np.ndarray, amount: float) -> np.ndarray:
    """Takes the yellow of old varnish away, without making the picture lighter. RGB from 0 to 1."""
    cast = VARNISH**amount
    return np.clip(rgb.astype(np.float32) / 255 / cast * cast.mean(), 0, 1)


@cache
def painting() -> tuple[np.ndarray, np.ndarray]:
    """The upper part of the painting in its varnish, and the mask of Thor."""
    whole = cv2.cvtColor(cv2.imread(str(ASSETS / PAINTING)), cv2.COLOR_BGR2RGB)
    rows = round(whole.shape[0] * SKY_PART)
    mask = cv2.resize(cv2.imread(str(MASKS / THOR_MASK), cv2.IMREAD_GRAYSCALE), whole.shape[1::-1])
    return cv2.bilateralFilter(whole[:rows], *SMOOTHING), mask[:rows]


@cache
def sky() -> np.ndarray:
    """The storm without Thor, in cold greys: the light of the clouds around him fills the place where he stands."""
    whole, mask = painting()
    rows, columns = mask.shape
    size = (FILL_WIDTH, round(FILL_WIDTH * rows / columns))
    hole = cv2.dilate((cv2.resize(mask, size) > 8).astype(np.uint8), np.ones((5, 5), np.uint8))
    seen, left = 1 - hole.astype(np.float32), hole.astype(bool)
    real = cv2.resize(whole, size, interpolation=cv2.INTER_AREA) * seen[:, :, None]
    filled = real.copy()
    for reach in FILL_REACHES:
        share = cv2.GaussianBlur(seen, (0, 0), reach)
        found = left & (share > ENOUGH_SKY)
        filled[found] = cv2.GaussianBlur(real, (0, 0), reach)[found] / share[found][:, None]
        left &= ~found
    filled = cv2.resize(cv2.GaussianBlur(filled, (0, 0), 3), (columns, rows), interpolation=cv2.INTER_CUBIC)
    weave = cv2.GaussianBlur(np.random.default_rng(15).normal(0, CANVAS_GRAIN, mask.shape), (0, 0), 1.1)
    soft = cv2.GaussianBlur(cv2.resize(hole * 255, (columns, rows)), (0, 0), 9)[:, :, None] / 255
    joined = whole * (1 - soft) + np.clip(filled + weave[:, :, None], 0, 255) * soft
    colour = clean(joined, 1)
    grey = colour.mean(axis=2, keepdims=True) * SLATE
    return np.clip(grey + (colour - grey) * SKY_OWN_COLOUR, 0, 1) ** SKY_DEPTH * SKY_LIGHT


def image_of(colour: np.ndarray, alpha: np.ndarray | None = None) -> skia.Image:
    """RGB from 0 to 1, with premultiplied alpha if there is any, as a picture that scales smoothly."""
    solid = np.ones(colour.shape[:2]) if alpha is None else alpha
    rgba = (np.clip(np.dstack([colour, solid]), 0, 1) * 255).astype(np.uint8)
    info = skia.ImageInfo.Make(rgba.shape[1], rgba.shape[0], skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)
    return skia.Image.MakeRasterCopy(skia.Pixmap(info, rgba, rgba.shape[1] * 4)).withDefaultMipmaps()


@cache
def outline() -> np.ndarray:
    """Thor's mask from 0 to 1, drawn in a little so that no old sky clings to him."""
    inner = cv2.erode(painting()[1], cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (EDGE, EDGE)))
    return cv2.GaussianBlur(inner, (0, 0), 1).astype(np.float32) / 255


@cache
def layers() -> tuple[skia.Image, skia.Image]:
    """The storm, and Thor cut out of it: the iron of the hammer and the fur turn grey, strong paint keeps its own colour."""
    alpha, grey, skin = outline(), clean(painting()[0], 1), clean(painting()[0], SKIN_CLEANED)
    strong = (grey.max(axis=2) - grey.min(axis=2)) / (grey.max(axis=2) + 0.01)
    strong = np.clip((strong - PAINT_FROM) / (PAINT_FULL - PAINT_FROM), 0, 1)
    left, top, right, bottom = (round(part * alpha.shape[1]) for part in HAMMER_HEAD)
    strong[top:bottom, left:right] = 0
    strong = cv2.GaussianBlur(strong, (0, 0), 3)[:, :, None]
    colour = np.clip((grey + (skin - grey) * strong) * THOR_LIGHT, 0, 1)
    return image_of(sky()), image_of(colour * alpha[:, :, None], alpha)


@cache
def light_on_clouds(number: int) -> skia.Image:
    """The light one flash adds: the painted clouds around it swell, and the painted bolts most of all."""
    x, y, size, strength = CLOUDS[number]
    grey = sky().mean(axis=2)
    height, width = grey.shape
    down, across = np.mgrid[0:height, 0:width].astype(np.float32) / width
    near = np.exp(-(((across - x) ** 2 + (down - y) ** 2) / size**2) * 1.6)
    grey = cv2.GaussianBlur(grey, (0, 0), width / 640)  # without the weave of the canvas
    billow = cv2.GaussianBlur(grey, (0, 0), width / 160) / cv2.GaussianBlur(grey, (0, 0), width / 16)
    painted = np.clip((grey - cv2.GaussianBlur(grey, (0, 0), width / 90) - 0.03) * 7, 0, 1)
    light = near * strength * (0.9 * grey * billow**2 + 0.10)
    return image_of(light[:, :, None] * BLUE_WHITE + (near * painted * PAINTED_BOLTS)[:, :, None])


@cache
def light_on_thor(number: int) -> skia.Image:
    """The edges of his body that face the flash catch its light."""
    alpha, (x, y, *_) = outline(), CLOUDS[number]
    height, width = alpha.shape
    down, across = np.mgrid[0:height, 0:width].astype(np.float32) / width
    round_ = cv2.GaussianBlur(alpha, (0, 0), RIM_BLUR)
    slope_x, slope_y = (cv2.Sobel(round_, cv2.CV_32F, *axis) * RIM_BLUR for axis in ((1, 0), (0, 1)))
    far = np.hypot(across - x, down - y) + 1e-3
    facing = np.clip(-(slope_x * (x - across) + slope_y * (y - down)) / far, 0, 1)
    paint = clean(painting()[0], 1).mean(axis=2)
    light = facing * RIM_STRENGTH * (0.08 + paint) * np.exp(-far * 1.2) * alpha
    return image_of(light[:, :, None] * BLUE_WHITE)


def add_light(canvas: skia.Canvas, light: skia.Image, power: float) -> None:
    canvas.drawImage(light, 0, 0, SMOOTH, skia.Paint(Alphaf=power, BlendMode=skia.BlendMode.kPlus))


def flash(t: float, peak: float, fall: float) -> float:
    """Up fast but not hard, then a long soft fall."""
    return ease((t - peak + FLASH_RISE) / FLASH_RISE) * math.exp(-max(t - peak, 0) / fall)


def look(canvas: skia.Canvas, start: tuple[float, ...], end: tuple[float, ...], push: float) -> None:
    """The camera of one layer, in parts of the whole painting."""
    x, y, view = (mix(a, b, push) for a, b in zip(start, end, strict=True))
    rows, width = painting()[1].shape
    camera(canvas, x * width, y * rows / SKY_PART, WIDTH / (view * width))


def thor(canvas: skia.Canvas, t: float, seconds: float) -> None:
    """Sky, lightning, Thor: three layers, and the view closes in on the hammer."""
    clear(canvas)
    clouds, figure = layers()
    push = mix(t / seconds, ease(t / seconds), 0.6)
    peaks = (*FLASHES, seconds - LAST_FLASH_BEFORE_END)
    lit = [(number, peak) for number, peak in enumerate(peaks) if flash(t, peak, FLASH_FALL) > 0.01]
    canvas.save()
    look(canvas, SKY_START, SKY_END, push)
    draw_picture(canvas, clouds)
    canvas.restore()
    vignette(canvas, 0.85)  # over the sky only: lightning is as bright at the edge as in the middle
    canvas.save()
    look(canvas, SKY_START, SKY_END, push)
    for number, peak in lit:
        add_light(canvas, light_on_clouds(number), flash(t, peak, FLASH_FALL))
        for seed, start, end, thick in BOLTS[number]:
            draw_bolt(canvas, bolt(seed, start, end, figure.width()), thick, flash(t, peak, BOLT_FALL))
    canvas.restore()

    canvas.save()
    look(canvas, THOR_START, THOR_END, push)
    draw_picture(canvas, figure)
    for number, peak in lit:
        add_light(canvas, light_on_thor(number), flash(t, peak, FLASH_FALL))
    canvas.restore()
