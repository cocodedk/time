"""The light in the air around the solid Moon and her slivers, and the five small suns."""

import math

import skia

from ..solid.moon_way import Points
from ..stage import glow, with_alpha

MOON_HALO = 0xFFB9C6DC
SLIVER_HALO, SLIVER_BLUR, SLIVER_LINE = 0xFFDCE8FF, 9, 7  # pixels
SUN_RADIUS = 13
SUN_HEART, SUN_COLOUR, SUN_HALO = 0xFFFFFEF6, 0xFFFFE98A, 0xFFFFF1CC
RAYS, RAY_REACH, RAY_WIDTH = 24, (3.6, 2.2, 2.8, 2.2), 0.05  # around a sun of radius 1


def moon_halo(canvas: skia.Canvas, x: float, y: float, radius: float) -> None:
    """The faintest light around the Moon. Goes under the solid picture."""
    glow(canvas, x, y, radius * 1.9, MOON_HALO, 0.10)


def sliver_halo(canvas: skia.Canvas, points: Points) -> None:
    """A soft shine along a sliver, thinning towards its tail."""
    path = skia.Path()
    path.addPoly([skia.Point(x, y) for x, y, _ in points[2:-6]], False)
    canvas.drawPath(path, skia.Paint(
        Style=skia.Paint.kStroke_Style, StrokeWidth=SLIVER_LINE, StrokeCap=skia.Paint.kRound_Cap, AntiAlias=True,
        Color=with_alpha(SLIVER_HALO, 0.75), BlendMode=skia.BlendMode.kPlus,
        MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, SLIVER_BLUR)))


def small_sun(canvas: skia.Canvas, x: float, y: float, born: float, turn: float) -> None:
    """A little white-yellow sun with fine rays, slowly turning. `born` from 0 to 1 opens it."""
    if born <= 0:
        return
    glow(canvas, x, y, SUN_RADIUS * 3.4, SUN_HALO, 0.22 * born)
    glow(canvas, x, y, SUN_RADIUS * 1.9, SUN_COLOUR, 0.75 * born)
    rays = skia.Path()
    for i in range(RAYS):
        angle, reach = math.tau * i / RAYS, RAY_REACH[i % len(RAY_REACH)] * born
        ahead, side = (math.cos(angle), math.sin(angle)), (-math.sin(angle), math.cos(angle))
        rays.addPoly([skia.Point(ahead[0] * r + side[0] * w, ahead[1] * r + side[1] * w)
                      for r, w in ((0.9, -RAY_WIDTH), (reach, 0), (0.9, RAY_WIDTH))], True)
    canvas.save()
    canvas.translate(x, y)
    canvas.rotate(turn)
    canvas.scale(SUN_RADIUS, SUN_RADIUS)
    shine = skia.GradientShader.MakeRadial((0, 0), max(RAY_REACH), [SUN_HALO, with_alpha(SUN_HALO, 0)])
    canvas.drawPath(rays, skia.Paint(Shader=shine, AntiAlias=True, Alphaf=0.8 * born, BlendMode=skia.BlendMode.kPlus))
    ball = skia.GradientShader.MakeRadial((0, 0), 1, [SUN_HEART, SUN_HEART, SUN_COLOUR], [0, 0.35, 1])
    canvas.drawCircle(0, 0, born, skia.Paint(Shader=ball, AntiAlias=True))
    canvas.restore()
