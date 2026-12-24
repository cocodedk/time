"""The shape of Kronos's sickle: a forged blade with a thick back and a ground edge, and a turned handle."""

import math

import bpy
import numpy as np

UNIT = 100  # pixels on screen for one Blender unit
SCALE = 0.8

# The blade is two chains of cubic curves from the handle to the tip, in pixels with y down.
BACK = (((-30, -462), (-270, -455), (-455, -260), (-450, -20)), ((-444, 220), (-190, 400), (215, 318)))
EDGE = (((12, -404), (-150, -384), (-282, -220), (-280, -40)), ((-276, 130), (-90, 282), (215, 318)))
BITE = (-280, -40)  # the point of the edge that meets the suns: the sickle's own (0, 0)
ALONG, BODY_ACROSS, GROUND_ACROSS, BACK_ACROSS = 1500, 75, 25, 9
BACK_THICK, BODY_THICK, EDGE_THICK = 0.25, 0.085, 0.003
GROUND_FROM = 0.72  # from here to the edge the blade is ground bright
ROUND_BACK = 0.09
NICKS, NICK_DEEP, NICK_WIDE, NICK_FROM = 26, 4, 4, 0.93
WAVE = 0.012
# Every hammer blow leaves a shallow round dent; where two meet, a soft ridge is left.
BLOWS, BLOW_SIZE, BLOW_DEEP = 1100, (0.2, 0.42), 0.05

HANDLE = ((-9, -433), (330, -930))
TURNS, FINE = 64, 24
# The handle's outline: (share of its length, radius), with an iron ferrule at the blade.
FERRULE = ((-0.10, 0.0), (-0.10, 0.33), (-0.085, 0.375), (-0.03, 0.38), (0.04, 0.36), (0.045, 0.40), (0.06, 0.42),
           (0.075, 0.40), (0.08, 0.36), (0.15, 0.375), (0.155, 0.42), (0.172, 0.44), (0.19, 0.42), (0.195, 0.36))
WOOD = ((0.18, 0.37), (0.22, 0.38), (0.3, 0.43), (0.45, 0.47), (0.62, 0.44), (0.8, 0.40), (1.0, 0.46), (1.0, 0.0))


def place(points: np.ndarray) -> np.ndarray:
    """Pixels, y down, to Blender units around the biting point."""
    return (points - np.array(BITE)) * (1, -1) * SCALE / UNIT


def curve(chain: tuple) -> np.ndarray:
    """Points along joined cubic curves; the second starts where the first ended."""
    first, second = chain
    parts = []
    for (a, b, c, d), last in ((first, False), ((first[3], *second), True)):
        s = np.linspace(0, 1, ALONG // 2, endpoint=last)[:, None]
        p = [np.array(v, float) for v in (a, b, c, d)]
        parts.append((1 - s) ** 3 * p[0] + 3 * s * (1 - s) ** 2 * p[1] + 3 * s * s * (1 - s) * p[2] + s**3 * p[3])
    return np.concatenate(parts)


def nicks(width: np.ndarray) -> np.ndarray:
    """The small nicks of long use, as a share of the blade's width at each point along the edge."""
    rng, at, deep = np.random.default_rng(10), np.arange(ALONG), np.zeros(ALONG)
    for middle, size in zip(rng.uniform(0.05, 0.93, NICKS) * ALONG, rng.uniform(0.2, 1, NICKS) ** 2, strict=True):
        deep += NICK_DEEP * size * np.exp(-(((at - middle) / NICK_WIDE) ** 2))
    return deep / np.maximum(width, UNIT / 2)


def hammered(flat: np.ndarray) -> np.ndarray:
    """How deep the hammer has gone at each point of the blade, given as (along, around, 2)."""
    rng, deep = np.random.default_rng(4), np.zeros(flat.shape[:2])
    rows, columns = (rng.integers(0, n, BLOWS) for n in flat.shape[:2])
    step = np.linalg.norm(np.diff(flat[:, 0], axis=0), axis=1).mean()
    span = int(2 * BLOW_SIZE[1] / step)
    for row, column, size in zip(rows, columns, rng.uniform(*BLOW_SIZE, BLOWS), strict=True):
        near = slice(max(0, row - span), row + span)
        away = np.linalg.norm(flat[near] - flat[row, column], axis=2) / size
        dent = BLOW_DEEP * size / BLOW_SIZE[1] * np.clip(1 - away**2, 0, None)
        deep[near] = np.maximum(deep[near], dent)
    return deep


def thickness(share: np.ndarray) -> np.ndarray:
    """Half the blade's thickness from its back (0) to its edge (1)."""
    body = BACK_THICK + (BODY_THICK - BACK_THICK) * (share / GROUND_FROM) ** 0.6
    ground = BODY_THICK + (EDGE_THICK - BODY_THICK) * (share - GROUND_FROM) / (1 - GROUND_FROM)
    rounded = np.sqrt(np.clip(1 - (1 - np.minimum(share / ROUND_BACK, 1)) ** 2, 0, 1))
    return np.where(share < GROUND_FROM, body, ground) * rounded


def mesh_object(name: str, points: np.ndarray, uv: np.ndarray, material: bpy.types.Material) -> bpy.types.Object:
    """A smooth skin over rings of points, given as (rings, around, 3), with a (u, v) for each point."""
    rows, columns = points.shape[:2]
    faces = [(r * columns + c, r * columns + (c + 1) % columns, (r + 1) * columns + (c + 1) % columns,
              (r + 1) * columns + c) for r in range(rows - 1) for c in range(columns)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points.reshape(-1, 3).tolist(), [], faces)
    corner = np.empty(len(mesh.loops), np.int32)
    mesh.loops.foreach_get("vertex_index", corner)
    mesh.uv_layers.new(name="UVMap").data.foreach_set("uv", uv.reshape(-1, 2)[corner].astype(np.float32).ravel())
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    mesh.materials.append(material)
    made = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(made)
    return made


def blade(material: bpy.types.Material) -> bpy.types.Object:
    """Front face from back to edge, then the other face home again. UV is (along, back to edge)."""
    back, edge = curve(BACK), curve(EDGE)
    width = np.linalg.norm(back - edge, axis=1)
    share = np.unique(np.concatenate([np.linspace(0, ROUND_BACK, BACK_ACROSS),
                                      np.linspace(ROUND_BACK, GROUND_FROM, BODY_ACROSS),
                                      np.linspace(GROUND_FROM, 1, GROUND_ACROSS)]))
    ring = np.concatenate([share, share[-2:0:-1]])
    side = np.concatenate([np.ones(len(share)), -np.ones(len(share) - 2)])
    along = np.linspace(0, 1, ALONG)
    worn = (ring - nicks(width)[:, None] * np.clip((ring - NICK_FROM) / (1 - NICK_FROM), 0, 1))[:, :, None]
    flat = place(back[:, None] * (1 - worn) + edge[:, None] * worn)
    slim = np.minimum(width / width.max() * 1.6, 1)[:, None]
    bend = (WAVE * np.sin(along * 23) + WAVE * np.sin(along * 57 + 1))[:, None]
    struck = hammered(flat) * np.clip((GROUND_FROM - ring) / 0.05, 0, 1) * np.clip(ring / ROUND_BACK, 0.25, 1)
    deep = side * slim * (thickness(ring) - struck) + bend
    uv = np.stack(np.broadcast_arrays(along[:, None], ring[None]), axis=2)
    return mesh_object("Blade", np.concatenate([flat, deep[:, :, None]], axis=2), uv, material)


def turned(name: str, outline: tuple, material: bpy.types.Material) -> bpy.types.Object:
    """A round part turned on the handle's axis. UV is (along, around)."""
    start, end = (np.append(place(np.array(p, float)), 0) for p in HANDLE)
    axis = end - start
    out = np.array([-axis[1], axis[0], 0]) / np.linalg.norm(axis)
    shares, radii = np.array(outline).T
    knots = np.arange(len(radii))
    fine = np.linspace(0, len(radii) - 1, (len(radii) - 1) * FINE + 1)
    share, radius = np.interp(fine, knots, shares), np.interp(fine, knots, radii) * SCALE
    around = np.linspace(0, math.tau, TURNS, endpoint=False)
    ring = np.cos(around)[:, None] * out + np.sin(around)[:, None] * np.array([0, 0, 1])
    points = (start + share[:, None] * axis)[:, None] + radius[:, None, None] * ring[None]
    uv = np.stack(np.broadcast_arrays(share[:, None], around[None] / math.tau), axis=2)
    return mesh_object(name, points, uv, material)
