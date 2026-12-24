"""The wheeling night sky of shots 18 to 20, and the light that ends 19 and begins 20."""

import math
from functools import cache

import cv2
import numpy as np
import skia
from scipy import fft

from ..constants import CIRCLE_R, CIRCLE_X, CIRCLE_Y, HEIGHT, WIDTH
from ..stage import SMOOTH, clamp, mix, with_alpha

WHEEL_DEGREES = 6
SKY_RADIUS = math.hypot(max(CIRCLE_X, WIDTH - CIRCLE_X), max(CIRCLE_Y, HEIGHT - CIRCLE_Y)) + 10
SKY_SIZE = round(2 * SKY_RADIUS)

# The bright stars: how many, how steeply their number falls with size, and the tints real stars have.
STAR_COUNT, STAR_SEED = 620, 19
STAR_FALL, STAR_SMALL, STAR_LARGE = 2.6, 0.5, 2.6
STAR_TINTS = (0xFFFFFF, 0xDCE7FF, 0xC4D6FF, 0xFFF6E4)
TWINKLE = 0.18
TRAIL_ALPHA = 0.5

# The Milky Way (its light in red, green and blue, up to 255) and the faint stars, which are thicker in it. The faint
# stars are gone once the trails are FAINT_TRAIL degrees long.
BAND_WIDTH, BAND_TILT, BAND_SHIFT = 0.17, 0.62, 0.22
BAND_LIGHT, DEEP_BLUE = (19.0, 22.0, 31.0), (2.0, 3.5, 9.0)
CLOUD_ROUGHNESS = 1.4
FAINT_COUNT, FAINT_SOFT, FAINT_TRAIL = 7000, 0.75, 9

# The light, from its middle out: its colour, how strong it is, where that stands when it fills the frame and where when
# it is a spark. When full, its solid part (FLOOD_SOLID) reaches past the screen's corners. It thins out as white, since
# a weak yellow on black looks brown.
FLOOD_SOLID = 0.7
FLOOD_LIGHT = ((0xFFFFFF, 1.0, 0.0, 0.0), (0xFFFCEC, 1.0, 0.45, 0.03), (0xFFF8DE, 1.0, FLOOD_SOLID, 0.07),
               (0xFFFAEA, 0.86, 0.76, 0.12), (0xFFFCF4, 0.55, 0.83, 0.21), (0xFCFDFF, 0.25, 0.89, 0.36),
               (0xF4F6FF, 0.07, 0.95, 0.62), (0xF4F6FF, 0.0, 1.0, 1.0))
FLOOD_SMALL, FLOOD_FULL = CIRCLE_R * 0.3, SKY_RADIUS / FLOOD_SOLID


@cache
def polar_stars() -> tuple[tuple[float, float, float, float, int], ...]:
    """Distance from the pole, angle, size, twinkle phase and tint of each bright star."""
    rng = np.random.default_rng(STAR_SEED)
    return tuple(zip(SKY_RADIUS * np.sqrt(rng.uniform(0, 1, STAR_COUNT)), rng.uniform(0, 360, STAR_COUNT),
                     np.minimum(STAR_SMALL * (1 + rng.pareto(STAR_FALL, STAR_COUNT)), STAR_LARGE),
                     rng.uniform(0, math.tau, STAR_COUNT), rng.choice(STAR_TINTS, STAR_COUNT).tolist(), strict=True))


@cache
def milk() -> np.ndarray:
    """How strongly the Milky Way shines at each place of the sky: a band of clouds with a dark lane in it."""
    rng = np.random.default_rng(STAR_SEED)
    steps = np.fft.fftfreq(SKY_SIZE)
    pace = np.maximum(np.hypot(steps[:, None], steps[None, :]), 1 / SKY_SIZE)
    clouds = fft.ifft2(pace ** -CLOUD_ROUGHNESS * np.exp(1j * rng.uniform(0, math.tau, pace.shape))).real
    clouds /= clouds.std()
    down, across = np.mgrid[-1:1:SKY_SIZE * 1j, -1:1:SKY_SIZE * 1j]
    away = across * math.sin(BAND_TILT) + down * math.cos(BAND_TILT) - BAND_SHIFT + clouds * 0.03
    lane = np.exp(-((away - 0.02 + clouds * 0.03) / 0.045) ** 2) * np.clip(0.5 + clouds * 0.5, 0, 1)
    return np.exp(-(away / BAND_WIDTH) ** 2) * np.clip(0.6 + clouds * 0.25, 0, 1.4) * (1 - 0.75 * lane)


@cache
def deep_sky() -> skia.Image:
    """The Milky Way on a black that is only just blue, with a little noise to hide the steps between its tones."""
    sky = np.array(DEEP_BLUE) + milk()[:, :, None] * np.array(BAND_LIGHT)
    sky += np.random.default_rng(STAR_SEED).uniform(-0.5, 0.5, (SKY_SIZE, SKY_SIZE, 1))
    rgba = np.full((SKY_SIZE, SKY_SIZE, 4), 255, np.uint8)
    rgba[:, :, :3] = np.clip(sky.round(), 0, 255)
    return skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType)


@cache
def faint_stars() -> skia.Image:
    """Thousands of stars too small to twinkle, as white light to add to the sky."""
    rng = np.random.default_rng(STAR_SEED)
    x, y = rng.integers(0, SKY_SIZE, (2, FAINT_COUNT * 3))
    kept = np.flatnonzero(rng.uniform(0, 1, x.size) < 0.16 + 0.8 * milk()[y, x])[:FAINT_COUNT]
    points = np.zeros((SKY_SIZE, SKY_SIZE), np.float32)
    points[y[kept], x[kept]] = 130 + 170 * rng.pareto(3, kept.size)
    points = np.minimum(cv2.GaussianBlur(points, (0, 0), FAINT_SOFT), 255)
    rgba = np.repeat(points[:, :, None], 4, axis=2).astype(np.uint8)
    return skia.Image.fromarray(rgba, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)


def wheeling_stars(canvas: skia.Canvas, t: float, alpha: float = 1, trail: float = 0) -> None:
    """The sky turning clockwise around the shared circle's middle, its stars drawing `trail` degrees of light."""
    if alpha <= 0:
        return
    canvas.save()
    canvas.translate(CIRCLE_X, CIRCLE_Y)
    canvas.rotate(t * WHEEL_DEGREES)
    canvas.drawImage(deep_sky(), -SKY_RADIUS, -SKY_RADIUS, SMOOTH, skia.Paint(Alphaf=alpha))
    if trail < FAINT_TRAIL:
        canvas.drawImage(faint_stars(), -SKY_RADIUS, -SKY_RADIUS, SMOOTH,
                         skia.Paint(Alphaf=clamp(alpha * (1 - trail / FAINT_TRAIL))))
    for distance, start, size, phase, tint in polar_stars():
        shine = alpha * (1 - TWINKLE + TWINKLE * math.sin(phase + t * 1.3)) * min(1, 0.35 + size * 0.4)
        x, y = distance * math.cos(math.radians(start)), distance * math.sin(math.radians(start))
        canvas.drawCircle(x, y, size, skia.Paint(Color=with_alpha(tint, shine), AntiAlias=True))
        if trail > 0:
            box = skia.Rect(-distance, -distance, distance, distance)
            canvas.drawArc(box, start - trail, trail, False, skia.Paint(
                Color=with_alpha(tint, shine * TRAIL_ALPHA), StrokeWidth=size, AntiAlias=True,
                Style=skia.Paint.kStroke_Style))
    canvas.restore()


def flood(canvas: skia.Canvas, size: float, alpha: float) -> None:
    """The light of the opened egg around the shared circle's middle: a spark at `size` 0, the whole frame at 1."""
    if alpha <= 0:
        return
    colors = [with_alpha(color, strength) for color, strength, _, _ in FLOOD_LIGHT]
    stops = [mix(spark, full, size) for _, _, full, spark in FLOOD_LIGHT]
    light = skia.GradientShader.MakeRadial((CIRCLE_X, CIRCLE_Y), mix(FLOOD_SMALL, FLOOD_FULL, size), colors, stops)
    canvas.drawPaint(skia.Paint(Shader=light, Alphaf=clamp(alpha)))
