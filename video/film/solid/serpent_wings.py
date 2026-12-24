"""The serpent's wings: rows of real feathers that lie over each other, from the long flight feathers to the small ones on
the arm."""

import math

import bpy
import numpy as np

from film.solid.egg_stage import Nodes, new_material
from film.solid.serpent_path import through

ROOT = (1.5, 1.15, 0.4)
ARM = ((1.5, 0.4), (2.9, 0.86), (4.2, 2.0), (5.4, 3.12), (6.7, 3.66))
# Each row of feathers: how many, where on the arm (0 to 1), angle in degrees, length, half width, grey at the root.
ROWS = (
    (22, (0.99, 0.10), (-13, 97), (2.72, 2.55), (0.25, 0.28), 0.10),
    (21, (0.98, 0.08), (-6, 101), (1.85, 1.60), (0.21, 0.22), 0.16),
    (23, (0.98, 0.05), (2, 105), (1.08, 0.96), (0.17, 0.18), 0.24),
    (26, (1.00, 0.02), (10, 108), (0.60, 0.54), (0.13, 0.14), 0.34),
    (34, (1.00, 0.00), (18, 112), (0.33, 0.30), (0.10, 0.10), 0.42),
)
LONG, WIDE = 40, 13  # points along a feather and across it
ROW_LIFT, FEATHER_LIFT = 0.085, 0.006
CAMBER, ROLL, BEND, HANG_BACK = 0.34, 0.30, 0.10, 0.10
BARB = 0.030
FLAP_DEGREES, SPREAD_DEGREES = 5.0, 2.2


def feather(rng: np.random.Generator, length: float, half: float) -> np.ndarray:
    """One feather's points in its own plane: along x, across y, and z towards us."""
    along, across = np.meshgrid(np.linspace(0, 1, LONG), np.linspace(-1, 1, WIDE), indexing="ij")
    vane = np.clip(along / 0.16, 0.12, 1) ** 0.6 * np.sqrt(np.clip(1 - np.clip((along - 0.62) / 0.38, 0, 1) ** 2.4, 0, 1))
    ragged = 1 + 0.03 * np.sin(along * rng.uniform(16, 30) + rng.uniform(0, 6) + across * 2) * along
    side = across * half * vane * np.where(across < 0, 0.82, 1.0) * ragged
    rise = CAMBER * half * vane * (1 - across ** 2) - ROLL * half * across * vane - HANG_BACK * length * along ** 2
    return np.stack([along * length, side + BEND * length * along ** 2, rise], -1)


def wing_mesh(side: int) -> bpy.types.Mesh:
    """All feathers of one wing (side 1 is right, -1 left), relative to its root."""
    rng = np.random.default_rng(5)
    arm = through(np.array([(x, 0, z) for x, z in ARM]), 0.02)[:, ::2]
    points, marks, greys = [], [], []
    along, across = np.meshgrid(np.linspace(0, 1, LONG), np.linspace(-1, 1, WIDE), indexing="ij")
    for row, (count, place, angle, length, half, grey) in enumerate(ROWS):
        for i in range(count):
            u = i / (count - 1)
            reach = np.interp(u ** 0.8, (0, 1), length) * rng.uniform(0.94, 1.04)
            shape = feather(rng, reach, float(np.interp(u, (0, 1), half)))
            turn = -math.radians(float(np.interp(u ** 0.85, (0, 1), angle)) + rng.normal(0, 1.1))
            x, z = arm[round(float(np.interp(u, (0, 1), place)) * (len(arm) - 1))]
            right = x - ROOT[0] + shape[..., 0] * math.cos(turn) + shape[..., 1] * math.sin(turn)
            up = z - ROOT[2] + shape[..., 0] * math.sin(turn) - shape[..., 1] * math.cos(turn)
            points.append(np.stack([side * right, -shape[..., 2] - row * ROW_LIFT - i * FEATHER_LIFT, up], -1))
            marks.append(np.stack([along * reach - np.abs(across) * 0.8 * half[0], across], -1))
            greys.append(np.stack([along, np.full(along.shape, grey * rng.uniform(0.75, 1.2))], -1))
    first = (np.arange(len(points))[:, None, None] * LONG * WIDE + np.arange(LONG - 1)[None, :, None] * WIDE
             + np.arange(WIDE - 1)[None, None]).ravel()
    faces = np.stack([first, first + 1, first + WIDE + 1, first + WIDE], 1)
    mesh = bpy.data.meshes.new("Wing")
    mesh.from_pydata(np.concatenate(points).reshape(-1, 3).tolist(), [], faces.tolist())
    for name, values in (("barbs", marks), ("grey", greys)):
        layer = mesh.uv_layers.new(name=name)
        layer.data.foreach_set("uv", np.concatenate(values).reshape(-1, 2)[faces.ravel()].astype(np.float32).ravel())
    mesh.shade_smooth()
    return mesh


def feather_material() -> bpy.types.Material:
    """Dark, silky vanes with fine slanting barbs, a pale quill and a pale edge."""
    material, nodes = new_material("Feather")
    barbs, across = split(nodes, "barbs")
    along, grey = split(nodes, "grey")
    away = nodes.add("Math", {0: across}, operation="ABSOLUTE").outputs[0]
    wave = nodes.add("Math", {0: nodes.add("Math", {0: barbs, 1: math.tau / BARB}, operation="MULTIPLY").outputs[0]},
                     operation="SINE").outputs[0]
    quill = nodes.scale(away, 0.03, 0.10, (1, 0))
    bump = nodes.add("Bump", {"Height": wave, "Strength": 0.35, "Distance": 0.006})
    bump = nodes.add("Bump", {"Height": quill, "Strength": 0.8, "Distance": 0.02, "Normal": bump.outputs[0]})
    darker = nodes.add("Math", {0: grey, 1: nodes.scale(along, 0.1, 0.9, (1.0, 0.22))}, operation="MULTIPLY").outputs[0]
    laced = nodes.add("Math", {0: nodes.scale(away, 0.72, 1.0, (0, 0.22)), 1: nodes.scale(quill, 0, 1, (0, 0.3))}, operation="ADD")
    tone = nodes.add("Math", {0: darker, 1: laced.outputs[0]}, operation="ADD").outputs[0]
    nodes.fill(nodes.skin, {"Base Color": tone, "Normal": bump.outputs[0], "Roughness": 0.42, "Specular IOR Level": 0.4,
                            "Sheen Weight": 0.15})
    return material


def split(nodes: Nodes, layer: str) -> tuple[bpy.types.NodeSocket, bpy.types.NodeSocket]:
    """The two numbers that a UV layer holds."""
    parts = nodes.add("SeparateXYZ", {0: nodes.add("UVMap", uv_map=layer).outputs[0]})
    return parts.outputs[0], parts.outputs[1]


def add_wings() -> dict[int, bpy.types.Object]:
    material, wings = feather_material(), {}
    for side in (1, -1):
        mesh = wing_mesh(side)
        mesh.materials.append(material)
        wings[side] = bpy.data.objects.new("Wing", mesh)
        wings[side].location = (side * ROOT[0], ROOT[1], ROOT[2])
        bpy.context.collection.objects.link(wings[side])
    return wings


def beat(wings: dict[int, bpy.types.Object], t: float) -> None:
    """A slow, heavy breath of the wings: forward and back, and a little up and down."""
    for side, wing in wings.items():
        flap = math.radians(FLAP_DEGREES) * math.sin(t * 0.9)
        spread = math.radians(SPREAD_DEGREES) * math.sin(t * 0.9 - 0.7)
        wing.rotation_euler = (0, -side * spread, side * flap)
