"""Shot 18: one whole day passes behind Brahma."""

import math
from functools import cache

import cv2
import numpy as np
import skia

from ..constants import CIRCLE_R, CIRCLE_X, CIRCLE_Y, HEIGHT, WIDTH
from ..stage import SMOOTH, clear, cutout, ease, mix, with_alpha
from .night import wheeling_stars
from .sun import draw_sun

FILE, MASK = "brahma.jpg", "18-brahma.png"
# The part of the picture that he fills (left, top, right, bottom, as fractions) and where that stands on screen.
BODY = (0.225, 0.105, 0.735, 0.895)
BODY_TOP, BODY_HEIGHT = 26, 1040
BODY_MIDDLE = 0.478
BULGE = 0.0225
RIM_POWER = 2.2
SUN_REACH, SUN_DIP = 1000, 830
LINGER = 0.45
# The dark ground he sits on: the noon sun just touches it. The caption stands below this line.
HORIZON = CIRCLE_Y + CIRCLE_R
# How dark the air is at each height above the horizon, in pixels. It meets the shade that lies behind the caption.
AIR = ((290, 0), (220, 0.04), (130, 0.17), (16, 0.2), (0, 1))
# Light on the stone (red, green, blue): starlight, daylight, and the sun's own light along his edges.
NIGHT_LIGHT, DAY_LIGHT = np.array([0.36, 0.40, 0.48], np.float32), np.array([0.92, 0.92, 0.92], np.float32)
SUNLIGHT = np.array([1.0, 0.94, 0.78], np.float32)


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


def lit_body(sun_x: float, sun_y: float, height: float) -> skia.Image:
    """The same stone under the light of this hour. Only light is added: the stone itself is never redrawn."""
    stone, alpha, out = body()
    columns = alpha.shape[1]
    across = np.linspace(-1, 1, columns, dtype=np.float32)[None, :]
    toward = np.array([sun_x - CIRCLE_X, sun_y - CIRCLE_Y - 260], np.float32)
    toward /= np.linalg.norm(toward) + 200
    day = ease(height * 1.3)
    side = 1 + 0.75 * across * toward[0]
    front = side[:, :, None] * (NIGHT_LIGHT + (DAY_LIGHT - NIGHT_LIGHT) * day)
    rim = np.clip(out @ toward, 0, 1) ** (1 / RIM_POWER) * mix(0.1, 1, day)
    light = stone * front + (stone * 1.5 + 0.08 * alpha[:, :, None]) * rim[:, :, None] * SUNLIGHT
    rgba = np.concatenate([np.minimum(light, alpha[:, :, None]), alpha[:, :, None]], axis=2)
    return skia.Image.fromarray((rgba * 255).astype(np.uint8), skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)


def ground(canvas: skia.Canvas) -> None:
    """Air that dims the sky a little towards the horizon, and black land below it."""
    top = AIR[0][0]
    shade = skia.GradientShader.MakeLinear([(0, HORIZON - top), (0, HORIZON)], [with_alpha(0, dark) for _, dark in AIR],
                                           [1 - above / top for above, _ in AIR])
    canvas.drawPaint(skia.Paint(Shader=shade))


def brahma(canvas: skia.Canvas, t: float, seconds: float) -> None:
    """The sun rises behind him, crosses and sets, while he does not move."""
    clear(canvas)
    x, y, height = sun_place(t / seconds)
    wheeling_stars(canvas, t, mix(1, 0.45, ease(height * 1.2)))
    draw_sun(canvas, x, y, t)
    ground(canvas)
    image = lit_body(x, y, height)
    middle = (BODY_MIDDLE - BODY[0]) / (BODY[2] - BODY[0]) * image.width()
    canvas.drawImage(image, WIDTH / 2 - middle, BODY_TOP, SMOOTH)
    shade = skia.GradientShader.MakeLinear([(0, HEIGHT * 0.86), (0, HEIGHT)], [0, with_alpha(0, 0.8)])
    canvas.drawPaint(skia.Paint(Shader=shade))
