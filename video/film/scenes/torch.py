"""A white light on a stone relief: shape read from the photograph's own shading, then lit again by a moving lamp."""

from functools import cache

import cv2
import numpy as np
import skia

from ..constants import ASSETS, MASKS
from ..stage import SMOOTH

RELIEF = "lion.jpg"
MASK = "07-slab.png"
PLASTER_VALUE, PLASTER_COLOUR = 196, 24  # brighter and greyer than this is modern plaster
PLASTER_REACH = 25  # pixels around a repair from which its colour is taken
BEARD_PLASTER = (0.551, 0.246, 0.008, 0.014)  # a chip of plaster: centre and half size
BEARD_STONE = (0.007, 0.018)  # how far right and down the stone lies that covers the chip
DETAIL = ((1.5, 5, 0.35), (5, 16, 1.0), (16, 50, 2.2))  # blur sizes in pixels, and how deep that layer is cut
RELIEF_DEPTH = 0.062
FLATTEN = 0.15  # how much of the photograph's own light is taken out of the stone
CARVING, CARVING_REACH = 1.55, 28  # the photograph's own light and dark, made stronger within this many pixels

LAMP = """
uniform shader stone;
uniform shader shape;
uniform float3 lamp;
uniform float reach;
uniform float power;
half4 main(float2 p) {
    half4 s = shape.eval(p);
    half3 normal = normalize(s.rgb * 2 - 1);
    float3 away = float3(lamp.xy - p, lamp.z);
    float distance = length(away);
    float3 ray = away / distance;
    float fall = 1 / (1 + pow(distance / reach, 3.0));
    float facing = clamp(dot(float3(normal), ray) / (ray.z + 0.12), 0.06, 1.9);  // against a flat stone
    float shine = pow(max(dot(float3(normal), normalize(ray + float3(0, 0, 1))), 0), 24.0) * 0.10;
    half3 lit = (stone.eval(p).rgb * half(facing * (0.35 + 0.65 * ray.z)) + half(shine)) * half(fall * power);
    lit = 1 - exp(-lit);
    return half4(lit * smoothstep(0.4, 1.0, s.a), 1);
}
"""


@cache
def effect() -> skia.RuntimeEffect:
    return skia.RuntimeEffect.MakeForShader(LAMP)


def as_image(pixels: np.ndarray, alpha: np.ndarray) -> skia.Image:
    rgba = np.dstack([np.clip(pixels, 0, 255), alpha]).astype(np.uint8)
    return skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType,
                                copy=True)


def without_plaster(image: np.ndarray) -> np.ndarray:
    """Paints over the white repairs, so that only old stone catches the light."""
    height, width = image.shape[:2]
    x, y, half_wide, half_high = BEARD_PLASTER
    chip = np.zeros((height, width), np.float32)
    cv2.ellipse(chip, (int(x * width), int(y * height)), (int(half_wide * width), int(half_high * height)), 25, 0, 360,
                1, -1)
    chip = cv2.GaussianBlur(chip, (0, 0), 1.5)[:, :, None]
    beard = np.roll(image, (-int(BEARD_STONE[1] * height), -int(BEARD_STONE[0] * width)), (0, 1))
    image = (image * (1 - chip) + beard * chip).astype(np.uint8)
    small = cv2.GaussianBlur(image, (0, 0), 1)
    white = ((small.min(2) > PLASTER_VALUE) & (np.ptp(small, axis=2) < PLASTER_COLOUR)).astype(np.uint8)
    cover = cv2.GaussianBlur(cv2.dilate(white, np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 1.5)[:, :, None]
    old = cv2.medianBlur(image, PLASTER_REACH)
    grain = image.astype(np.float32) - cv2.GaussianBlur(image, (0, 0), 3)
    return np.clip(image * (1 - cover) + (old + grain * 0.5) * cover, 0, 255).astype(np.uint8)


@cache
def relief() -> tuple[skia.Image, skia.Image]:
    """The stone's colour in even light, and its shape as surface directions."""
    image = cv2.cvtColor(cv2.imread(str(ASSETS / RELIEF)), cv2.COLOR_BGR2RGB)
    image = cv2.bilateralFilter(without_plaster(image), 7, 28, 3)
    height, width = image.shape[:2]
    mask = cv2.resize(cv2.imread(str(MASKS / MASK), cv2.IMREAD_GRAYSCALE), (width, height))
    light = image.astype(np.float32).mean(2)
    depth = np.zeros_like(light)
    for fine, coarse, strength in DETAIL:
        depth += strength * (cv2.GaussianBlur(light, (0, 0), fine) - cv2.GaussianBlur(light, (0, 0), coarse))
    slope_x = -cv2.Sobel(depth, cv2.CV_32F, 1, 0, ksize=3) / 8 * RELIEF_DEPTH
    slope_y = -cv2.Sobel(depth, cv2.CV_32F, 0, 1, ksize=3) / 8 * RELIEF_DEPTH
    normal = np.dstack([slope_x, slope_y, np.ones_like(slope_x)])
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)
    around = cv2.GaussianBlur(light, (0, 0), CARVING_REACH)
    carved = np.clip(cv2.GaussianBlur(light, (0, 0), 0.8) / around, 0.1, 2) ** (CARVING - 1)
    even = image * (carved / (around / light.mean()) ** FLATTEN)[:, :, None]
    return as_image(even, np.full_like(mask, 255)), as_image(normal * 127.5 + 127.5, mask)


def lit_relief(canvas: skia.Canvas, x: float, y: float, height: float, reach: float, power: float) -> None:
    """Draws the relief at (0, 0) lit by a lamp at (x, y), `height` in front of it, all in picture pixels."""
    stone, shape = relief()
    builder = skia.RuntimeShaderBuilder(effect())
    clamp = skia.TileMode.kClamp
    builder.setChild("stone", stone.makeShader(clamp, clamp, SMOOTH))
    builder.setChild("shape", shape.makeShader(clamp, clamp, SMOOTH))
    builder.setUniform("lamp", [x, y, height])
    builder.setUniform("reach", reach)
    builder.setUniform("power", power)
    canvas.drawRect(skia.Rect(0, 0, stone.width(), stone.height()), skia.Paint(Shader=builder.makeShader()))
