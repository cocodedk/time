"""Shot 11: Yama holds the wheel of life, and it turns inside his grip."""

from functools import cache

import cv2
import numpy as np
import skia

from ..constants import CIRCLE_X, CIRCLE_Y, MASKS
from ..stage import (
    SMOOTH,
    camera,
    clear,
    cutout,
    mix,
    picture,
    ramp,
    stars,
    with_alpha,
)

PICTURE = "yama.jpg"
FIGURE_MASK, FRONT_MASK = "11-yama.png", "11-front.png"

# The painted wheel, as fractions of the picture's width and height. It is a slightly flat circle.
WHEEL_X, WHEEL_Y = 0.4985, 0.5019
WHEEL_RX, WHEEL_RY = 0.3537, 0.2632

# What his fingers, teeth and legs hide of the wheel is filled from a clean stretch of the same rim:
# (from angle, to angle, degrees to turn the clean stretch).
FILLS = ((30, 75, -34), (105, 145, -30), (205, 238, -24), (300, 338, 27), (250, 268, 21), (268, 290, 27))
SHADOW_SOFT, SHADOW_DARK = 0.006, 0.85
FILL_MARGIN, FILL_SOFT = 0.006, 0.0015

TURN_SPEED = 6.0
UPRIGHT_AT = 7.4
# This shot ends wider and lower than the film's circle, so that his whole head with its crown is in the picture.
START_R, END_R, END_Y = 1120, 290, 532
PULL_START, PULL_SECONDS = 0.6, 4.0
REVEAL_START, REVEAL_SECONDS = 1.7, 2.2
UNSEEN = 0.07
PAINTED_BLUE = 0xFF1B2FA0
# How bright the painted blue is at each share of SKY_R from his head: it sinks into black like a night sky.
SKY_Y, SKY_R, SKY_FALL = 230, 1150, ((0, 0.72), (0.2, 0.6), (0.4, 0.38), (0.6, 0.18), (0.8, 0.05), (1, 0))
LIGHT_R, LIGHT_Y = 1050, 440
# What the photograph shows of black paint is set back to black, then a white lamp lifts the rest.
PAINT_BLACK, LAMP = 0.07, 0.2
DRIFT = 0.025


@cache
def whole_wheel() -> skia.Image:
    """The picture with the parts of the wheel that his body hides painted in."""
    art = picture(PICTURE).toarray(colorType=skia.kRGBA_8888_ColorType)
    high, wide = art.shape[:2]
    front = cv2.resize(cv2.imread(str(MASKS / FRONT_MASK), cv2.IMREAD_GRAYSCALE), (wide, high))
    margin = 2 * int(wide * FILL_MARGIN) + 1
    hidden = cv2.dilate(front, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (margin, margin)))
    middle = (WHEEL_X * wide, WHEEL_Y * high)
    rows, columns = np.mgrid[0:high, 0:wide]
    angle = np.degrees(np.arctan2(rows - middle[1], columns - middle[0])) % 360
    filled = art.astype(np.float32)
    for start, end, turn in FILLS:
        clean = cv2.warpAffine(art, cv2.getRotationMatrix2D(middle, -turn, 1), (wide, high), flags=cv2.INTER_CUBIC)
        part = np.where((angle > start) & (angle < end) & (hidden > 0), 1.0, 0.0).astype(np.float32)
        soft = cv2.GaussianBlur(part, (0, 0), wide * FILL_SOFT)[:, :, None]
        filled += (clean - filled) * soft
    return skia.Image.fromarray(filled.astype(np.uint8), colorType=skia.kRGBA_8888_ColorType).withDefaultMipmaps()


@cache
def grip_shadow() -> skia.Image:
    """The soft shadow his fingers, teeth and legs throw on the wheel."""
    solid = picture(PICTURE)
    wide, high = solid.width(), solid.height()
    front = cv2.resize(cv2.imread(str(MASKS / FRONT_MASK), cv2.IMREAD_GRAYSCALE), (wide, high))
    down = np.array([[1, 0, 0], [0, 1, wide * SHADOW_SOFT]], np.float32)
    soft = cv2.GaussianBlur(cv2.warpAffine(front, down, (wide, high)), (0, 0), wide * SHADOW_SOFT)
    black = np.zeros((high, wide, 4), np.uint8)
    black[:, :, 3] = soft * SHADOW_DARK
    return skia.Image.fromarray(black, colorType=skia.kRGBA_8888_ColorType).withDefaultMipmaps()


def grey(light: float) -> int:
    return skia.ColorSetRGB(*[round(255 * light)] * 3)


def draw_wheel(canvas: skia.Canvas, turn: float) -> None:
    """The wheel alone, turned inside its painted outline."""
    art = whole_wheel()
    wide, high = art.width(), art.height()
    x, y, rx, ry = WHEEL_X * wide, WHEEL_Y * high, WHEEL_RX * wide, WHEEL_RY * high
    canvas.save()
    canvas.translate(x, y)
    canvas.scale(1, ry / rx)
    canvas.rotate(turn)
    canvas.scale(1, rx / ry)
    shader = art.makeShader(skia.TileMode.kClamp, skia.TileMode.kClamp, SMOOTH, skia.Matrix.Translate(-x, -y))
    canvas.drawOval(skia.Rect(-rx, -ry, rx, ry), skia.Paint(Shader=shader, AntiAlias=True))
    canvas.restore()
    canvas.save()
    canvas.clipPath(skia.Path.Oval(skia.Rect(x - rx, y - ry, x + rx, y + ry)), True)
    canvas.drawImage(grip_shadow(), 0, 0, SMOOTH)
    canvas.restore()


def night(canvas: skia.Canvas, seen: float) -> None:
    """The painting's own blue behind him."""
    shares, lights = zip(*SKY_FALL, strict=True)
    blue = skia.GradientShader.MakeRadial((CIRCLE_X, SKY_Y), SKY_R, [with_alpha(PAINTED_BLUE, v * seen) for v in lights],
                                          list(shares))
    canvas.drawPaint(skia.Paint(Shader=blue))


def fall_of_light(canvas: skia.Canvas) -> None:
    """A clear white lamp on the wheel and his face; its light dies away along his arms and legs."""
    canvas.drawColor(grey(1 - PAINT_BLACK), skia.BlendMode.kColorBurn)
    lamp = skia.GradientShader.MakeRadial((CIRCLE_X, LIGHT_Y), LIGHT_R, [grey(LAMP), grey(LAMP), grey(0)], [0, 0.4, 1])
    canvas.drawPaint(skia.Paint(Shader=lamp, BlendMode=skia.BlendMode.kColorDodge))
    dark = skia.GradientShader.MakeRadial((CIRCLE_X, LIGHT_Y), LIGHT_R, [0, 0, 0xB0000000, 0xF6000000],
                                          [0, 0.4, 0.68, 0.95])
    canvas.drawPaint(skia.Paint(Shader=dark))


def yama(canvas: skia.Canvas, t: float, seconds: float) -> None:
    """Close on the turning wheel, then back to find who holds it."""
    clear(canvas)
    art = picture(PICTURE)
    wide, high = art.width(), art.height()
    back = ramp(t, PULL_START, PULL_SECONDS)
    radius = START_R * (END_R / START_R) ** back * mix(1 + DRIFT, 1 - DRIFT, t / seconds)
    zoom = radius / (wide * WHEEL_RX)
    seen = ramp(t, REVEAL_START, REVEAL_SECONDS)
    night(canvas, seen)
    stars(canvas, t, 0.8 * seen, seed=11)
    canvas.save()
    camera(canvas, WHEEL_X * wide, WHEEL_Y * high, zoom, CIRCLE_X, mix(CIRCLE_Y, END_Y, back))
    body = skia.Paint(ColorFilter=skia.ColorFilters.Blend(grey(mix(UNSEEN, 1, seen)), skia.BlendMode.kModulate))
    canvas.drawImage(cutout(PICTURE, FIGURE_MASK), 0, 0, SMOOTH, body)
    draw_wheel(canvas, TURN_SPEED * (t - UPRIGHT_AT))
    canvas.drawImage(cutout(PICTURE, FRONT_MASK), 0, 0, SMOOTH, body)
    canvas.restore()
    fall_of_light(canvas)
