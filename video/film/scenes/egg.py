"""The egg: with the winged, three-headed serpent of time round it (shots 2 and 3), and breaking open (shot 19)."""

import cv2
import numpy as np
import skia

from ..constants import CIRCLE_X, CIRCLE_Y, GREY, HEIGHT, LINE, WHITE, WIDTH
from ..solid.egg_view import EGG_DOWN, NECK_TIPS, OPENS, UNIT, draw_back, sway
from ..solids import solid
from ..stage import clamp, ramp
from .heads import head
from .ink import shining

BLOOM = 0.35
# How high each head is, and how far it leans.
HEADS = {"bull": (178, -7), "man": (172, 0), "lion": (170, 7)}
ABOVE_NECK = 48
# In seconds: when the pen begins the heads, and how long it takes.
HEADS_AT, HEADS_SECONDS = 1.8, 4.6
# The rays out of the open egg are drawn small: by how much, from what brightness on, in how many doublings of reach, how
# much is left after each, how strong in the air and before the shell, and in what colour (almost white, since a weak
# yellow on black looks brown).
RAYS_SCALE, RAYS_FROM, RAYS_DOUBLINGS, RAYS_STEP, RAYS_FADE = 4, 0.72, 7, 0.014, 0.62
RAYS_STRENGTH, RAYS_ON_SHELL = 2.0, 0.10
RAYS_COLOR = (1.0, 0.965, 0.87)


def draw_heads(canvas: skia.Canvas, t: float) -> None:
    """The heads on their necks, as Blender's camera sees them: a bull's, a lion's, and a god's face between them."""
    zoom = draw_back(t)
    canvas.translate(CIRCLE_X, CIRCLE_Y)
    canvas.scale(zoom, zoom)
    canvas.translate(0, EGG_DOWN * UNIT)
    ink = skia.GradientShader.MakeRadial((-150, -420), 700, [WHITE, LINE, GREY], [0, 0.5, 1])
    for name, (size, lean) in HEADS.items():
        (x, z), (dx, dz) = NECK_TIPS[name], sway(name, t)
        head(canvas, name, (x + dx) * UNIT, -(z + dz) * UNIT - ABOVE_NECK, size, lean + 25 * dx,
             clamp((t - HEADS_AT) / HEADS_SECONDS), ink)


def draw_serpent(canvas: skia.Canvas, t: float, alpha: float = 1) -> None:
    """The egg in the serpent's coils at second t of shot 2. Draws over what is there; clear the canvas first."""
    solid(canvas, "serpent", t, alpha)
    shining(canvas, lambda c: draw_heads(c, t), BLOOM, alpha * ramp(t, HEADS_AT, 0.3))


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


def draw_opening(canvas: skia.Canvas, t: float, alpha: float) -> None:
    """The egg at second t of shot 19: whole, then cracked, then open, with its rays behind it and a little before it."""
    broken = ramp(t, OPENS, 0.5)
    streams = rays(t) if broken > 0 else None

    def stream(strength: float) -> None:
        if streams:
            canvas.drawImageRect(streams, skia.Rect(WIDTH, HEIGHT), skia.SamplingOptions(skia.CubicResampler.Mitchell()),
                                 skia.Paint(BlendMode=skia.BlendMode.kPlus, Alphaf=strength))

    stream(broken)
    shining(canvas, lambda c: solid(c, "egg_opens", t), BLOOM * broken, alpha)
    stream(broken * RAYS_ON_SHELL)
