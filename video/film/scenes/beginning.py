"""Shots 1 to 5, before anything: the question, the serpent's egg and the title here; the horse and the flames beside it."""

import math
from functools import cache

import cv2
import numpy as np
import skia

from .. import persian
from ..constants import ASSETS, CIRCLE_X, CIRCLE_Y, LINE, WHITE
from ..shots import load_shots
from ..solids import solid
from ..stage import (
    SMOOTH,
    camera,
    clamp,
    clear,
    font,
    mix,
    ramp,
    star_field,
    stars,
    text,
)
from ..words import WORDS
from .flames import twin_flames
from .horse import star_horse
from .ink import shining, smooth

__all__ = ["serpent_and_egg", "star_horse", "title", "twin_flames", "who_made_time"]

QUESTION_SIZE, QUESTION_Y = 80, CIRCLE_Y + 85
SKY_ALPHA = 0.3

TITLE, TITLE_SIZE, TITLE_SPACING = WORDS["title"], 112, (16, 24)
PERSIAN_TITLE_SIZE = 128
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
# Shot 3: how long the serpent takes to sink into the dark, and when the engraving comes out of it.
SINK_SECONDS = 1.6
PHANES_AT, PHANES_SECONDS = 1.0, 1.4
SERPENT_SECONDS = next(shot.seconds for shot in load_shots() if shot.id == 2)


def who_made_time(canvas: skia.Canvas, t: float, seconds: float) -> None:
    """The question, in the dark face of an egg that one slow lamp brings out of the night."""
    clear(canvas)
    stars(canvas, t, 0.35 * ramp(t, 1.5, 3))
    solid(canvas, "egg", t)
    text(canvas, WORDS["question"], CIRCLE_X, QUESTION_Y, QUESTION_SIZE, ramp(t, 1.2, 1.4), italic=True)


def serpent_and_egg(canvas: skia.Canvas, t: float, seconds: float) -> None:
    """The serpent lies round the egg in the dark, tightens slowly, and its wings and heads come into the light."""
    clear(canvas)
    stars(canvas, t, SKY_ALPHA * ramp(t, 0, 4))
    solid(canvas, "serpent", t)


@cache
def phanes() -> skia.Image:
    """The old engraving of Phanes in his zodiac, turned from black ink on paper into lines of white light."""
    page = cv2.imread(str(ASSETS / "phanes.jpg"), cv2.IMREAD_GRAYSCALE)
    edge = smooth(OVAL, closed=True) * page.shape[::-1]
    inside = cv2.fillPoly(np.zeros(page.shape, np.uint8), [edge.astype(np.int32)], 255)
    x, y, w, h = cv2.boundingRect(inside)
    paper = cv2.GaussianBlur(cv2.dilate(page, np.ones((51, 51))), (0, 0), 50).astype(np.float32)
    line = np.clip((0.77 - page / paper) / 0.45, 0, 1) * (cv2.GaussianBlur(inside, (0, 0), 3) / 255)
    line = cv2.resize(line[y:y + h, x:x + w], (round(OVAL_PIXELS * w / h), OVAL_PIXELS), interpolation=cv2.INTER_AREA)
    cv2.fillPoly(line, [np.array(INSCRIPTION)], 0)
    pixels = np.repeat((line * 255).astype(np.uint8)[..., None], 4, axis=2)
    info = skia.ImageInfo.Make(line.shape[1], line.shape[0], skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)
    return skia.Image.MakeRasterCopy(skia.Pixmap(info, pixels, line.shape[1] * 4)).withDefaultMipmaps()


def title_words(canvas: skia.Canvas, spacing: float, alpha: float) -> None:
    """The film's title: wide white capitals, or Nastaliq, whose joined letters cannot be spread."""
    silver = skia.GradientShader.MakeLinear([(0, TITLE_Y - 78), (0, TITLE_Y + 4)], [WHITE, WHITE, LINE], [0, 0.45, 1])
    shadow = skia.Paint(Color=0xFF000000, Alphaf=alpha, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 16))
    bright = skia.Paint(Shader=silver, AntiAlias=True, Alphaf=alpha)
    if persian.is_persian(TITLE):
        left = CIRCLE_X - persian.measure(TITLE, PERSIAN_TITLE_SIZE, persian.TITLE_FACE) / 2
        for paint in (shadow, bright):
            persian.draw(canvas, TITLE, left, TITLE_Y, PERSIAN_TITLE_SIZE, paint, persian.TITLE_FACE)
        return
    face = font(TITLE_SIZE, weight=600)
    steps = [face.measureText(letter) + spacing for letter in TITLE]
    left = CIRCLE_X - (sum(steps) - spacing) / 2
    blob = skia.TextBlob.MakeFromPosTextH(TITLE, [left + sum(steps[:i]) for i in range(len(steps))], TITLE_Y, face)
    canvas.drawTextBlob(blob, 0, 0, shadow)
    canvas.drawTextBlob(blob, 0, 0, bright)


def title(canvas: skia.Canvas, t: float, seconds: float) -> None:
    """The serpent sinks into the dark; stars fly out of the egg, and in its place come Phanes and the name of the film."""
    clear(canvas)
    stars(canvas, SERPENT_SECONDS + t, SKY_ALPHA * (1 - ramp(t, 0.4, 2)))
    solid(canvas, "serpent", SERPENT_SECONDS + t, 1 - ramp(t, 0.2, SINK_SECONDS))
    flown = 1 - (1 - clamp((t - 0.4) / 3.6)) ** 3
    sparks = skia.Path()
    for x, y, size, phase in star_field(3, 700):
        reach = flown * (1.02 + 0.012 * t) * (0.94 + 0.06 * math.sin(phase))
        sparks.addCircle(CIRCLE_X + (x - CIRCLE_X) * reach, CIRCLE_Y + (y - CIRCLE_Y) * reach, min(size, 2.6))

    def scene(c: skia.Canvas) -> None:
        c.drawPath(sparks, skia.Paint(Color=WHITE, AntiAlias=True, Alphaf=ramp(t, 0.4, 0.8) * mix(0.9, 0.5, ramp(t, 1.5, 3))))
        c.save()
        image = phanes()
        zoom = 2 * OVAL_HALF_HEIGHT / OVAL_PIXELS * (0.97 + 0.01 * t)
        camera(c, image.width() / 2, image.height() / 2, zoom, CIRCLE_X, CIRCLE_Y)
        c.drawImage(image, 0, 0, SMOOTH, skia.Paint(
            Alphaf=ramp(t, PHANES_AT, PHANES_SECONDS) * mix(0.9, 0.42, ramp(t, 1.8, 1.8))))
        c.restore()

    shining(canvas, scene, 0.5)
    shade = skia.GradientShader.MakeLinear([(0, TITLE_Y - 190), (0, TITLE_Y + 120)], [0, 0xC0000000, 0xC0000000, 0], [0, 0.4, 0.66, 1])
    canvas.drawPaint(skia.Paint(Shader=shade, Alphaf=ramp(t, 1.4, 1.2)))
    title_words(canvas, mix(*TITLE_SPACING, clamp(t / seconds)), ramp(t, 1.5, 1.2))
