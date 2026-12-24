"""White lines: smooth curves, a pen, and a bloom that makes them shine."""

from collections.abc import Callable

import cv2
import numpy as np
import skia

from ..constants import HEIGHT, LINE, WIDTH
from ..stage import clamp

BLOOM_SCALE = 4
BLOOM_BLURS = (3, 14)
SAMPLES = 10

Points = tuple[tuple[float, float], ...]


def smooth(points: Points | np.ndarray, closed: bool = False, samples: int = SAMPLES) -> np.ndarray:
    """A Catmull-Rom curve through the points."""
    p = np.asarray(points, float)
    p = np.vstack([p[-1], p, p[:2]]) if closed else np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    a, b, c, d = p[:-3, None], p[1:-2, None], p[2:-1, None], p[3:, None]
    u = np.linspace(0, 1, samples, endpoint=False)[None, :, None]
    curve = b + 0.5 * u * (c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a)))
    curve = curve.reshape(-1, 2)
    return curve if closed else np.vstack([curve, p[-2]])


def polygon(points: np.ndarray, closed: bool = True) -> skia.Path:
    return skia.Path.Polygon([skia.Point(x, y) for x, y in points.tolist()], closed)


def nib(width: float, shown: float = 1, alpha: float = 1, ink: skia.Shader | None = None) -> skia.Paint:
    """A pen for even lines. `shown` from 0 to 1 draws them as if by hand."""
    return skia.Paint(Style=skia.Paint.kStroke_Style, StrokeWidth=width, AntiAlias=True, Shader=ink, Color=LINE,
                      Alphaf=clamp(alpha), StrokeCap=skia.Paint.kRound_Cap,
                      PathEffect=skia.TrimPathEffect.Make(0, max(shown, 0.001)) if shown < 1 else None)


def shining(canvas: skia.Canvas, paint: Callable[[skia.Canvas], None], strength: float = 0.8, alpha: float = 1) -> None:
    """Draws the scene that `paint` makes, and adds its own soft light on top."""
    full = skia.Surface(WIDTH, HEIGHT)
    full.getCanvas().concat(canvas.getTotalMatrix())
    paint(full.getCanvas())
    drawn = full.makeImageSnapshot()
    canvas.save()
    canvas.resetMatrix()
    canvas.drawImage(drawn, 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear), skia.Paint(Alphaf=alpha))
    small = skia.Surface(WIDTH // BLOOM_SCALE, HEIGHT // BLOOM_SCALE)
    small.getCanvas().clear(skia.ColorBLACK)
    small.getCanvas().drawImageRect(drawn, skia.Rect(small.width(), small.height()),
                                    skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kNearest))
    light = small.toarray(colorType=skia.kRGBA_8888_ColorType)
    near, far = (cv2.GaussianBlur(light, (0, 0), blur) for blur in BLOOM_BLURS)
    light = cv2.addWeighted(near, 0.5, far, 0.5, 0)
    light[:, :, 3] = 255
    canvas.drawImageRect(skia.Image.fromarray(light, colorType=skia.kRGBA_8888_ColorType), skia.Rect(WIDTH, HEIGHT),
                         skia.SamplingOptions(skia.CubicResampler.Mitchell()),
                         skia.Paint(Alphaf=strength * alpha, BlendMode=skia.BlendMode.kPlus))
    canvas.restore()
