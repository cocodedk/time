"""Shots 1 to 5, before anything: the question, the serpent's egg and the title here; the horse and the flames beside it."""

import math
from functools import cache

import cv2
import numpy as np
import skia

from ..constants import ASSETS, CIRCLE_X, CIRCLE_Y, DEEP_GOLD, GOLD, PALE_GOLD
from ..stage import (
    SMOOTH,
    camera,
    clamp,
    clear,
    font,
    glow,
    mix,
    ramp,
    star_field,
    stars,
    text,
)
from .egg import draw_egg
from .flames import twin_flames
from .horse import star_horse
from .ink import shining, smooth
from .shell import LIGHT

__all__ = ["serpent_and_egg", "star_horse", "title", "twin_flames", "who_made_time"]

EGG_ZOOM = (1.14, 1.0)
DRAWING_SECONDS = 5.7
CRACK_SECONDS, CRACK_AT_END = 3.4, 0.62

TITLE, TITLE_SIZE, TITLE_SPACING = "THE MAKERS OF TIME", 112, (16, 24)
TITLE_Y = CIRCLE_Y + 38
# The outer edge of the oval zodiac on the page, as fractions of its width and height.
OVAL = (
    (0.524, 0.112), (0.415, 0.131), (0.325, 0.165), (0.231, 0.237), (0.190, 0.300), (0.166, 0.371), (0.159,
    0.429), (0.161, 0.500), (0.168, 0.593), (0.188, 0.664), (0.244, 0.739), (0.320, 0.794), (0.419, 0.836),
    (0.535, 0.855), (0.655, 0.850), (0.755, 0.815), (0.853, 0.736), (0.908, 0.643), (0.927, 0.557), (0.932,
    0.500), (0.932, 0.429), (0.918, 0.357), (0.871, 0.268), (0.789, 0.189), (0.699, 0.139), (0.611, 0.118),
)
OVAL_PIXELS, OVAL_HALF_HEIGHT = 1100, 455
# A broken inscription beside the god's legs, painted out: its outline on the oval, in pixels.
INSCRIPTION = ((154, 673), (289, 673), (291, 684), (297, 698), (299, 712), (300, 741), (165, 741))
# The light that ends shot 2 and begins shot 3: when it breaks out, how long it grows, and how far it reaches.
LIGHT_AT, LIGHT_SECONDS, LIGHT_REACH = 10.15, 0.75, (300, 2400)


def flood(canvas: skia.Canvas, reach: float, alpha: float) -> None:
    """Golden-white light out of the shared circle."""
    light = skia.GradientShader.MakeRadial((CIRCLE_X, CIRCLE_Y), reach, [0xFFFFFFFF, LIGHT, 0xFFE9A94A, 0x00A8641E], [0, 0.3, 0.65, 1])
    canvas.drawPaint(skia.Paint(Shader=light, Alphaf=alpha))


def who_made_time(canvas: skia.Canvas, t: float, seconds: float) -> None:
    """Only the question, on black."""
    clear(canvas)
    stars(canvas, t, 0.35 * ramp(t, 1.5, 3))
    glow(canvas, CIRCLE_X, CIRCLE_Y, 700, alpha=0.10 * ramp(t, 0.5, 4))
    text(canvas, "Who made time?", CIRCLE_X, CIRCLE_Y + 30, 96, ramp(t, 1.2, 1.4), italic=True)


def serpent_and_egg(canvas: skia.Canvas, t: float, seconds: float) -> None:
    """The serpent draws itself around the egg, tightens, and the egg cracks until its light fills the frame."""
    clear(canvas)
    stars(canvas, t, 0.3 * ramp(t, 2, 4))
    canvas.save()
    camera(canvas, CIRCLE_X, CIRCLE_Y, mix(*EGG_ZOOM, ramp(t, 0, 6)), CIRCLE_X, CIRCLE_Y)
    crack = CRACK_AT_END * ramp(t, seconds - CRACK_SECONDS, CRACK_SECONDS)
    draw_egg(canvas, t, ramp(t, 4.5, 4.5), crack, shown=clamp((t - 0.3) / DRAWING_SECONDS))
    canvas.restore()
    light = ramp(t, LIGHT_AT, LIGHT_SECONDS)
    flood(canvas, mix(*LIGHT_REACH, light), clamp(light * 3))


@cache
def phanes() -> skia.Image:
    """The old engraving of Phanes in his zodiac, turned from black ink on paper into lines of golden light."""
    page = cv2.imread(str(ASSETS / "phanes.jpg"), cv2.IMREAD_GRAYSCALE)
    edge = smooth(OVAL, closed=True) * page.shape[::-1]
    inside = cv2.fillPoly(np.zeros(page.shape, np.uint8), [edge.astype(np.int32)], 255)
    x, y, w, h = cv2.boundingRect(inside)
    paper = cv2.GaussianBlur(cv2.dilate(page, np.ones((51, 51))), (0, 0), 50).astype(np.float32)
    line = np.clip((0.77 - page / paper) / 0.45, 0, 1) * (cv2.GaussianBlur(inside, (0, 0), 3) / 255)
    line = cv2.resize(line[y:y + h, x:x + w], (round(OVAL_PIXELS * w / h), OVAL_PIXELS), interpolation=cv2.INTER_AREA)
    cv2.fillPoly(line, [np.array(INSCRIPTION)], 0)
    gold = np.array([255, 205, 120], np.float32)
    pixels = np.dstack([line[..., None] * gold, line * 255]).astype(np.uint8)
    info = skia.ImageInfo.Make(line.shape[1], line.shape[0], skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)
    return skia.Image.MakeRasterCopy(skia.Pixmap(info, pixels, line.shape[1] * 4)).withDefaultMipmaps()


def title_words(canvas: skia.Canvas, spacing: float, alpha: float) -> None:
    """The film's title in wide capitals of polished gold."""
    face = font(TITLE_SIZE, weight=600)
    steps = [face.measureText(letter) + spacing for letter in TITLE]
    left = CIRCLE_X - (sum(steps) - spacing) / 2
    blob = skia.TextBlob.MakeFromPosTextH(TITLE, [left + sum(steps[:i]) for i in range(len(steps))], TITLE_Y, face)
    metal = skia.GradientShader.MakeLinear([(0, TITLE_Y - 78), (0, TITLE_Y + 4)], [0xFFFFF8E2, PALE_GOLD, GOLD], [0, 0.45, 1])
    canvas.drawTextBlob(blob, 0, 0, skia.Paint(Color=0xFF000000, Alphaf=alpha,
                                               MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 16)))
    canvas.drawTextBlob(blob, 0, 0, skia.Paint(Shader=metal, AntiAlias=True, Alphaf=alpha))


def title(canvas: skia.Canvas, t: float, seconds: float) -> None:
    """Light flies apart into stars, and out of it come Phanes and the name of the film."""
    clear(canvas)
    flown = 1 - (1 - clamp(t / 3.2)) ** 4
    sparks = skia.Path()
    for x, y, size, phase in star_field(3, 700):
        reach = flown * (1.02 + 0.012 * t) * (0.94 + 0.06 * math.sin(phase))
        sparks.addCircle(CIRCLE_X + (x - CIRCLE_X) * reach, CIRCLE_Y + (y - CIRCLE_Y) * reach, min(size, 2.6))

    def scene(c: skia.Canvas) -> None:
        c.drawPath(sparks, skia.Paint(Color=PALE_GOLD, AntiAlias=True, Alphaf=mix(1, 0.5, ramp(t, 1, 3))))
        c.save()
        image = phanes()
        zoom = 2 * OVAL_HALF_HEIGHT / OVAL_PIXELS * (0.97 + 0.01 * t)
        camera(c, image.width() / 2, image.height() / 2, zoom, CIRCLE_X, CIRCLE_Y)
        c.drawImage(image, 0, 0, SMOOTH, skia.Paint(Alphaf=ramp(t, 0.5, 1) * mix(1, 0.42, ramp(t, 1.5, 1.8))))
        c.restore()

    shining(canvas, scene, 0.7)
    shade = skia.GradientShader.MakeLinear([(0, TITLE_Y - 190), (0, TITLE_Y + 120)], [0, 0xC0050408, 0xC0050408, 0], [0, 0.4, 0.66, 1])
    canvas.drawPaint(skia.Paint(Shader=shade, Alphaf=ramp(t, 1.4, 1.2)))
    glow(canvas, CIRCLE_X, CIRCLE_Y, 1300, DEEP_GOLD, mix(1, 0.25, ramp(t, 0.8, 2.5)))
    title_words(canvas, mix(*TITLE_SPACING, clamp(t / seconds)), ramp(t, 1.5, 1.2))
    flood(canvas, mix(LIGHT_REACH[1], 500, ramp(t, 0.2, 1.8)), 1 - ramp(t, 0.5, 1.5))
