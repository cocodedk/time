"""The scaled body of the serpent of time: a round, shaded ribbon that can wind around an egg."""

import math

import numpy as np
import skia

from ..constants import DEEP_GOLD, GOLD, PALE_GOLD
from .ink import nib, normals, polygon

ACROSS = 9
SCALE_LONG = 15
ROWS_AROUND = 9
EDGE_FADES = 0.4
LIGHT = np.array([-0.45, -0.62, 0.64])
SHADES = ((0.0, DEEP_GOLD, 1.1, 0.55), (0.35, GOLD, 1.5, 0.8), (0.72, PALE_GOLD, 1.9, 1.0))


def lit(side: np.ndarray, across: np.ndarray) -> np.ndarray:
    """How bright the skin is where it faces `across` (-1 to 1) of the ribbon."""
    round_z = np.sqrt(np.clip(1 - across ** 2, 0, 1))
    return np.clip(side[..., 0] * across * LIGHT[0] + side[..., 1] * across * LIGHT[1] + round_z * LIGHT[2], 0, 1)


def skin(canvas: skia.Canvas, curve: np.ndarray, side: np.ndarray, half: np.ndarray, dim: np.ndarray) -> None:
    """The rounded body in dark bronze."""
    across = np.linspace(-1, 1, ACROSS)[None, :]
    points = curve[:, None] + side[:, None] * (across * half[:, None])[..., None]
    bright = (0.05 + 0.5 * lit(side[:, None], across) ** 1.6) * dim[:, None]
    colors = [skia.Color(int(214 * b), int(142 * b), int(62 * b)) for b in bright.ravel()]
    n = len(curve)
    corner = (np.arange(n - 1)[:, None] * ACROSS + np.arange(ACROSS - 1)[None]).ravel()
    quads = np.stack([corner, corner + 1, corner + ACROSS, corner + 1, corner + ACROSS, corner + ACROSS + 1], 1).ravel()
    corners = [skia.Point(*p) for p in points.reshape(-1, 2).tolist()]
    mesh = skia.Vertices(skia.Vertices.kTriangles_VertexMode, corners, corners, colors, quads.tolist())
    canvas.drawVertices(mesh, skia.Paint(AntiAlias=True), skia.BlendMode.kDst)


def scales(canvas: skia.Canvas, curve: np.ndarray, side: np.ndarray, half: np.ndarray, slide: float, dim: np.ndarray) -> None:
    """Rows of overlapping scales; `slide` moves them along the body, as a crawling snake does."""
    length = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(curve, axis=0), axis=1))])
    first = math.floor(-slide / SCALE_LONG)
    row = np.arange(first, first + int(length[-1] / SCALE_LONG) + 1)
    at = row * SCALE_LONG + slide
    turn = (np.arange(ROWS_AROUND)[None] - ROWS_AROUND // 2 + (row % 2)[:, None] * 0.5) * (math.pi / ROWS_AROUND)
    step = math.pi / ROWS_AROUND / 2

    def place(along: np.ndarray, angle: np.ndarray) -> np.ndarray:
        along = np.broadcast_to(np.clip(along[:, None], 0, length[-1]), angle.shape)
        x, y, nx, ny, h = (np.interp(along, length, v) for v in (*curve.T, *side.T, half))
        off = h * np.sin(np.clip(angle, -math.pi / 2, math.pi / 2))
        return np.stack([x + nx * off, y + ny * off], -1)

    left, tip, right = place(at, turn - step), place(at + SCALE_LONG * 1.9, turn), place(at, turn + step)
    facing = np.stack([np.interp(at, length, side[:, 0]), np.interp(at, length, side[:, 1])], 1)[:, None]
    shine = lit(facing, np.sin(np.clip(turn, -math.pi / 2, math.pi / 2))) * np.interp(at, length, dim)[:, None]
    arcs = np.concatenate([left, tip, right], -1)
    for i, (floor, color, width, alpha) in enumerate(SHADES):
        ceiling = SHADES[i + 1][0] if i + 1 < len(SHADES) else 2
        path = skia.Path()
        for x0, y0, x1, y1, x2, y2 in arcs[(shine >= floor) & (shine < ceiling)].tolist():
            path.moveTo(x0, y0)
            path.quadTo(x1, y1, x2, y2)
        canvas.drawPath(path, nib(width, alpha=alpha * float(dim.max()), color=color))


def body(canvas: skia.Canvas, curve: np.ndarray, half: np.ndarray, slide: float, ink: skia.Shader,
         dim: np.ndarray) -> None:
    """A piece of the snake along `curve`, `half` thick to each side."""
    if len(curve) < 4:
        return
    side = normals(curve)
    left, right = curve + side * half[:, None], curve - side * half[:, None]
    skin(canvas, curve, side, half, dim)
    canvas.save()
    canvas.clipPath(polygon(np.vstack([left, right[::-1]])), doAntiAlias=True)
    scales(canvas, curve, side, half, slide, dim)
    canvas.restore()
    edge = nib(3, alpha=float(dim.max()), ink=ink)
    lower, upper = (left, right) if side[len(side) // 2, 1] > 0 else (right, left)
    canvas.drawPath(polygon(lower, closed=False), edge)
    canvas.drawPath(polygon(upper[dim > EDGE_FADES * dim.max()], closed=False), edge)
