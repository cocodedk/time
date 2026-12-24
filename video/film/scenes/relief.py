"""Old flat pictures in clean black and white, with soft dark edges and a little depth, for a camera to travel over."""

from collections.abc import Sequence
from functools import cache

import cv2
import numpy as np
import skia
from scipy.interpolate import CubicSpline

from ..constants import ASSETS, HEIGHT, MASKS, WIDTH
from ..stage import SMOOTH, camera, with_alpha

# How far the greys are pulled apart, and how bright the lightest one is.
CONTRAST = 0.6
PAPER_WHITE = 236
MESH = 44
DEPTH_SOFTNESS = 0.022
CORNER_X, CORNER_Y, CORNER_WIDTH, CORNER_HEIGHT = 330, 990, 980, 420
CORNER_DARK = 0.72

Edges = tuple[float, float, float, float]


@cache
def black_and_white(file: str, darkest: float, lightest: float, edges: Edges, softness: float) -> skia.Image:
    """The picture in neutral greys. It dissolves into darkness at `edges` (left, top, right, bottom, as fractions)."""
    grey = cv2.imread(str(ASSETS / file), cv2.IMREAD_GRAYSCALE)
    assert grey is not None
    level = np.clip((np.arange(256) / 255 - darkest) / (lightest - darkest), 0, 1).astype(np.float32)
    level = (level + CONTRAST * (level * level * (3 - 2 * level) - level)) * PAPER_WHITE
    height, width = grey.shape
    across, down = np.arange(width) / width, np.arange(height) / height
    left, top, right, bottom = edges
    fade_x = np.clip(np.minimum(across - left, right - across) / softness, 0, 1)
    fade_y = np.clip(np.minimum(down - top, bottom - down) / (softness * width / height), 0, 1)
    light = np.outer(fade_y * fade_y * (3 - 2 * fade_y), fade_x * fade_x * (3 - 2 * fade_x)).astype(np.float32)
    rgba = np.full((height, width, 4), 255, np.uint8)
    rgba[:, :, :3] = (level[grey] * light)[:, :, None]
    return skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType).withDefaultMipmaps()


@cache
def depth_mesh(mask: str) -> tuple[np.ndarray, np.ndarray, list[int]]:
    """Mesh points (fractions), how near each one is (0 to 1, from the mask's greys), and the triangles."""
    near = cv2.imread(str(MASKS / mask), cv2.IMREAD_GRAYSCALE)
    assert near is not None
    near = cv2.GaussianBlur(near, (0, 0), DEPTH_SOFTNESS * near.shape[1])
    steps = np.linspace(0, 1, MESH + 1)
    points = np.stack(np.meshgrid(steps, steps), axis=-1).reshape(-1, 2)
    rows, columns = (points[:, 1] * (near.shape[0] - 1)).astype(int), (points[:, 0] * (near.shape[1] - 1)).astype(int)
    corners = [y * (MESH + 1) + x for y in range(MESH) for x in range(MESH)]
    triangles = [c + step for c in corners for step in (0, 1, MESH + 1, 1, MESH + 2, MESH + 1)]
    return points, near[rows, columns] / 255, triangles


def draw_relief(canvas: skia.Canvas, image: skia.Image, mask: str, view: Sequence[float],
                strength: float, at: tuple[float, float] = (WIDTH / 2, HEIGHT / 2)) -> None:
    """Draws the picture as the camera sees it from `view` (focus x, focus y, width on screen, all fractions).

    Near parts slide a little more than far parts. Nothing is cut out, so there are no edges to see.
    """
    focus_x, focus_y, span = view
    points, near, triangles = depth_mesh(mask)
    size = np.array([image.width(), image.height()])
    moved = (points + strength * near[:, None] * (points - (focus_x, focus_y))) * size
    mesh = skia.Vertices(skia.Vertices.kTriangles_VertexMode, [skia.Point(*p) for p in moved.tolist()],
                         [skia.Point(*p) for p in (points * size).tolist()], None, triangles)
    canvas.save()
    camera(canvas, focus_x * image.width(), focus_y * image.height(), WIDTH / (span * image.width()), *at)
    shader = image.makeShader(skia.TileMode.kDecal, skia.TileMode.kDecal, SMOOTH)
    canvas.drawVertices(mesh, skia.Paint(Shader=shader), skia.BlendMode.kSrc)
    canvas.restore()


@cache
def journey(stops: tuple[tuple[float, ...], ...]) -> CubicSpline:
    """A smooth camera path through stops of (second, value, value, ...)."""
    path = np.array(stops)
    return CubicSpline(path[:, 0], path[:, 1:], bc_type="natural")


def quiet_corner(canvas: skia.Canvas) -> None:
    """Darkens the lower left, where the caption stands on a busy picture."""
    shades = [with_alpha(0, CORNER_DARK * share) for share in (1, 0.85, 0.5, 0.15, 0)]
    shader = skia.GradientShader.MakeRadial((0, 0), 1, shades, [0, 0.25, 0.5, 0.75, 1])
    canvas.save()
    canvas.translate(CORNER_X, CORNER_Y)
    canvas.scale(CORNER_WIDTH, CORNER_HEIGHT)
    canvas.drawPaint(skia.Paint(Shader=shader))
    canvas.restore()
