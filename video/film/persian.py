"""Persian text: joined letters, read from the right."""

from functools import cache

import skia

from .constants import ASSETS

TEXT_FACE, TITLE_FACE = "markazi.ttf", "nastaliq.ttf"
SCALE = 1.16  # Persian letters look smaller than Latin ones of the same size
RIGHT_TO_LEFT, END = "\u202b", "\u202c"  # keep full stops and Latin words in their place
ENDLESS = 1e5


def is_persian(words: str) -> bool:
    return any("\u0600" <= letter <= "\u06ff" for letter in words)


@cache
def fonts(face: str) -> skia.textlayout_FontCollection:
    provider = skia.textlayout_TypefaceFontProvider()
    provider.registerTypeface(skia.Typeface.MakeFromFile(str(ASSETS / face)), face)
    collection = skia.textlayout_FontCollection()
    collection.setDefaultFontManager(provider)
    return collection


def laid_out(words: str, size: float, paint: skia.Paint, face: str) -> skia.textlayout_Paragraph:
    style = skia.textlayout_TextStyle()
    style.setFontFamilies([face])
    style.setFontSize(size * SCALE)
    style.setForegroundPaint(paint)
    builder = skia.textlayout_ParagraphBuilder.make(skia.textlayout_ParagraphStyle(), fonts(face), skia.Unicodes.ICU.Make())
    builder.pushStyle(style)
    builder.addText(RIGHT_TO_LEFT + words + END)
    line = builder.Build()
    line.layout(ENDLESS)
    return line


@cache
def measure(words: str, size: float, face: str = TEXT_FACE) -> float:
    return laid_out(words, size, skia.Paint(), face).MaxIntrinsicWidth


def draw(canvas: skia.Canvas, words: str, left: float, baseline: float, size: float, paint: skia.Paint,
         face: str = TEXT_FACE) -> None:
    line = laid_out(words, size, paint, face)
    line.paint(canvas, left, baseline - line.AlphabeticBaseline)
