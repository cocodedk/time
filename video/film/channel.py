"""Draws what the YouTube channel wears: python -m film.channel 1 (how many films are out).

Writes the picture, the watermark, the banner and film 1's thumbnail into channel/ beside the film.
"""

import argparse
import math

import skia

from .constants import CIRCLE_X, HEIGHT, OUT, WHITE, WIDTH
from .persian import is_persian
from .scenes.night import wheeling_stars
from .solids import solid
from .stage import measure, text
from .words import WORDS

FILMS = 12
PICTURE, WATERMARK = 800, 300
BANNER, SAFE = (2560, 1440), (1544, 422)  # YouTube shows only the middle strip on a phone
# The egg as Blender drew it: the scene, the second with the fairest light, and where its middle and top are, in pixels.
EGG, EGG_AT, EGG_Y, EGG_HALF = "egg_opens", 6.6, 525, 350
# The emblem, as parts of the ring's radius.
EGG_SIZE, MARK_FROM, MARK_WIDTH = 0.7, 0.84, 0.065
UNLIT, GLOW = 0.3, 0.05
NAME_SIZE, PROMISE_SIZE = 120, 50
# Film 1's thumbnail: the serpent, enlarged and moved aside for the words.
SERPENT, SERPENT_AT, SERPENT_ZOOM, SERPENT_X, SERPENT_Y = "serpent", 7.0, 1.22, 1330, 610
THUMB_SIZE, THUMB_STEP, THUMB_EDGE = 230, 235, 90
RING_RADIUS, RING_FROM_EDGE = 78, 110


def ring(canvas: skia.Canvas, x: float, y: float, radius: float, lit: int) -> None:
    """Twelve marks. The first film lights the one at one o'clock, the last the one at the top."""
    for film in range(1, FILMS + 1):
        angle = math.tau * film / FILMS
        across, up = math.sin(angle), -math.cos(angle)
        ends = [x + across * radius * MARK_FROM, y + up * radius * MARK_FROM, x + across * radius, y + up * radius]
        paint = skia.Paint(Color=WHITE, StrokeWidth=radius * MARK_WIDTH, StrokeCap=skia.Paint.kRound_Cap, AntiAlias=True,
                           Alphaf=1 if film <= lit else UNLIT)
        if film <= lit:
            shine = skia.Paint(paint)
            shine.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, radius * GLOW))
            canvas.drawLine(*ends, shine)
        canvas.drawLine(*ends, paint)


def placed(canvas: skia.Canvas, scene: str, at: float, zoom: float, x: float, y: float) -> None:
    """A solid scene with the middle of its egg at (x, y)."""
    canvas.save()
    canvas.translate(x, y)
    canvas.scale(zoom, zoom)
    canvas.translate(-CIRCLE_X, -EGG_Y)
    solid(canvas, scene, at)
    canvas.restore()


def emblem(canvas: skia.Canvas, x: float, y: float, radius: float, lit: int) -> None:
    """The egg inside its ring."""
    placed(canvas, EGG, EGG_AT, radius * EGG_SIZE / EGG_HALF, x, y)
    ring(canvas, x, y, radius, lit)


def badge(size: int, share: float, lit: int, ground: int) -> skia.Surface:
    """The emblem alone on a square."""
    surface = skia.Surface(size, size)
    surface.getCanvas().clear(ground)
    emblem(surface.getCanvas(), size / 2, size / 2, size / 2 * share, lit)
    return surface


def banner(lit: int) -> skia.Surface:
    """Star trails, and in the strip every screen shows the emblem with name and promise. In Persian it starts from the right."""
    wide, high = BANNER
    surface = skia.Surface(wide, high)
    canvas = surface.getCanvas()
    canvas.clear(skia.ColorBLACK)
    canvas.save()
    canvas.scale(wide / WIDTH, high / HEIGHT)
    wheeling_stars(canvas, 0, 0.5, 16)
    canvas.restore()
    lines = (WORDS["channel"], NAME_SIZE, 10), (WORDS["promise"], PROMISE_SIZE, 95)
    persian, radius = is_persian(WORDS["promise"]), SAFE[1] / 2 * 0.92
    words, gap = max(measure(line, size) for line, size, _ in lines), radius * 0.45
    left, middle = (wide - 2 * radius - gap - words) / 2, high / 2
    emblem(canvas, wide - left - radius if persian else left + radius, middle, radius, lit)
    for line, size, down in lines:
        start = left + words - measure(line, size) if persian else left + 2 * radius + gap
        text(canvas, line, start, middle + down, size, centered=False)
    return surface


def thumbnail(lit: int) -> skia.Surface:
    """The serpent on black, a few large words, and the ring in the corner. In Persian it is the other way round."""
    surface = skia.Surface(WIDTH, HEIGHT)
    canvas = surface.getCanvas()
    canvas.clear(skia.ColorBLACK)
    lines = WORDS["thumbnail"].split("\n")
    persian = is_persian(lines[0])
    placed(canvas, SERPENT, SERPENT_AT, SERPENT_ZOOM, WIDTH - SERPENT_X if persian else SERPENT_X, SERPENT_Y)
    first = HEIGHT / 2 - (len(lines) - 1) * THUMB_STEP / 2 + THUMB_SIZE * 0.3
    for i, line in enumerate(lines):
        start = WIDTH - THUMB_EDGE - measure(line, THUMB_SIZE) if persian else THUMB_EDGE
        text(canvas, line, start, first + i * THUMB_STEP, THUMB_SIZE, centered=False)
    ring(canvas, WIDTH - RING_FROM_EDGE if persian else RING_FROM_EDGE, RING_FROM_EDGE, RING_RADIUS, lit)
    return surface


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("lit", type=int, choices=range(1, FILMS + 1))
    lit = parser.parse_args().lit
    folder = OUT / "channel"
    folder.mkdir(parents=True, exist_ok=True)
    for name, surface in (("picture", badge(PICTURE, 0.82, lit, skia.ColorBLACK)),
                          ("watermark", badge(WATERMARK, 0.92, lit, skia.ColorTRANSPARENT)),
                          ("banner", banner(lit)), ("thumbnail", thumbnail(lit))):
        surface.makeImageSnapshot().save(str(folder / f"{name}.png"), skia.kPNG)
    print(folder)


if __name__ == "__main__":
    main()
