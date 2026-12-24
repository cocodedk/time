"""The egg's shell broken into pieces with real thickness and ragged edges that fit each other exactly."""

import math

import bmesh
import bpy
import numpy as np
from mathutils import Quaternion, Vector

from film.solid.egg_shell import on_egg
from film.solid.egg_view import egg_width

SEED, TRIES = 8, 4000
CELLS, GATHERED = 120, 1.6  # at most so many, and how strongly they crowd round the place where the egg breaks
CLOSEST = (0.095, 0.13)  # the least angle between the middles of two cells: at the break, and more with each radian
PIECES = 44  # the cells grow together into so many pieces, which makes their outlines irregular
NEIGHBOURS = 40
BROKEN_AT = Vector((-0.12, -0.96, 0.16)).normalized()
PUSHED_FROM = 0.6  # the light pushes the pieces from here: 0 is the middle of the egg, 1 the break itself
GLOW_WIDE = 0.015
REACH = 0.85  # how far round the egg, in radians, the break is felt
FINENESS = 6
THICK = 0.08
# The crack lines are shaken at several scales: how fine, and how far, on a globe of radius 1.
RAGGED = ((2.2, 0.085), (6.0, 0.030), (15.0, 0.011), (38.0, 0.004))
WAVES = 6
SLOPE_STEP = 1e-3


class Piece:
    """One piece: the object that carries its cells, its middle on the egg, and its angle from the place where the egg breaks."""

    def __init__(self, thing: bpy.types.Object, middle: Vector, away: float, axis: Vector) -> None:
        self.thing, self.middle, self.away, self.axis = thing, middle, away, axis
        self.outward = (middle - Vector(on_egg(np.array([BROKEN_AT]))[0]) * PUSHED_FROM).normalized()

    def show(self, shown: bool) -> None:
        for cell in self.thing.children:
            cell.hide_render = not shown

    def move(self, out: float, turn: float, shrink: float) -> None:
        """Moves the piece `out` from the egg, turns it a little, and shrinks it round its own middle to open a gap."""
        spin = Quaternion(self.axis, turn)
        self.thing.rotation_quaternion = spin
        self.thing.scale = (1 - shrink,) * 3
        self.thing.location = self.middle + self.outward * out - spin @ self.middle * (1 - shrink)


def seeds() -> list[Vector]:
    """Where the cells' middles lie: small cells near the break, large ones far from it."""
    rng, side = np.random.default_rng(SEED), BROKEN_AT.orthogonal().normalized()
    found: list[Vector] = []
    for _ in range(TRIES):
        away = math.pi * rng.uniform() ** GATHERED
        point = Quaternion(BROKEN_AT, rng.uniform(0, math.tau)) @ (Quaternion(side, away) @ BROKEN_AT)
        if len(found) < CELLS and all(point.angle(other) > CLOSEST[0] + CLOSEST[1] * away for other in found):
            found.append(point)
    return found


def grown(middles: list[Vector]) -> list[int]:
    """The piece that each cell belongs to: that of the nearest of the cells chosen to begin a piece, unevenly stretched."""
    rng = np.random.default_rng(SEED)
    first = sorted(rng.choice(len(middles), PIECES, replace=False).tolist())
    pull = rng.uniform(0.6, 1.5, PIECES)
    return [min(range(PIECES), key=lambda k: middles[first[k]].angle(middle) * pull[k]) for middle in middles]


def shaken(points: np.ndarray) -> np.ndarray:
    """Moves points on the globe a little, alike for every piece, so that straight cuts become ragged ones that fit."""
    rng, moved = np.random.default_rng(SEED), points.copy()
    for fine, far in RAGGED:
        for axis in range(3):
            waves, phases = rng.normal(0, fine, (WAVES, 3)), rng.uniform(0, math.tau, WAVES)
            moved[:, axis] += far * np.sin(points @ waves.T + phases).mean(1) * math.sqrt(WAVES)
    return moved / np.linalg.norm(moved, axis=1, keepdims=True)


def cut(globe: bmesh.types.BMesh, middle: Vector, others: list[Vector]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The part of the globe that is nearer to `middle` than to any other: points, triangles and open edges."""
    part = globe.copy()
    for other in sorted(others, key=middle.angle)[:NEIGHBOURS]:
        bmesh.ops.bisect_plane(part, geom=[*part.verts, *part.edges, *part.faces], plane_co=(0, 0, 0),
                               plane_no=(other - middle).normalized(), clear_outer=True)
    bmesh.ops.triangulate(part, faces=part.faces[:])
    part.verts.index_update()
    points = np.array([v.co for v in part.verts])
    faces = np.array([[v.index for v in f.verts] for f in part.faces])
    rim = np.array([[loop.vert.index, loop.link_loop_next.vert.index]
                    for f in part.faces for loop in f.loops if loop.edge.is_boundary])
    part.free()
    return points, faces, rim


def facing(outer: np.ndarray) -> np.ndarray:
    """Which way the whole egg's surface faces at each point. The pieces keep it, or their thin cut-off corners would
    catch the light and show each cut before it opens."""
    x, y, z = outer.T
    around = np.hypot(x, y) + 1e-9
    slope = (egg_width(z + SLOPE_STEP) - egg_width(z - SLOPE_STEP)) / (2 * SLOPE_STEP)
    out = np.stack([x / around, y / around, -slope], 1)
    return out / np.linalg.norm(out, axis=1, keepdims=True)


def piece_mesh(points: np.ndarray, faces: np.ndarray, rim: np.ndarray, glow: np.ndarray) -> bpy.types.Mesh:
    """An outer face, an inner face, and a broken edge between them that has its own corners, so that it stays sharp."""
    outer = on_egg(shaken(points))
    inner = outer * (1 - THICK / np.linalg.norm(outer, axis=1, keepdims=True))
    n = len(points)
    edge = np.stack([rim[:, 1] + 2 * n, rim[:, 0] + 2 * n, rim[:, 0] + 3 * n, rim[:, 1] + 3 * n], 1)
    mesh = bpy.data.meshes.new("Piece")
    mesh.from_pydata(np.vstack([outer, inner, outer, inner]).tolist(), [],
                     [*faces.tolist(), *(faces[:, ::-1] + n).tolist(), *edge.tolist()])
    mesh.attributes.new("glow", "FLOAT", "POINT").data.foreach_set("value", np.tile(glow, 4).astype(np.float32))
    mesh.shade_smooth()
    out = facing(outer)
    mesh.normals_split_custom_set_from_vertices(np.vstack([out, -out, np.zeros((2 * n, 3))]).tolist())  # 0: its own
    return mesh


def break_shell(material: bpy.types.Material) -> list[Piece]:
    """All pieces, lying together as the whole egg. Each point knows how much light the wall lets through there."""
    globe = bmesh.new()
    bmesh.ops.create_icosphere(globe, subdivisions=FINENESS, radius=1)
    middles, rng = seeds(), np.random.default_rng(SEED)
    owners = grown(middles)
    pieces = []
    for owner in sorted(set(owners)):
        own = [m for m, piece in zip(middles, owners, strict=True) if piece == owner]
        strangers = [m for m, piece in zip(middles, owners, strict=True) if piece != owner]
        middle = sum(own, Vector()).normalized()
        thing = bpy.data.objects.new("Piece", None)
        thing.rotation_mode = "QUATERNION"
        bpy.context.collection.objects.link(thing)
        for cell in own:
            points, faces, rim = cut(globe, cell, [m for m in middles if m is not cell])
            walls = np.array([(cell - other).normalized() for other in strangers])
            crack = np.exp(-np.clip((points @ walls.T).min(1), 0, None) / GLOW_WIDE)
            far = np.arccos(np.clip(points @ np.array(BROKEN_AT), -1, 1))
            mesh = piece_mesh(points, faces, rim, crack * np.exp(-((far / REACH) ** 2)))
            mesh.materials.append(material)
            part = bpy.data.objects.new("Cell", mesh)
            part.parent = thing
            bpy.context.collection.objects.link(part)
        pieces.append(Piece(thing, Vector(on_egg(np.array([middle]))[0]), middle.angle(BROKEN_AT),
                            Vector(rng.normal(size=3)).normalized()))
    globe.free()
    return pieces
