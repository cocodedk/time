"""The egg's shell: its shape, and a pearl-white, porous, slightly uneven material that lets a little light through."""

import bpy
import numpy as np

from film.solid.egg_stage import new_material
from film.solid.egg_view import HALF_HEIGHT, egg_width

FINENESS = 7
WHITE = (0.76, 0.76, 0.755, 1)
CHALK = (0.52, 0.52, 0.52, 1)
SOFT_WALL = 0.35  # how much light wanders inside the shell
PORES_ACROSS, PORE_SIZE = 9.0, 0.85


def on_egg(directions: np.ndarray) -> np.ndarray:
    """The points of the egg that lie towards these unit vectors, as on a globe stretched into an egg."""
    x, y, z = directions.T
    height = HALF_HEIGHT * z
    around = np.hypot(x, y) + 1e-9
    wide = egg_width(height)
    return np.stack([x / around * wide, y / around * wide, height], 1)


def shell_material() -> bpy.types.Material:
    """Eggshell: large soft unevenness, a fine grain, and small pores that are deeper in some places than in others."""
    material, nodes = new_material("Shell")
    place = nodes.add("TexCoord").outputs["Object"]
    swell = nodes.add("TexNoise", {"Vector": place, "Scale": 0.9, "Detail": 3.0}).outputs["Fac"]
    grain = nodes.add("TexNoise", {"Vector": place, "Scale": 22.0, "Detail": 5.0, "Roughness": 0.65}).outputs["Fac"]
    cloud = nodes.add("TexNoise", {"Vector": place, "Scale": 2.2, "Detail": 6.0, "Roughness": 0.6}).outputs["Fac"]
    shaken = nodes.add("VectorMath", {0: place, 1: nodes.add("TexNoise", {"Vector": place, "Scale": 5.0}).outputs["Color"]})
    cells = nodes.add("TexVoronoi", {"Vector": shaken.outputs[0], "Scale": PORES_ACROSS})
    size = nodes.add("Math", {0: cells.outputs["Color"], 1: PORE_SIZE}, operation="MULTIPLY").outputs[0]
    pit = nodes.add("Math", {0: cells.outputs["Distance"], 1: size}, operation="DIVIDE").outputs[0]
    pore = nodes.scale(pit, 0.0, 1.0, (0, 1))
    bump = nodes.add("Bump", {"Height": swell, "Strength": 0.3, "Distance": 0.22})
    bump = nodes.add("Bump", {"Height": grain, "Strength": 0.45, "Distance": 0.014, "Normal": bump.outputs[0]})
    bump = nodes.add("Bump", {"Height": pore, "Strength": 0.5, "Distance": 0.006, "Normal": bump.outputs[0]})
    tint = nodes.add("MixRGB", {0: nodes.scale(cloud, 0.35, 0.68, (0, 1)), 1: CHALK, 2: WHITE})
    dark = nodes.add("MixRGB", {0: nodes.scale(pore, 0, 1, (0.6, 0)), 1: tint.outputs[0], 2: (0.25, 0.25, 0.26, 1)})
    nodes.fill(nodes.skin, {
        "Base Color": dark.outputs[0], "Normal": bump.outputs[0], "Roughness": nodes.scale(cloud, 0.3, 0.7, (0.34, 0.55)),
        "Specular IOR Level": 0.45, "Subsurface Weight": SOFT_WALL, "Subsurface Radius": (1.0, 1.0, 1.0),
        "Subsurface Scale": 0.3})
    return material


def add_egg(material: bpy.types.Material) -> bpy.types.Object:
    """The whole egg, unbroken."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=FINENESS, radius=1)
    egg = bpy.context.object
    points = np.empty(3 * len(egg.data.vertices), np.float32)
    egg.data.vertices.foreach_get("co", points)
    egg.data.vertices.foreach_set("co", on_egg(points.reshape(-1, 3)).ravel())
    egg.data.materials.append(material)
    egg.data.shade_smooth()
    return egg
