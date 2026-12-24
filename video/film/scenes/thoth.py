"""The blue statuette of Thoth, cut from its studio picture and lit by the Moon, the board and the light he wins."""

from functools import cache

import cv2
import numpy as np
import skia

from ..constants import ASSETS, MASKS
from ..stage import SMOOTH, glow, mix

PICTURE = "thoth.jpg"
MASK = "09-thoth.png"
BOX = (0.375, 0.61, 0.19, 0.86)  # the figure in its picture: left, right, top, bottom
TALL = 1100  # pixels it is kept at, a little more than it is shown
MOONLIGHT = np.array([0.62, 0.66, 0.68], np.float32)
WON_LIGHT = np.array([1.08, 0.86, 0.70], np.float32)
CALM = 0.3  # how much of the glaze's turquoise is taken out
MOON_RIM, SUN_RIM = np.array([70, 62, 46], np.float32), np.array([110, 80, 36], np.float32)
RIM, RIM_SOFT = 14, 9  # pixels of light along his left edge, and its blur
BOARD_LIGHT = np.array([255, 160, 58], np.float32)
BOARD_AT, BOARD_REACH = (-0.1, 0.66), (1.0, 0.34)  # where its glow comes from and how far, in parts of the figure
BOARD_FIRST, BOARD_LAST = 0.6, 0.85  # its strength before and after the light is won
DARK_SIDE = 0.16


def lit(figure: np.ndarray, mask: np.ndarray, light: np.ndarray, rim: np.ndarray, reach: float) -> skia.Image:
    """The figure under one light from the left. `reach` is how far across him it comes."""
    height, width = mask.shape
    across = np.linspace(0, 1, width, dtype=np.float32)[None, :, None]
    down = np.linspace(0, 1, height, dtype=np.float32)[:, None, None]
    fall = DARK_SIDE + (1 - DARK_SIDE) * np.exp(-((across / reach) ** 2)) * (1 - 0.55 * down**2)
    edge = np.clip(mask - np.roll(mask, RIM, 1), 0, 1)
    edge = cv2.GaussianBlur(edge, (0, 0), RIM_SOFT)[:, :, None] * (1 - 0.5 * down)
    pixels = 255 * (figure / 255) ** 1.25 * light * fall + rim * edge
    return as_image(pixels, mask)


def as_image(pixels: np.ndarray, mask: np.ndarray) -> skia.Image:
    rgba = np.dstack([np.clip(pixels, 0, 255), mask * 255]).astype(np.uint8)
    return skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType,
                                copy=True).withDefaultMipmaps()


def board_glow(figure: np.ndarray, mask: np.ndarray) -> skia.Image:
    """Only the gold that the board throws up on his front."""
    height, width = mask.shape
    across = (np.linspace(0, 1, width, dtype=np.float32)[None, :, None] - BOARD_AT[0]) / BOARD_REACH[0]
    down = (np.linspace(0, 1, height, dtype=np.float32)[:, None, None] - BOARD_AT[1]) / BOARD_REACH[1]
    shape = figure.mean(2, keepdims=True) / 255
    return as_image(BOARD_LIGHT * shape * np.exp(-(across**2) - down**2), mask)


@cache
def figures() -> tuple[skia.Image, skia.Image, skia.Image]:
    """Thoth in moonlight, in the light of the new suns, and the board's glow on him."""
    image = cv2.cvtColor(cv2.imread(str(ASSETS / PICTURE)), cv2.COLOR_BGR2RGB)
    mask = cv2.imread(str(MASKS / MASK), cv2.IMREAD_GRAYSCALE)
    height, width = image.shape[:2]
    mask = cv2.resize(mask, (width, height))
    left, right, top, bottom = BOX
    part = slice(int(top * height), int(bottom * height)), slice(int(left * width), int(right * width))
    size = (round(TALL * (right - left) * width / ((bottom - top) * height)), TALL)
    figure = cv2.resize(image[part], size, interpolation=cv2.INTER_AREA).astype(np.float32)
    small = cv2.resize(mask[part], size, interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    glaze = figure + (figure.mean(2, keepdims=True) - figure) * CALM
    return (lit(glaze, small, MOONLIGHT, MOON_RIM, 0.55), lit(glaze, small, WON_LIGHT, SUN_RIM, 0.95),
            board_glow(figure, small))


def thoth(canvas: skia.Canvas, x: float, foot: float, tall: float, seen: float, won: float) -> None:
    """Thoth standing at x with his base at `foot`. `won` from 0 to 1 is how much of the new light is on him."""
    moonlit, sunlit, golden = figures()
    wide = tall * moonlit.width() / moonlit.height()
    glow(canvas, x, foot - tall * 0.55, tall * 0.62, alpha=0.05 * seen + 0.09 * won)
    place = skia.Rect.MakeXYWH(x - wide / 2, foot - tall, wide, tall)
    canvas.drawImageRect(moonlit, place, SMOOTH, skia.Paint(Alphaf=seen))
    if won > 0:
        canvas.drawImageRect(sunlit, place, SMOOTH, skia.Paint(Alphaf=won * seen))
    canvas.drawImageRect(golden, place, SMOOTH, skia.Paint(
        Alphaf=seen * mix(BOARD_FIRST, BOARD_LAST, won), BlendMode=skia.BlendMode.kPlus))
