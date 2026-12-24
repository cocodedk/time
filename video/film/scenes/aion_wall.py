"""The wall behind Aion's ring: the mosaic lit by a warm lamp, its pale ground turned dark and carried past its frame."""

from functools import cache

import cv2
import numpy as np
import skia

from ..constants import ASSETS, MASKS
from .aion_ring import MASK as RING_MASK
from .aion_ring import PICTURE

FIGURES = "06-figures.png"
SIDE = 0.42  # how much wall is added left and right, and above, in parts of the picture's width
ABOVE = 0.08
FRAME = (0.030, 0.971, 0.0225)  # the mosaic's painted frame: left, right, top
PLAIN = (0.55, 0.64, 0.26, 0.50)  # a patch of empty ground: left, right, top, bottom
SEAM = 0.012
SCALE = 0.75  # the wall is kept a little larger than it is ever shown, so that it draws fast
FIGURE_LIGHT = np.array([1.06, 0.88, 0.66], np.float32)
GROUND_LIGHT = np.array([0.38, 0.255, 0.14], np.float32)
EDGE = 0.03  # the trees fade out over this much before the frame
HALO = np.array([92, 54, 16], np.float32)
CONTRAST = 1.18
SHADOW, SHADOW_SHIFT, SHADOW_BLUR = 0.62, 0.009, 0.007
HALO_BLUR = 0.03


def read_mask(name: str, width: int, height: int) -> np.ndarray:
    mask = cv2.imread(str(MASKS / name), cv2.IMREAD_GRAYSCALE)
    return cv2.resize(mask, (width, height), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255


def plain_ground(image: np.ndarray, width: int, height: int) -> np.ndarray:
    """Empty mosaic of any size, from one patch laid side by side in mirror image, in even light."""
    h, w = image.shape[:2]
    left, right, top, bottom = PLAIN
    patch = image[int(top * h):int(bottom * h), int(left * w):int(right * w)].astype(np.float32)
    patch *= patch.mean((0, 1)) / cv2.GaussianBlur(patch, (0, 0), patch.shape[1] / 4)
    pair = np.hstack([patch, patch[:, ::-1]])
    four = np.vstack([pair, pair[::-1]])
    return np.tile(four, (height // four.shape[0] + 1, width // four.shape[1] + 1, 1))[:height, :width]


@cache
def wall() -> tuple[skia.Image, int, int]:
    """The lit wall at SCALE, and where the picture's top left corner lies in it."""
    image = cv2.cvtColor(cv2.imread(str(ASSETS / PICTURE)), cv2.COLOR_BGR2RGB)
    height, width = image.shape[:2]
    side, above = int(SIDE * width), int(ABOVE * width)
    pad = ((above, 0), (side, side))
    figures = np.pad(read_mask(FIGURES, width, height), pad)
    ring = np.pad(read_mask(RING_MASK, width, height), pad)
    full_height, full_width = figures.shape
    x, y = np.arange(full_width)[None] - side, np.arange(full_height)[:, None] - above
    left, right, top = FRAME
    inside = np.minimum(np.minimum(x - left * width, right * width - x), y - top * width) / (SEAM * width)
    figures *= np.clip(inside * SEAM / EDGE, 0, 1)
    inside = np.clip(inside, 0, 1).astype(np.float32)[:, :, None]
    ground = plain_ground(image, full_width, full_height)
    pixels = np.pad(image, (*pad, (0, 0))).astype(np.float32) * inside + ground * (1 - inside)
    pixels = 255 * (pixels / 255) ** CONTRAST

    shift = int(SHADOW_SHIFT * width)
    shadow = cv2.GaussianBlur(np.roll(figures, (shift, shift), (0, 1)), (0, 0), SHADOW_BLUR * width)
    halo = cv2.GaussianBlur(ring, (0, 0), HALO_BLUR * width)
    lit_ground = pixels * GROUND_LIGHT * (1 - SHADOW * shadow[:, :, None]) + HALO * halo[:, :, None] * pixels / 255
    shown = figures[:, :, None]
    done = np.clip(pixels * FIGURE_LIGHT * shown + lit_ground * (1 - shown), 0, 255).astype(np.uint8)
    rgba = cv2.cvtColor(done, cv2.COLOR_RGB2RGBA)
    rgba = cv2.resize(rgba, None, fx=SCALE, fy=SCALE, interpolation=cv2.INTER_AREA)
    return skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType, copy=True), side, above
