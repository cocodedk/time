"""The pieces of the game, turned in gold: cones against reels, gliding from square to square."""

import math
from dataclasses import dataclass

import skia

from ..constants import DEEP_GOLD, GOLD, PALE_GOLD
from ..stage import ease
from .moon_board import View, square_centre, stroke

# Half width and height up the piece, in squares; the shape is turned around its axis.
CONE = ((0.30, 0), (0.31, 0.05), (0.27, 0.11), (0.235, 0.22), (0.19, 0.42), (0.14, 0.62), (0.105, 0.76), (0.13, 0.80),
        (0.155, 0.87), (0.145, 0.95), (0.09, 1.01), (0.01, 1.03))
REEL = ((0.29, 0), (0.30, 0.04), (0.29, 0.10), (0.21, 0.16), (0.165, 0.25), (0.165, 0.32), (0.21, 0.41), (0.29, 0.47),
        (0.30, 0.52), (0.28, 0.56), (0.01, 0.57))
CONE_RINGS, REEL_RINGS = (1, 2, 6, 7), (1, 2, 5, 7, 8)
METAL = (0xFF6B4719, 0xFFD9A650, 0xFF7A4F1B, 0xFF1C1108)  # from the moonlit left to the dark right
PALE_METAL = (0xFF8A7650, 0xFFFBE3B0, 0xFF8E7342, 0xFF1E160C)
HATCHES, HATCH = 7, 0xFF120A04
SHADOW = 0xB0000000
HOP = 0.16  # how high a gliding piece lifts


@dataclass(frozen=True)
class Move:
    """One piece's step: which piece, from which second, for how long, and to which square."""

    piece: int
    start: float
    seconds: float
    square: int


def place(square: int, moves: list[Move], t: float) -> tuple[float, float, float]:
    """x, lift and z of a piece that began on `square`."""
    x, z = square_centre(square)
    lift = 0.0
    for move in moves:
        done = ease((t - move.start) / move.seconds)
        to_x, to_z = square_centre(move.square)
        x, z = x + (to_x - x) * done, z + (to_z - z) * done
        lift += HOP * math.sin(math.pi * done)
    return x, lift, z


def draw_shadow(canvas: skia.Canvas, view: View, x: float, z: float) -> None:
    """A soft shadow that falls away from the Moon, to the right."""
    left, top = view.spot(x - 0.2, 0, z)[0], view.spot(x, 0, z + 0.3)[1]
    right, bottom = view.spot(x + 0.75, 0, z)[0], view.spot(x, 0, z - 0.32)[1]
    canvas.drawOval(skia.Rect(left, top, right, bottom), skia.Paint(
        Color=SHADOW, AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, view.size * 0.06)))


def draw_piece(canvas: skia.Canvas, view: View, x: float, lift: float, z: float, cone: bool) -> None:
    """One turned piece with rim lines and engraved shading."""
    profile, rings = (CONE, CONE_RINGS) if cone else (REEL, REEL_RINGS)
    light = PALE_GOLD if cone else GOLD
    size = view.scale(x, z)
    flat = math.sin(math.radians(view.pitch))
    levels = [(view.spot(x, lift + h, z), r * size) for r, h in profile]

    def ring(level: int) -> skia.Rect:
        (px, py), w = levels[level]
        return skia.Rect(px - w, py - w * flat, px + w, py + w * flat)

    foot = ring(0)
    body = skia.Path()
    body.moveTo(foot.left(), foot.centerY())
    for (px, py), w in levels[1:-1]:
        body.lineTo(px - w, py)
    body.arcTo(ring(-2), 180, 180, False)
    for (px, py), w in reversed(levels[:-1]):
        body.lineTo(px + w, py)
    body.arcTo(foot, 0, 180, False)
    body.close()
    shader = skia.GradientShader.MakeLinear([(foot.left(), 0), (foot.right(), 0)], list(PALE_METAL if cone else METAL),
                                            [0, 0.28, 0.6, 1])
    canvas.drawPath(body, skia.Paint(Shader=shader, AntiAlias=True))
    hatch, rims = skia.Path(), skia.Path()
    for i in range(1, HATCHES):
        side = math.sin(math.radians(5 + 78 * i / HATCHES))
        hatch.addPoly([skia.Point(px + w * side, py + w * flat * math.sqrt(1 - side * side))
                       for (px, py), w in levels[1:-2]], False)
    for level in rings:
        rims.addArc(ring(level), 0, 180)
    canvas.save()
    canvas.clipPath(body, True)
    stroke(canvas, hatch, size * 0.012, HATCH, 0.7)
    stroke(canvas, rims, size * 0.022, light, 0.9)
    canvas.restore()
    canvas.drawOval(ring(-2), skia.Paint(Shader=shader, AntiAlias=True))
    lid = skia.Path()
    lid.addOval(ring(-2))
    stroke(canvas, lid, size * 0.018, light, 0.9)
    stroke(canvas, body, size * 0.02, PALE_GOLD if cone else DEEP_GOLD, 0.8)


def draw_pieces(canvas: skia.Canvas, view: View, squares: tuple[int, ...], moves: tuple[Move, ...], t: float) -> None:
    """All pieces, the farthest first. Even places in `squares` are cones, odd ones reels."""
    spots = [(*place(square, [m for m in moves if m.piece == i], t), i % 2 == 0) for i, square in enumerate(squares)]
    for x, _, z, _ in spots:
        draw_shadow(canvas, view, x, z)
    for x, lift, z, cone in sorted(spots, key=lambda s: -view.depth(s[0], s[2])):
        draw_piece(canvas, view, x, lift, z, cone)
