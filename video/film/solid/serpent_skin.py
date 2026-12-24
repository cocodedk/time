"""The serpent's skin: overlapping keeled scales as a height map, their greys, and the material made of both."""

import bpy
import numpy as np

from film.solid.egg_stage import Nodes, new_material

AROUND, ALONG = 26, 32  # scales in one strip of skin: round the body, and along it before the strip repeats
CELL = 48
REACH, WIDE = 2.35, 0.60  # a scale's length and half width, in cells
TILT, BULGE, KEEL = 0.62, 0.30, 0.16
# Greys from the back to the belly, and how far round the body each reaches.
GREYS = ((0.0, 0.014), (0.28, 0.022), (0.42, 0.13), (0.58, 0.36), (1.0, 0.5))
SEAM = 0.004
BLOTCHES = 4
VEIL_SOFT = 1.0


def strip() -> tuple[np.ndarray, np.ndarray]:
    """Height (0 to 1) and grey of the strip. Rows run round the body (axis 0), and the scales point along it (axis 1)."""
    rng = np.random.default_rng(11)
    along, around = np.meshgrid((np.arange(ALONG * CELL) + 0.5) / CELL, (np.arange(AROUND * CELL) + 0.5) / CELL)
    height, owner_row, owner_column = np.zeros(along.shape), np.zeros(along.shape, int), np.zeros(along.shape, int)
    for back in range(4):
        row = np.floor(along).astype(int) - back
        shift = (row % 2) * 0.5
        for side in (0, 1):
            column = np.floor(around - shift).astype(int) + side
            a, b = (along - row) / REACH, (around - shift - column) / WIDE
            inside = np.clip(1 - np.abs(b) ** 2.2 - np.clip((a - 0.38) / 0.62, 0, None) ** 2.0, 0, None)
            top = 0.12 + TILT * a + BULGE * np.sqrt(inside) + KEEL * np.exp(-(b / 0.13) ** 2) * np.clip(1.15 - a, 0, 1)
            top = np.where((inside > 0) & (a >= 0) & (a <= 1), top, 0)
            higher = top > height
            height[higher] = top[higher]
            owner_row[higher], owner_column[higher] = (row % ALONG)[higher], (column % AROUND)[higher]
    height /= height.max()
    turn = np.abs(((owner_column + 0.5) / AROUND * 2 + 1) % 2 - 1)
    wave = sum(np.sin(2 * np.pi * (k * owner_row / ALONG + rng.uniform())) / k for k in range(1, BLOTCHES))
    edge = turn + 0.10 * wave + rng.normal(0, 0.035, (ALONG, AROUND))[owner_row, owner_column]
    grey = np.interp(edge, *zip(*GREYS, strict=True))
    grey *= rng.uniform(0.72, 1.2, (ALONG, AROUND))[owner_row, owner_column]
    return height, SEAM + (grey - SEAM) * np.clip((height - 0.18) / 0.2, 0, 1)


def image(name: str, values: np.ndarray) -> bpy.types.Image:
    """A grey picture inside Blender, taken as plain numbers."""
    made = bpy.data.images.new(name, values.shape[1], values.shape[0], alpha=False, float_buffer=True, is_data=True)
    made.pixels.foreach_set(np.repeat(values[..., None], 4, 2).astype(np.float32).ravel())
    made.update()
    return made


def skin_material(height: np.ndarray, grey: np.ndarray) -> bpy.types.Material:
    """Dry, dark, slightly glossy scales."""
    material, nodes = new_material("Skin")
    place = nodes.add("UVMap", uv_map="skin").outputs[0]
    relief = nodes.add("TexImage", {"Vector": place}, image=image("height", height), interpolation="Cubic").outputs[0]
    color = nodes.add("TexImage", {"Vector": place}, image=image("grey", grey)).outputs[0]
    spot = nodes.add("TexCoord").outputs["Object"]
    dust = nodes.add("TexNoise", {"Vector": spot, "Scale": 6.0, "Detail": 6.0}).outputs["Fac"]
    fine = nodes.add("TexNoise", {"Vector": place, "Scale": 160.0, "Detail": 2.0}).outputs["Fac"]
    bump = nodes.add("Bump", {"Height": relief, "Strength": 0.9, "Distance": 0.05})
    bump = nodes.add("Bump", {"Height": fine, "Strength": 0.15, "Distance": 0.01, "Normal": bump.outputs[0]})
    nodes.fill(nodes.skin, {"Base Color": color, "Normal": bump.outputs[0], "Specular IOR Level": 0.55,
                            "Roughness": nodes.scale(dust, 0.3, 0.7, (0.27, 0.5))})
    return material


def veil(material: bpy.types.Material) -> bpy.types.NodeSocket:
    """Lets the skin sink into black above a height, and gives back that height so that a scene can move it."""
    nodes = Nodes(material)
    height = nodes.add("Value").outputs[0]
    place = nodes.add("SeparateXYZ", {0: nodes.add("TexCoord").outputs["Object"]}).outputs[2]
    above = nodes.add("Math", {0: place, 1: height}, operation="SUBTRACT").outputs[0]
    dark = nodes.add("Emission", {"Strength": 0.0}).outputs[0]
    mixed = nodes.add("MixShader", {0: nodes.scale(above, -VEIL_SOFT, 0, (0, 1)), 1: nodes.skin.outputs[0], 2: dark})
    nodes.fill(nodes.tree.nodes["Material Output"], {"Surface": mixed.outputs[0]})
    return height
