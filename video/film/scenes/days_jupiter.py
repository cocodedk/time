"""Shot 14: Brihaspati rises on his lotus in front of his planet, Jupiter."""

import math
from functools import cache

import cv2
import numpy as np
import skia

from ..constants import CIRCLE_R, CIRCLE_X, CIRCLE_Y, HEIGHT, NIGHT_BLUE, WIDTH
from ..stage import (
    SMOOTH,
    camera,
    clear,
    cutout,
    draw_picture,
    ease,
    glow,
    mix,
    stars,
    vignette,
    with_alpha,
)

GOD, GOD_MASK = "brihaspati.jpg", "14-brihaspati.png"
GOD_WIDTH_START, GOD_WIDTH_END = 0.312, 0.328  # parts of the screen's width
GOD_FOCUS = (0.487, 0.42)  # the point of the painting that ends up on the planet's centre
LIFT, RISE = 48, 110  # where he ends above the planet's centre, and how far below that he starts
PAPER_EDGE = 5  # pixels of the painting along the outline that still hold the light of the paper
CALM = 0.85  # how much of the painting's strong colour is kept
SHADOW_BLUR, SHADOW_STRENGTH, SHADOW_PIXELS = 11, 0.62, 400

MAP_WIDTH, MAP_HEIGHT = 1600, 800
SPIN, TILT = 0.022, math.radians(-5)
# Jupiter's belts and zones from the north pole to the south: place (0 to 1) and colour.
BANDS = (
    (0.00, (92, 84, 84)), (0.13, (122, 108, 98)), (0.20, (150, 130, 112)), (0.25, (112, 82, 64)),
    (0.29, (186, 160, 130)), (0.35, (206, 184, 152)), (0.385, (146, 88, 56)), (0.43, (128, 70, 44)),
    (0.455, (196, 160, 122)), (0.50, (222, 202, 168)), (0.545, (206, 176, 138)), (0.565, (142, 86, 58)),
    (0.62, (120, 72, 50)), (0.65, (192, 162, 130)), (0.71, (200, 176, 146)), (0.74, (136, 104, 84)),
    (0.80, (152, 130, 112)), (0.88, (112, 100, 96)), (1.00, (84, 78, 82)),
)
SPOT_X, SPOT_Y, SPOT_WIDTH, SPOT_HEIGHT = 0.30, 0.628, 0.036, 0.034
SPOT_COLOUR = (172, 78, 48)
PLANET_LIGHT = 0xFFE09A50

SHADER = """
uniform shader map;
uniform float2 centre; uniform float radius; uniform float spin; uniform float2 tilt; uniform float2 size;

half4 main(float2 at) {
    float2 d = (at - centre) / radius;
    float r = length(d);
    float z = sqrt(max(1.0 - r * r, 0.0));
    float2 p = float2(tilt.x * d.x - tilt.y * d.y, tilt.y * d.x + tilt.x * d.y);
    float2 place = float2(atan(p.x, z) / 6.2831853 + spin, asin(clamp(p.y, -1.0, 1.0)) / 3.14159265 + 0.5);
    float3 colour = map.eval(place * size).rgb * float3(1.10, 1.0, 0.86);
    float sun = clamp(dot(float3(d, z), float3(-0.36, -0.30, 0.88)), 0.0, 1.0);
    float light = (0.06 + 1.12 * sun) * (0.45 + 0.60 * pow(z, 0.6));
    float edge = clamp((1.0 - r) * radius / 2.5, 0.0, 1.0);
    return half4(half3(colour * light * edge), edge);
}
"""


def cloud(rng: np.random.Generator, long: float, high: float) -> np.ndarray:
    """Smooth noise from -1 to 1 that closes on itself, so the planet has no seam. Sizes are parts of the map."""
    fx, fy = np.fft.fftfreq(MAP_WIDTH) * MAP_WIDTH, np.fft.fftfreq(MAP_HEIGHT) * MAP_HEIGHT
    keep = np.exp(-((fx[None, :] * long) ** 2 + (fy[:, None] * high) ** 2) * 4)
    noise = np.fft.ifft2(np.fft.fft2(rng.normal(size=(MAP_HEIGHT, MAP_WIDTH))) * keep).real
    return noise / np.abs(noise).max()


@cache
def planet_map() -> skia.Image:
    """Jupiter's clouds unrolled: bands that curl into each other, fine streaks and the red spot."""
    rng = np.random.default_rng(12)
    y, x = np.mgrid[0:MAP_HEIGHT, 0:MAP_WIDTH].astype(np.float32)
    x, y = x / MAP_WIDTH, y / MAP_HEIGHT
    across, down = (x - SPOT_X) / SPOT_WIDTH, (y - SPOT_Y) / SPOT_HEIGHT
    away = np.hypot(across, down)
    bent = y + 0.016 * cloud(rng, 0.035, 0.02) + 0.011 * cloud(rng, 0.012, 0.010) + 0.006 * cloud(rng, 0.004, 0.004)
    bent -= 0.030 * np.sign(down) * np.exp(-((away - 0.6) ** 2)) * (away < 3)
    shift = (cloud(rng, 0.02, 0.012) * 60).astype(int)
    rows, columns = np.mgrid[0:MAP_HEIGHT, 0:MAP_WIDTH]
    streaks = cloud(rng, 0.05, 0.0035)[(rows + shift // 4) % MAP_HEIGHT, (columns + shift) % MAP_WIDTH]
    places = [place for place, _ in BANDS]
    colour = np.dstack([np.interp(bent, places, [c[i] for _, c in BANDS]) for i in range(3)])
    colour *= (1 + 0.42 * streaks + 0.12 * cloud(rng, 0.006, 0.004))[:, :, None]
    swirl = 1 + 0.10 * np.sin(away * 11 + np.arctan2(down, across))
    spot = np.clip((1.05 - away) * 4, 0, 1)[:, :, None]
    colour = colour * (1 - spot) + np.array(SPOT_COLOUR) * swirl[:, :, None] * spot
    colour *= 1 + 0.25 * np.exp(-((away - 1.25) ** 2) * 30)[:, :, None]
    rgba = cv2.cvtColor(np.clip(colour, 0, 255).astype(np.uint8), cv2.COLOR_RGB2RGBA)
    return skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType)


@cache
def planet_effect() -> skia.RuntimeEffect:
    return skia.RuntimeEffect.MakeForShader(SHADER)


def planet(canvas: skia.Canvas, t: float) -> None:
    """The slowly spinning planet on the film's shared circle."""
    linear = skia.SamplingOptions(skia.FilterMode.kLinear)
    builder = skia.RuntimeShaderBuilder(planet_effect())
    builder.setChild("map", planet_map().makeShader(skia.TileMode.kRepeat, skia.TileMode.kClamp, linear))
    values = {"centre": (CIRCLE_X, CIRCLE_Y), "radius": float(CIRCLE_R), "spin": -SPIN * t,
              "tilt": (math.cos(TILT), math.sin(TILT)), "size": (float(MAP_WIDTH), float(MAP_HEIGHT))}
    for name, value in values.items():
        builder.setUniform(name, value)
    canvas.drawCircle(CIRCLE_X, CIRCLE_Y, CIRCLE_R + 1, skia.Paint(Shader=builder.makeShader()))


@cache
def brihaspati_cutout() -> skia.Image:
    """The god without the paper's pale rim: a slightly smaller outline, its colour taken from just inside, and calmer."""
    whole = cutout(GOD, GOD_MASK).toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType)
    colour, alpha = whole[:, :, :3].astype(np.float32), whole[:, :, 3]
    small = cv2.erode(alpha, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (PAPER_EDGE, PAPER_EDGE)))
    inside = cv2.erode(small, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))).astype(np.float32) / 255
    near = cv2.GaussianBlur(inside, (0, 0), 1.5)[:, :, None]
    spread = cv2.GaussianBlur(colour * inside[:, :, None], (0, 0), 1.5) / np.maximum(near, 1e-3)
    colour += (np.minimum(spread, colour) - colour) * (1 - inside[:, :, None])
    grey = colour @ np.array((0.299, 0.587, 0.114), np.float32)
    colour = np.clip(mix(grey[:, :, None], colour, CALM), 0, 255) * (small[:, :, None] / 255)
    rgba = np.dstack([colour, small]).astype(np.uint8)
    info = skia.ImageInfo.Make(rgba.shape[1], rgba.shape[0], skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)
    return skia.Image.MakeRasterCopy(skia.Pixmap(info, rgba, rgba.shape[1] * 4)).withDefaultMipmaps()


@cache
def shadow() -> skia.Image:
    """The god's soft shadow on the planet, small, because it has no detail."""
    god = brihaspati_cutout()
    size = (SHADOW_PIXELS, round(SHADOW_PIXELS * god.height() / god.width()))
    alpha = cv2.resize(god.toarray()[:, :, 3], size, interpolation=cv2.INTER_AREA)
    black = np.zeros((*alpha.shape, 4), np.uint8)
    black[:, :, 3] = cv2.GaussianBlur(alpha, (0, 0), SHADOW_BLUR)
    return skia.Image.fromarray(black, colorType=skia.kRGBA_8888_ColorType)


@cache
def night() -> skia.Image:
    """The deep sky with the planet's warm light in it, drawn once."""
    surface = skia.Surface.MakeRaster(skia.ImageInfo.MakeN32Premul(WIDTH, HEIGHT))
    canvas = surface.getCanvas()
    clear(canvas)
    blue = skia.GradientShader.MakeRadial((CIRCLE_X, CIRCLE_Y), WIDTH * 0.62, [NIGHT_BLUE, with_alpha(NIGHT_BLUE, 0)])
    canvas.drawPaint(skia.Paint(Shader=blue, Dither=True))
    glow(canvas, CIRCLE_X, CIRCLE_Y, CIRCLE_R * 1.75, PLANET_LIGHT, 0.42)
    vignette(canvas, 0.7)
    return surface.makeImageSnapshot()


def brihaspati(canvas: skia.Canvas, t: float, seconds: float) -> None:
    """The planet stands in a deep night; the god rises before it, unhurried."""
    canvas.drawImage(night(), 0, 0)
    stars(canvas, t, 0.7, seed=14)
    planet(canvas, t)
    god, rise = brihaspati_cutout(), RISE * (1 - ease(t / (seconds * 1.05))) - LIFT
    zoom = mix(GOD_WIDTH_START, GOD_WIDTH_END, ease(t / seconds)) * WIDTH / god.width()
    disc = skia.Path()
    disc.addCircle(CIRCLE_X, CIRCLE_Y, CIRCLE_R)
    place = (god.width() * GOD_FOCUS[0], god.height() * GOD_FOCUS[1], zoom, CIRCLE_X, CIRCLE_Y + rise)
    canvas.save()
    canvas.clipPath(disc, True)
    camera(canvas, *place)
    whole = skia.Rect(0, 0, god.width(), god.height())
    canvas.drawImageRect(shadow(), whole.makeOffset(24, 30), SMOOTH, skia.Paint(Alphaf=SHADOW_STRENGTH))
    canvas.restore()
    canvas.save()
    camera(canvas, *place)
    draw_picture(canvas, god)
    canvas.restore()
    top = HEIGHT * 0.8
    below = skia.GradientShader.MakeLinear([(0, top), (0, HEIGHT)], [0, with_alpha(0, 0.75)])
    canvas.drawRect(skia.Rect(0, top, WIDTH, HEIGHT), skia.Paint(Shader=below))
