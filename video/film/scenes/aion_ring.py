"""Aion's mosaic up to its own black border, and its zodiac ring: laid flat, and turned under the picture."""

from functools import cache

import cv2
import numpy as np
import skia

from ..constants import ASSETS, MASKS

PICTURE = "aion.jpg"
MASK = "06-ring.png"
BORDER = ((31, 30), (2090, 32), (2092, 1909), (38, 1915))  # corners in pixels, just inside the border's outer edge
EDGE = 3  # how many pixels soft that edge is
CENTRE = (0.4306, 0.3798)  # of the picture's width and height
STRIP_WIDTH, STRIP_HEIGHT = 3780, 100
FEATHER_ANGLE = 15  # degrees over which the strip's own light is evened out

WHITE_BLOCK, WHITE_SHARE = 38, 80  # white tesserae are looked for in blocks this wide, at this percentile
WHITE_LEAST, WHITE_COLOUR = 165, 38  # darker or more coloured than this is not a white tessera
WHITE = 226  # how bright white tesserae become

# The zodiac band every five degrees, clockwise from the right: its inner and outer edge in thousandths of the width.
INNER = (253, 253, 253, 254, 255, 256, 259, 264, 270, 275, 277, 281, 285, 289, 292, 295, 297, 297, 297, 297, 297, 296,
         294, 292, 287, 281, 277, 273, 266, 266, 263, 259, 256, 254, 253, 253, 253, 254, 254, 255, 255, 256, 258, 260,
         262, 264, 267, 270, 275, 278, 283, 288, 295, 298, 304, 306, 305, 303, 297, 291, 284, 279, 276, 273, 270, 267,
         265, 262, 260, 258, 255, 253)
OUTER = (298, 297, 297, 296, 296, 296, 299, 303, 306, 308, 309, 312, 314, 317, 320, 322, 324, 325, 326, 328, 329, 330,
         329, 329, 325, 321, 318, 316, 312, 310, 307, 305, 302, 300, 299, 299, 300, 300, 300, 301, 301, 302, 304, 306,
         308, 309, 313, 315, 315, 315, 314, 314, 314, 314, 315, 317, 321, 324, 321, 318, 316, 314, 312, 309, 308, 305,
         304, 303, 302, 301, 300, 300)
# How far (degrees) the painted dividers lean, because the mosaic shows the ring at a slant.
LEAN_AT, LEAN = (0, 30, 100, 125, 145, 162, 183, 219, 253, 280, 293, 307, 326, 360), \
    (0.3, 1, 4, 5, 5, 3, 1.2, -1, -1, 2, 3.5, 2.5, 1.5, 0.3)
# Where bodies or the ring's twist hide the signs, others are repeated: (from, to) in place of (from, to), in degrees.
REPEATED = (
    ((27, 47), (218.5, 236.5)), ((47, 66), (306.5, 325.5)), ((66, 86), (201, 218.5)), ((86, 106), (325.5, 345)),
    ((106, 125), (236.5, 252.5)), ((252.5, 270), (161.5, 183)), ((270, 288), (125, 144.5)),
    ((288, 306.5), (183, 201)),
)


def edges(degrees: np.ndarray, width: float) -> tuple[np.ndarray, np.ndarray]:
    """The band's inner and outer radius in pixels at these angles."""
    at = np.arange(len(INNER) + 1) * 360 / len(INNER)
    inner, outer = (np.interp(degrees % 360, at, (*side, side[0])) * width / 1000 for side in (INNER, OUTER))
    return inner, outer


def lean(degrees: np.ndarray) -> np.ndarray:
    return np.interp(degrees % 360, LEAN_AT, LEAN)


def bends(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """The terms of a smooth, bowl-shaped light over the picture; x and y run from -1 to 1."""
    return np.stack([np.ones_like(x), x, y, x * x, x * y, y * y], axis=-1)


@cache
def mosaic() -> np.ndarray:
    """The photograph in red, green and blue, in even light: its white tesserae are white everywhere."""
    image = cv2.cvtColor(cv2.imread(str(ASSETS / PICTURE)), cv2.COLOR_BGR2RGB)
    rows, columns = image.shape[0] // WHITE_BLOCK, image.shape[1] // WHITE_BLOCK
    blocks = image[:rows * WHITE_BLOCK, :columns * WHITE_BLOCK].reshape(rows, WHITE_BLOCK, columns, WHITE_BLOCK, 3)
    found = np.percentile(blocks, WHITE_SHARE, axis=(1, 3))
    white = (found.min(axis=2) > WHITE_LEAST) & (np.ptp(found, axis=2) < WHITE_COLOUR)
    x, y = np.meshgrid(np.linspace(-1, 1, columns), np.linspace(-1, 1, rows))
    shape = np.linalg.lstsq(bends(x[white], y[white]), found[white], rcond=None)[0]
    light = cv2.resize((bends(x, y) @ shape).astype(np.float32), image.shape[1::-1], interpolation=cv2.INTER_CUBIC)
    return np.clip(image * (WHITE / light), 0, 255).astype(np.uint8)


@cache
def bordered_mosaic() -> skia.Image:
    """The mosaic, clear outside its black border."""
    inside = np.zeros(mosaic().shape[:2], np.uint8)
    cv2.fillConvexPoly(inside, np.array(BORDER), 255)
    rgba = np.dstack([mosaic(), cv2.blur(inside, (EDGE, EDGE))])
    return skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType, copy=True).withDefaultMipmaps()


@cache
def strip() -> np.ndarray:
    """The ring laid flat, 360 degrees wide, in even light and with every hidden sign filled in."""
    image = mosaic()
    height, width = image.shape[:2]
    turn = np.arange(STRIP_WIDTH) * 360 / STRIP_WIDTH
    for (start, end), (source_start, source_end) in REPEATED:
        inside = (turn >= start) & (turn < end)
        turn[inside] = source_start + (turn[inside] - start) * (source_end - source_start) / (end - start)
    across = (np.arange(STRIP_HEIGHT) + 0.5)[:, None] / STRIP_HEIGHT
    angle = turn[None] + lean(turn)[None] * (across - 0.5)
    inner, outer = edges(angle, width)
    radius = inner + (outer - inner) * across
    x = CENTRE[0] * width + radius * np.cos(np.radians(angle))
    y = CENTRE[1] * height + radius * np.sin(np.radians(angle))
    flat = cv2.remap(image, x.astype(np.float32), y.astype(np.float32), cv2.INTER_CUBIC).astype(np.float32)
    light = cv2.GaussianBlur(np.hstack([flat.mean(0, keepdims=True)] * 3), (0, 0), FEATHER_ANGLE * STRIP_WIDTH / 360)
    even = flat / light[:, STRIP_WIDTH:2 * STRIP_WIDTH] * flat.mean((0, 1))
    return cv2.cvtColor(np.clip(even, 0, 255).astype(np.uint8), cv2.COLOR_RGB2RGBA)


@cache
def layout() -> tuple[int, int, np.ndarray, np.ndarray, np.ndarray]:
    """Left, top, then for each pixel of the ring's box: its place along and across the strip, and the mask."""
    height, width = mosaic().shape[:2]
    mask = cv2.resize(cv2.imread(str(MASKS / MASK), cv2.IMREAD_GRAYSCALE), (width, height),
                      interpolation=cv2.INTER_CUBIC)
    left, top, wide, high = cv2.boundingRect(mask)
    x = np.arange(left, left + wide)[None] - CENTRE[0] * width
    y = np.arange(top, top + high)[:, None] - CENTRE[1] * height
    angle, radius = np.degrees(np.arctan2(y, x)) % 360, np.hypot(x, y)
    inner, outer = edges(angle, width)
    across = np.clip((radius - inner) / (outer - inner), 0, 1)
    along = (angle - lean(angle) * (across - 0.5)) * STRIP_WIDTH / 360
    return left, top, along.astype(np.float32), (across * (STRIP_HEIGHT - 1)).astype(np.float32), \
        mask[top:top + high, left:left + wide]


def turned_ring(degrees: float) -> tuple[skia.Image, int, int]:
    """The ring turned clockwise, clear where bodies stand before it, and its left and top in the picture."""
    left, top, along, across, mask = layout()
    pixels = cv2.remap(strip(), along - np.float32(degrees * STRIP_WIDTH / 360), across, cv2.INTER_LINEAR,
                       borderMode=cv2.BORDER_WRAP)
    pixels[:, :, 3] = mask
    return skia.Image.fromarray(pixels, colorType=skia.kRGBA_8888_ColorType, copy=True).withDefaultMipmaps(), left, top
