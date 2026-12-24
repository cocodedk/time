"""Shared drawing helpers: pictures, camera moves, light, gold lines and text."""

import math
from functools import cache

import numpy as np
import skia

from . import persian
from .constants import (
    ASSETS,
    BLACK,
    CAPTION_BOTTOM,
    CAPTION_FADE,
    CAPTION_IN,
    CAPTION_SIZE,
    CAPTION_X,
    HEIGHT,
    LINE,
    MASKS,
    WHITE,
    WIDTH,
)

SMOOTH = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
SHADOW = 0xE0000000


def clamp(x: float) -> float:
    return max(0.0, min(1.0, x))


def ease(x: float) -> float:
    """0 to 1 with a soft start and stop."""
    x = clamp(x)
    return x * x * (3 - 2 * x)


def ramp(t: float, start: float, seconds: float) -> float:
    """Eased 0 to 1 that begins at `start` and takes `seconds`."""
    return ease((t - start) / seconds)


def mix(a: float, b: float, x: float) -> float:
    return a + (b - a) * x


def with_alpha(color: int, alpha: float) -> int:
    return (int(255 * clamp(alpha)) << 24) | (color & 0xFFFFFF)


@cache
def picture(file: str) -> skia.Image:
    """A downloaded picture, by its file name in assets.json."""
    return skia.Image.open(str(ASSETS / file)).withDefaultMipmaps()


@cache
def cutout(file: str, mask: str) -> skia.Image:
    """The picture with everything outside the mask (white on black PNG in video/masks) made clear."""
    rgba = skia.Image.open(str(ASSETS / file)).toarray(colorType=skia.kRGBA_8888_ColorType).copy()
    alpha = skia.Image.open(str(MASKS / mask)).resize(rgba.shape[1], rgba.shape[0]).toarray()[:, :, 0]
    rgba[:, :, 3] = alpha
    rgba[:, :, :3] = (rgba[:, :, :3].astype(np.uint16) * alpha[:, :, None] // 255).astype(np.uint8)
    info = skia.ImageInfo.Make(rgba.shape[1], rgba.shape[0], skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)
    return skia.Image.MakeRasterCopy(skia.Pixmap(info, rgba, rgba.shape[1] * 4)).withDefaultMipmaps()


def clear(canvas: skia.Canvas) -> None:
    canvas.clear(BLACK)


def camera(canvas: skia.Canvas, focus_x: float, focus_y: float, zoom: float, at_x: float = WIDTH / 2,
           at_y: float = HEIGHT / 2, turn: float = 0) -> None:
    """Puts picture point (focus_x, focus_y) at screen point (at_x, at_y). Call between save() and restore()."""
    canvas.translate(at_x, at_y)
    canvas.rotate(turn)
    canvas.scale(zoom, zoom)
    canvas.translate(-focus_x, -focus_y)


def draw_picture(canvas: skia.Canvas, image: skia.Image, alpha: float = 1) -> None:
    """Draws the picture at (0, 0) under the current camera."""
    canvas.drawImage(image, 0, 0, SMOOTH, skia.Paint(Alphaf=clamp(alpha)))


def glow(canvas: skia.Canvas, x: float, y: float, radius: float, color: int = LINE, alpha: float = 1) -> None:
    """A soft round light that adds to what is under it."""
    shader = skia.GradientShader.MakeRadial((x, y), max(radius, 1), [with_alpha(color, alpha), with_alpha(color, 0)])
    canvas.drawCircle(x, y, radius, skia.Paint(Shader=shader, BlendMode=skia.BlendMode.kPlus, AntiAlias=True))


def bright_line(canvas: skia.Canvas, path: skia.Path, width: float = 4, shown: float = 1, alpha: float = 1,
              color: int = LINE) -> None:
    """A glowing line. `shown` from 0 to 1 draws it as if by hand."""
    if shown <= 0 or alpha <= 0:
        return
    effect = skia.TrimPathEffect.Make(0, clamp(shown)) if shown < 1 else None
    for extra, blur, strength in ((width * 4, width * 4, 0.35), (width, 0, 1.0)):
        canvas.drawPath(path, skia.Paint(
            Style=skia.Paint.kStroke_Style, StrokeWidth=extra, Color=with_alpha(color, alpha * strength), AntiAlias=True,
            StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join, PathEffect=effect,
            BlendMode=skia.BlendMode.kPlus if blur else skia.BlendMode.kSrcOver,
            MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur) if blur else None))


@cache
def star_field(seed: int, count: int) -> tuple[tuple[float, float, float, float], ...]:
    rng = np.random.default_rng(seed)
    return tuple(zip(rng.uniform(0, WIDTH, count), rng.uniform(0, HEIGHT, count), 0.6 + rng.pareto(3, count),
                     rng.uniform(0, math.tau, count), strict=True))


def stars(canvas: skia.Canvas, t: float, alpha: float = 1, seed: int = 1, count: int = 420) -> None:
    """A quiet, slightly twinkling sky."""
    for x, y, size, phase in star_field(seed, count):
        shine = alpha * (0.45 + 0.3 * math.sin(phase + t * 1.3))
        canvas.drawCircle(x, y, min(size, 3), skia.Paint(Color=with_alpha(WHITE, shine), AntiAlias=True))


def vignette(canvas: skia.Canvas, strength: float = 0.75, x: float = WIDTH / 2, y: float = HEIGHT / 2,
             radius: float = 1150) -> None:
    """Darkens the edges so the eye stays on the god."""
    shader = skia.GradientShader.MakeRadial((x, y), radius, [0x00000000, 0x00000000, with_alpha(0, strength)],
                                            [0, 0.45, 1])
    canvas.drawPaint(skia.Paint(Shader=shader))


@cache
def font(size: float, italic: bool = False, weight: int = 500) -> skia.Font:
    face = skia.Typeface.MakeFromFile(str(ASSETS / ("garamond-italic.ttf" if italic else "garamond.ttf")))
    axis = skia.FontArguments.VariationPosition.Coordinate(int.from_bytes(b"wght"), weight)
    position = skia.FontArguments.VariationPosition(skia.FontArguments.VariationPosition.Coordinates([axis]))
    made = skia.Font(face.makeClone(skia.FontArguments().setVariationDesignPosition(position)), size)
    made.setEdging(skia.Font.Edging.kAntiAlias)
    made.setSubpixel(True)
    return made


def measure(words: str, size: float, italic: bool = False) -> float:
    """The width of a line of text."""
    return persian.measure(words, size) if persian.is_persian(words) else font(size, italic).measureText(words)


def text(canvas: skia.Canvas, words: str, x: float, y: float, size: float, alpha: float = 1, centered: bool = True,
         italic: bool = False, color: int = WHITE) -> None:
    """One line of text on a soft shadow. (x, y) is the baseline's middle, or its left end."""
    if alpha <= 0:
        return
    left = x - measure(words, size, italic) / 2 if centered else x
    shadow = skia.Paint(Color=with_alpha(SHADOW, alpha * 0.9), AntiAlias=True,
                        MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, size / 6))
    for down, paint in ((2, shadow), (0, skia.Paint(Color=with_alpha(color, alpha), AntiAlias=True))):
        if persian.is_persian(words):
            persian.draw(canvas, words, left, y + down, size, paint)
        else:
            canvas.drawTextBlob(skia.TextBlob.MakeFromString(words, font(size, italic)), left, y + down, paint)


def caption(canvas: skia.Canvas, words: str, t: float, until: float) -> None:
    """The small caption at the lower left, gone by `until`, with a soft dark patch behind it."""
    shown = ramp(t, CAPTION_IN, CAPTION_FADE) * (1 - ramp(t, until - CAPTION_FADE, CAPTION_FADE))
    if not words or shown <= 0:
        return
    shader = skia.GradientShader.MakeLinear([(0, HEIGHT - 330), (0, HEIGHT)], [0, with_alpha(0, 0.8 * shown)])
    canvas.drawRect(skia.Rect(0, HEIGHT - 330, WIDTH, HEIGHT), skia.Paint(Shader=shader))
    lines, step = words.split("\n"), CAPTION_SIZE * 1.25
    widest = max(measure(line, CAPTION_SIZE) for line in lines)
    for i, line in enumerate(lines):
        y = HEIGHT - CAPTION_BOTTOM - (len(lines) - 1 - i) * step
        indent = widest - measure(line, CAPTION_SIZE) if persian.is_persian(line) else 0  # read from the right
        text(canvas, line, CAPTION_X + indent, y, CAPTION_SIZE, shown, centered=False)
