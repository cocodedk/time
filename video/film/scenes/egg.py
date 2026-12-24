"""The egg of the beginning, breaking open (shot 19)."""

import cv2
import numpy as np
import skia

from ..constants import CIRCLE_X, CIRCLE_Y, HEIGHT, WIDTH
from ..solid.egg_view import EGG_DOWN, OPENS, UNIT
from ..solids import solid
from ..stage import ramp
from .ink import shining

BLOOM = 0.35
# The rays out of the open egg are drawn small: by how much, from what brightness on, in how many doublings of reach, how
# much is left after each, how strong in the air and before the shell, and in what colour (just cool).
RAYS_SCALE, RAYS_FROM, RAYS_DOUBLINGS, RAYS_STEP, RAYS_FADE = 4, 0.72, 7, 0.014, 0.62
RAYS_STRENGTH, RAYS_ON_SHELL = 2.0, 0.10
RAYS_COLOR = (0.94, 0.97, 1.0)


def rays(t: float) -> skia.Image:
    """The light that streams out through the cracks: what is brightest in the picture, drawn out from the egg's middle."""
    full = skia.Surface(WIDTH, HEIGHT)
    solid(full.getCanvas(), "egg_opens", t)
    size, middle = (WIDTH // RAYS_SCALE, HEIGHT // RAYS_SCALE), (CIRCLE_X, CIRCLE_Y + EGG_DOWN * UNIT)
    pixels = cv2.resize(full.toarray(colorType=skia.kRGBA_8888_ColorType), size, interpolation=cv2.INTER_AREA)
    light = np.clip((pixels[..., :3].min(2).astype(np.float32) / 255 - RAYS_FROM) / (1 - RAYS_FROM), 0, 1)
    for i in range(RAYS_DOUBLINGS):
        larger = cv2.getRotationMatrix2D([place / RAYS_SCALE for place in middle], 0, 1 + RAYS_STEP * 2 ** i)
        light = (light + RAYS_FADE * cv2.warpAffine(light, larger, size)) / (1 + RAYS_FADE)
    colors = np.clip(light[..., None] * np.array(RAYS_COLOR, np.float32) * RAYS_STRENGTH, 0, 1) * 255
    return skia.Image.fromarray(np.dstack([colors, np.full(light.shape, 255)]).astype(np.uint8),
                                colorType=skia.kRGBA_8888_ColorType)


def draw_opening(canvas: skia.Canvas, t: float) -> None:
    """The egg at second t of shot 19: whole, then cracked, then open, with its rays behind it and a little before it."""
    broken = ramp(t, OPENS, 0.5)
    streams = rays(t) if broken > 0 else None

    def stream(strength: float) -> None:
        if streams:
            canvas.drawImageRect(streams, skia.Rect(WIDTH, HEIGHT), skia.SamplingOptions(skia.CubicResampler.Mitchell()),
                                 skia.Paint(BlendMode=skia.BlendMode.kPlus, Alphaf=strength))

    stream(broken)
    shining(canvas, lambda c: solid(c, "egg_opens", t), BLOOM * broken)
    stream(broken * RAYS_ON_SHELL)
