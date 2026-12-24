"""The blue statuette of Thoth, cut from its studio picture and lit by the Moon and by the light he wins."""

from functools import cache

import cv2
import numpy as np
import skia

from ..constants import ASSETS, MASKS
from ..stage import SMOOTH, glow

PICTURE = "thoth.jpg"
MASK = "09-thoth.png"
BOX = (0.375, 0.61, 0.19, 0.86)  # the figure in its picture: left, right, top, bottom
TALL = 1100  # pixels it is kept at, a little more than it is shown
MOONLIGHT = np.array([0.62, 0.66, 0.68], np.float32)
WON_LIGHT = np.array([1.16, 1.0, 0.84], np.float32)
MOON_RIM, SUN_RIM = np.array([190, 170, 125], np.float32), np.array([255, 196, 96], np.float32)
RIM = 9  # pixels of light along his left edge
DARK_SIDE = 0.16


def lit(figure: np.ndarray, mask: np.ndarray, light: np.ndarray, rim: np.ndarray, reach: float) -> skia.Image:
    """The figure under one light from the left. `reach` is how far across him it comes."""
    height, width = mask.shape
    across = np.linspace(0, 1, width, dtype=np.float32)[None, :, None]
    down = np.linspace(0, 1, height, dtype=np.float32)[:, None, None]
    fall = DARK_SIDE + (1 - DARK_SIDE) * np.exp(-((across / reach) ** 2)) * (1 - 0.55 * down**2)
    edge = np.clip(mask - np.roll(mask, RIM, 1), 0, 1)
    edge = cv2.GaussianBlur(edge, (0, 0), RIM / 3)[:, :, None] * (1 - 0.5 * down)
    pixels = 255 * (figure / 255) ** 1.25 * light * fall + rim * edge
    rgba = np.dstack([np.clip(pixels, 0, 255), mask * 255]).astype(np.uint8)
    return skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType,
                                copy=True).withDefaultMipmaps()


@cache
def figures() -> tuple[skia.Image, skia.Image]:
    """Thoth in moonlight, and Thoth in the light of the new suns."""
    image = cv2.cvtColor(cv2.imread(str(ASSETS / PICTURE)), cv2.COLOR_BGR2RGB)
    mask = cv2.imread(str(MASKS / MASK), cv2.IMREAD_GRAYSCALE)
    height, width = image.shape[:2]
    mask = cv2.resize(mask, (width, height))
    left, right, top, bottom = BOX
    part = slice(int(top * height), int(bottom * height)), slice(int(left * width), int(right * width))
    size = (round(TALL * (right - left) * width / ((bottom - top) * height)), TALL)
    figure = cv2.resize(image[part], size, interpolation=cv2.INTER_AREA).astype(np.float32)
    small = cv2.resize(mask[part], size, interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    return lit(figure, small, MOONLIGHT, MOON_RIM, 0.55), lit(figure, small, WON_LIGHT, SUN_RIM, 0.95)


def thoth(canvas: skia.Canvas, x: float, foot: float, tall: float, seen: float, won: float) -> None:
    """Thoth standing at x with his base at `foot`. `won` from 0 to 1 is how much of the new light is on him."""
    moonlit, sunlit = figures()
    wide = tall * moonlit.width() / moonlit.height()
    glow(canvas, x, foot - tall * 0.55, tall * 0.62, alpha=0.05 * seen + 0.09 * won)
    place = skia.Rect.MakeXYWH(x - wide / 2, foot - tall, wide, tall)
    canvas.drawImageRect(moonlit, place, SMOOTH, skia.Paint(Alphaf=seen))
    if won > 0:
        canvas.drawImageRect(sunlit, place, SMOOTH, skia.Paint(Alphaf=won * seen))
