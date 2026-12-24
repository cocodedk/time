"""A full Moon engraved in gold, the slivers of light that leave it, and the small suns they become."""

import math
from functools import cache

import cv2
import numpy as np
import skia

from ..stage import SMOOTH, glow, mix, with_alpha

SIZE = 1000  # pixels across the engraved disc
LINES = 74  # engraved lines from pole to pole
TILT = 0.35  # radians the Moon leans
# The dark seas, as on the real Moon: x to the right, y up, radius, in parts of the Moon's radius, and depth.
SEAS = ((-.30, .52, .30, .9), (.24, .46, .19, 1), (.40, .14, .22, 1), (.72, .30, .10, 1), (.62, -.10, .16, .8),
        (.42, -.28, .11, .8), (-.62, .22, .30, .8), (-.58, -.10, .26, .8), (-.56, -.42, .12, .9), (-.20, -.34, .20, .7),
        (-.05, .82, .16, .5), (.18, .80, .14, .5), (-.02, .10, .12, .6))
# Bright craters with rays: x, y, radius of the rays.
CRATERS = ((-.12, -.68, .85), (-.33, .17, .30), (-.61, .14, .22), (.55, -.58, .25), (-.68, .40, .12))
LIGHT, SHADE = np.array([255, 232, 182], np.float32), np.array([92, 58, 22], np.float32)
LIGHT_COLOUR = 0xFFFFE2A8
EARTHSHINE = 0.86  # how dark the lost part becomes
SUN_COLOUR, SUN_HEART, SUN_EDGE = 0xFFFFC04A, 0xFFFFF3CF, 0xFFE08A1E
SUN_LINE, SUN_RAY = 0xB0A8560E, 0xFFFFD37A
RAYS = 32


def cloud(size: int, cells: int, seed: int) -> np.ndarray:
    """Smooth noise around 0."""
    noise = np.random.default_rng(seed).normal(0, 1, (cells + 3, cells + 3)).astype(np.float32)
    return cv2.resize(noise, (size, size), interpolation=cv2.INTER_CUBIC)


@cache
def disc() -> skia.Image:
    """The full Moon: tone laid down as swelling engraved lines that follow the ball."""
    axis = (np.arange(SIZE, dtype=np.float32) + 0.5) / SIZE * 2 - 1
    x, y = np.meshgrid(axis, -axis)
    far = np.hypot(x, y)
    height = np.sqrt(np.clip(1 - far**2, 0, 1))
    rough_x = x + 0.045 * cloud(SIZE, 9, 1) + 0.018 * cloud(SIZE, 28, 2)
    rough_y = y + 0.045 * cloud(SIZE, 9, 3) + 0.018 * cloud(SIZE, 28, 4)
    sea = np.zeros_like(x)
    for at_x, at_y, radius, depth in SEAS:
        edge = np.hypot(rough_x - at_x, rough_y - at_y) / radius
        sea = np.maximum(sea, depth * np.clip((1.12 - edge) / 0.24, 0, 1))
    tone = 0.80 - 0.50 * sea + 0.05 * cloud(SIZE, 16, 5) + 0.05 * cloud(SIZE, 60, 6)
    for at_x, at_y, reach in CRATERS:
        away, angle = np.hypot(x - at_x, y - at_y), np.arctan2(y - at_y, x - at_x)
        rays = np.clip(np.sin(angle * 9 + 2 * np.sin(angle * 4)) * 0.5 + 0.5, 0, 1) ** 2
        tone += 0.28 * rays * np.clip(1 - away / reach, 0, 1) + 0.35 * np.exp(-(away / 0.035) ** 2)
    tone = np.clip(tone, 0.05, 1) * (0.50 + 0.50 * height**0.6)
    turned = y * math.cos(TILT) + x * math.sin(TILT)
    latitude = np.arcsin(np.clip(turned / np.sqrt(np.clip(turned**2 + height**2, 1e-6, None)), -1, 1))
    wave = np.abs((latitude / math.pi * LINES) % 1 - 0.5) * 2
    engraved = np.clip((tone * 1.12 - wave) / 0.28 + 0.5, 0, 1)
    shown = (0.42 * tone + 0.58 * engraved * (0.35 + 0.65 * tone))[:, :, None]
    colour = SHADE * (1 - shown) * 0.35 + LIGHT * shown
    alpha = np.clip((1 - far) * SIZE / 2, 0, 1) * 255
    rgba = np.dstack([np.clip(colour, 0, 255), alpha]).astype(np.uint8)
    return skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType,
                                copy=True).withDefaultMipmaps()


def lost_light(radius: float, lost: float) -> skia.Path:
    """The part of the disc that gave its light away: a crescent on the right side."""
    box = skia.Rect(-radius, -radius, radius, radius)
    inner = radius * (1 - 2 * lost)
    path = skia.Path()
    path.addArc(box, -90, 180)
    path.arcTo(skia.Rect(-inner, -radius, inner, radius), 90, -180, False)
    path.close()
    return path


def moon(canvas: skia.Canvas, x: float, y: float, radius: float, lost: float = 0) -> None:
    """The Moon and its halo. `lost` is the part of its width that has gone dark."""
    glow(canvas, x, y, radius * 3.2, alpha=0.13)
    glow(canvas, x, y, radius * 1.45, color=LIGHT_COLOUR, alpha=0.20)
    canvas.save()
    canvas.translate(x, y)
    canvas.drawImageRect(disc(), skia.Rect(-radius, -radius, radius, radius), SMOOTH)
    if lost > 0:
        canvas.clipPath(lost_light(radius + 1, 0.5), True)
        canvas.drawPath(lost_light(radius + 1, lost), skia.Paint(
            Color=with_alpha(0x060407, EARTHSHINE), AntiAlias=True,
            MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, radius * 0.02)))
    canvas.restore()


def sliver(canvas: skia.Canvas, points: list[tuple[float, float]], width: float, alpha: float) -> None:
    """A thin crescent of light lying along the points, pointed at both ends."""
    if len(points) < 3 or alpha <= 0:
        return
    spots = np.array(points)
    ahead = np.gradient(spots, axis=0)
    side = np.stack([-ahead[:, 1], ahead[:, 0]], 1) / (np.linalg.norm(ahead, axis=1, keepdims=True) + 1e-6)
    thick = np.sin(np.linspace(0, math.pi, len(points)))[:, None] * width / 2
    outline = np.vstack([spots + side * thick, (spots - side * thick)[::-1]])
    path = skia.Path()
    path.addPoly([skia.Point(float(a), float(b)) for a, b in outline], True)
    for blur, color, strength in ((width * 2.4, SUN_COLOUR, 0.8), (width * 0.7, SUN_COLOUR, 0.8), (0, LIGHT_COLOUR, 1)):
        canvas.drawPath(path, skia.Paint(
            Color=with_alpha(color, alpha * strength), AntiAlias=True, BlendMode=skia.BlendMode.kPlus,
            MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur) if blur else None))


@cache
def sun_rays() -> tuple[skia.Path, skia.Path]:
    """Fine tapering rays around a disc of radius 1, and the lines engraved in the disc."""
    rays, lines = skia.Path(), skia.Path()
    for i in range(RAYS):
        turn = skia.Matrix().setRotate(i * 360 / RAYS)
        reach, half = ((2.7, 0.055), (1.75, 0.03), (2.15, 0.045), (1.75, 0.03))[i % 4]
        ray = skia.Path()
        ray.moveTo(1.16, -half)
        ray.quadTo(1.5, -half * 0.5, reach, 0)
        ray.quadTo(1.5, half * 0.5, 1.16, half)
        ray.close()
        rays.addPath(ray, turn)
        line = skia.Path()
        line.moveTo(0.52, 0)
        line.lineTo(0.84, 0)
        lines.addPath(line, turn)
    for radius in (0.44, 0.90):
        lines.addCircle(0, 0, radius)
    return rays, lines


def small_sun(canvas: skia.Canvas, x: float, y: float, radius: float, born: float, turn: float) -> None:
    """A little engraved sun. `born` from 0 to 1 opens it."""
    if born <= 0:
        return
    glow(canvas, x, y, radius * 6, alpha=0.20 * born)
    glow(canvas, x, y, radius * 2.6, color=SUN_COLOUR, alpha=0.40 * born)
    rays, lines = sun_rays()
    size = radius * (0.35 + 0.65 * born)
    canvas.save()
    canvas.translate(x, y)
    canvas.rotate(turn)
    canvas.scale(size, size)
    shader = skia.GradientShader.MakeRadial((0, 0), 1, [SUN_HEART, SUN_COLOUR, SUN_EDGE], [0, 0.6, 1])
    canvas.drawCircle(0, 0, 1, skia.Paint(Shader=shader, AntiAlias=True))
    canvas.drawPath(lines, skia.Paint(Style=skia.Paint.kStroke_Style, StrokeWidth=0.045, Color=SUN_LINE,
                                      AntiAlias=True))
    canvas.scale(mix(0.5, 1, born), mix(0.5, 1, born))
    canvas.drawPath(rays, skia.Paint(Color=with_alpha(SUN_RAY, born), AntiAlias=True))
    canvas.restore()
