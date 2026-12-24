"""The engraved golden sun of shot 18, as large as the shared circle."""

import math
from functools import cache

import skia

from ..constants import CIRCLE_R, DEEP_GOLD, EMBER, GOLD, PALE_GOLD
from ..stage import ease, glow, gold_line, mix, with_alpha

FLAMES = 28
FLAME_INNER, FLAME_TIP, NEEDLE_TIP = 1.05, 1.30, 1.20
ROSETTE_LINES, ROSETTE_TWIST = 108, 0.95
ROSETTE_FROM, ROSETTE_TO = 0.16, 0.86
DISC = (0xFFD98A, 0xF2B95A, 0xC07A2C, 0x5E2C10)
ENGRAVING = 0x5A2A0C
BEADS = 96
RINGS = ((0.88, 1.6), (0.895, 3), (0.985, 3), (1.0, 5), (1.03, 1.6))


def at(radius: float, angle: float) -> tuple[float, float]:
    """A point at `radius` (1 is the sun's edge) and `angle` in radians."""
    return CIRCLE_R * radius * math.cos(angle), CIRCLE_R * radius * math.sin(angle)


@cache
def flames() -> tuple[skia.Path, skia.Path]:
    """Curling flames, and the fine lines in and between them."""
    bodies, veins = skia.Path(), skia.Path()
    half = math.pi / FLAMES * 0.72
    for i in range(FLAMES):
        a = math.tau * i / FLAMES
        bodies.moveTo(*at(FLAME_INNER, a - half))
        bodies.cubicTo(*at(1.13, a - half * 1.25), *at(1.19, a + half * 0.35), *at(FLAME_TIP, a - half * 0.1))
        bodies.cubicTo(*at(1.27, a + half * 0.75), *at(1.18, a + half * 1.45), *at(FLAME_INNER, a + half))
        bodies.close()
        for shift in (-0.45, 0, 0.45):
            veins.moveTo(*at(FLAME_INNER + 0.01, a + half * shift))
            veins.cubicTo(*at(1.12, a + half * (shift - 0.1)), *at(1.17, a + half * (shift * 0.6 + 0.5)),
                          *at(1.28 - abs(shift) * 0.12, a + half * (shift * 0.2 + 0.28)))
        between = a + math.pi / FLAMES
        veins.moveTo(*at(FLAME_INNER, between))
        veins.lineTo(*at(NEEDLE_TIP, between))
    return bodies, veins


@cache
def rosette() -> skia.Path:
    """Two sets of fine curves that cross each other, like the engraving on an old watch."""
    path = skia.Path()
    for i in range(ROSETTE_LINES):
        a = math.tau * i / ROSETTE_LINES
        for twist in (ROSETTE_TWIST, -ROSETTE_TWIST):
            path.moveTo(*at(ROSETTE_FROM, a))
            path.cubicTo(*at(0.42, a + twist * 0.15), *at(0.68, a + twist * 0.55), *at(ROSETTE_TO, a + twist))
    return path


@cache
def rings() -> tuple[tuple[skia.Path, float], ...]:
    """The rings of the sun's rim, each with its line width."""
    made = []
    for radius, width in RINGS:
        path = skia.Path()
        path.addCircle(0, 0, CIRCLE_R * radius)
        made.append((path, width))
    return tuple(made)


@cache
def beads() -> skia.Path:
    path = skia.Path()
    for i in range(BEADS):
        path.addCircle(*at(0.94, math.tau * i / BEADS), CIRCLE_R * 0.0195)
    return path


def draw_sun(canvas: skia.Canvas, x: float, y: float, height: float, turn: float) -> None:
    """The sun with its middle at (x, y). Low in the sky (`height` near 0) it is a dark ember, at noon bright gold."""
    high = ease(height * 1.2)
    glow(canvas, x, y, CIRCLE_R * 3.4, EMBER, 0.30)
    glow(canvas, x, y, CIRCLE_R * 2.5, GOLD, mix(0.10, 0.3, high))
    canvas.save()
    canvas.translate(x, y)
    disc = skia.GradientShader.MakeRadial(
        (0, 0), CIRCLE_R, [with_alpha(color, 1) for color in DISC], [0, mix(0.12, 0.34, high), mix(0.5, 0.74, high), 1])
    canvas.drawCircle(0, 0, CIRCLE_R, skia.Paint(Shader=disc, AntiAlias=True))
    canvas.rotate(turn)
    bodies, veins = flames()
    fire = skia.GradientShader.MakeRadial((0, 0), CIRCLE_R * FLAME_TIP, [
        with_alpha(GOLD, mix(0.5, 0.95, high)), with_alpha(EMBER, 0.55), with_alpha(EMBER, 0)], [0.76, 0.88, 1])
    canvas.drawPath(bodies, skia.Paint(Shader=fire, AntiAlias=True))
    gold_line(canvas, bodies, 2.4, alpha=mix(0.55, 1, high))
    canvas.drawPath(veins, skia.Paint(Color=with_alpha(PALE_GOLD, 0.55), StrokeWidth=1.3, AntiAlias=True,
                                      Style=skia.Paint.kStroke_Style))
    engraved = skia.GradientShader.MakeRadial((0, 0), CIRCLE_R * ROSETTE_TO, [
        with_alpha(ENGRAVING, 0), with_alpha(ENGRAVING, 0.6)], [ROSETTE_FROM, 0.6])
    canvas.drawPath(rosette(), skia.Paint(Shader=engraved, StrokeWidth=1.3, AntiAlias=True,
                                          Style=skia.Paint.kStroke_Style))
    canvas.drawPath(beads(), skia.Paint(Color=with_alpha(PALE_GOLD, mix(0.5, 0.9, high)), AntiAlias=True))
    for path, width in rings():
        gold_line(canvas, path, width, color=PALE_GOLD if width > 2 else DEEP_GOLD, alpha=mix(0.6, 0.95, high))
    canvas.restore()
