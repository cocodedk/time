"""Shot 18: one whole day passes behind Brahma."""

import math
from functools import cache

import cv2
import numpy as np
import skia

from ..constants import CIRCLE_X, CIRCLE_Y, HEIGHT, WIDTH
from ..stage import SMOOTH, clear, cutout, ease, mix, with_alpha
from .night import wheeling_stars
from .sun import sunlight

FILE, MASK = "brahma.jpg", "18-brahma.png"
# The part of the picture that he fills (left, top, right, bottom, as fractions) and where that stands on screen.
BODY = (0.225, 0.105, 0.735, 0.895)
BODY_TOP, BODY_HEIGHT = 26, 1040
BODY_MIDDLE = 0.478
BULGE = 0.0225
RIM_POWER = 2.2
SUN_REACH, SUN_DIP = 1000, 830
LINGER = 0.45
# Light on the stone (red, green, blue): starlight, the light of day on the side that he turns to us, and the sun's own.
NIGHT_LIGHT, DAY_LIGHT = np.array([0.30, 0.34, 0.42], np.float32), np.array([0.46, 0.47, 0.50], np.float32)
SUNLIGHT = np.array([1.0, 0.985, 0.96], np.float32)
RAKING = 0.55
# The light behind him wraps round his edges: how far in pixels, and how strong.
WRAPS = ((3, 0.9), (16, 1.1))
POLISH = 0.10  # how much light even the darkest stone throws back at its edge


def sun_place(day: float) -> tuple[float, float, float]:
    """Where the sun is at `day` (0 to 1), and how high it stands (0 to 1). It lingers at noon."""
    side = 2 * day - 1
    angle = math.pi * (0.5 + 0.5 * mix(side ** 3, side, LINGER))
    height = math.sin(angle)
    return CIRCLE_X - SUN_REACH * math.cos(angle), CIRCLE_Y + SUN_DIP * (1 - height), height


@cache
def body() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """His pixels at screen size, his outline's softness, and which way the edge of the stone faces."""
    whole = cutout(FILE, MASK)
    left, right = BODY[0] * whole.width(), BODY[2] * whole.width()
    top, bottom = BODY[1] * whole.height(), BODY[3] * whole.height()
    width = round(BODY_HEIGHT * (right - left) / (bottom - top))
    surface = skia.Surface(width, BODY_HEIGHT)
    surface.getCanvas().clear(0)
    surface.getCanvas().drawImageRect(whole, skia.Rect(left, top, right, bottom),
                                      skia.Rect.MakeWH(width, BODY_HEIGHT), SMOOTH)
    rgba = surface.toarray(colorType=skia.kRGBA_8888_ColorType).astype(np.float32) / 255
    alpha = rgba[:, :, 3]
    soft = cv2.GaussianBlur(alpha, (0, 0), BULGE * width)
    out = np.stack([-cv2.Sobel(soft, cv2.CV_32F, 1, 0), -cv2.Sobel(soft, cv2.CV_32F, 0, 1)], axis=-1)
    return rgba[:, :, :3] * alpha[:, :, None], alpha, out / np.abs(out).max()


def lit_body(behind: np.ndarray, sun_x: float, sun_y: float, height: float) -> skia.Image:
    """The same stone against the light `behind` him. Only light is added: the stone itself is never redrawn."""
    stone, alpha, out = body()
    across = np.linspace(-1, 1, alpha.shape[1], dtype=np.float32)[None, :]
    toward = np.array([sun_x - CIRCLE_X, sun_y - CIRCLE_Y - 260], np.float32)
    toward /= np.linalg.norm(toward) + 200
    day = ease(height * 1.3)
    side = 1 + 0.75 * across * toward[0]
    front = side[:, :, None] * (NIGHT_LIGHT + (DAY_LIGHT - NIGHT_LIGHT) * day)
    rim = RAKING * np.clip(out @ toward, 0, 1) ** (1 / RIM_POWER) * mix(0.1, 1, day)
    open_light = behind * (1 - alpha[:, :, None])
    wrap = sum(strength * cv2.GaussianBlur(open_light, (0, 0), far) for far, strength in WRAPS)
    light = stone * front + (stone * 1.5 + POLISH * alpha[:, :, None]) * (rim[:, :, None] * SUNLIGHT + wrap)
    rgba = np.concatenate([np.minimum(light, alpha[:, :, None]), alpha[:, :, None]], axis=2)
    return skia.Image.fromarray((rgba * 255).astype(np.uint8), skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)


def brahma(canvas: skia.Canvas, t: float, seconds: float) -> None:
    """The sun rises behind him, crosses and sets, while he does not move."""
    clear(canvas)
    x, y, height = sun_place(t / seconds)
    wheeling_stars(canvas, t, mix(1, 0.45, ease(height * 1.2)))
    light, hidden = sunlight(x, y, t)
    sky = (np.dstack([light, np.maximum(hidden, light.max(axis=2))]) * 255).astype(np.uint8)
    canvas.drawImage(skia.Image.fromarray(sky, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), 0, 0)
    rows, columns = body()[1].shape
    left = round(WIDTH / 2 - (BODY_MIDDLE - BODY[0]) / (BODY[2] - BODY[0]) * columns)
    behind = light[BODY_TOP:BODY_TOP + rows, left:left + columns]
    canvas.drawImage(lit_body(behind, x, y, height), left, BODY_TOP)
    shade = skia.GradientShader.MakeLinear([(0, HEIGHT * 0.86), (0, HEIGHT)], [0, with_alpha(0, 0.8)])
    canvas.drawPaint(skia.Paint(Shader=shade))
