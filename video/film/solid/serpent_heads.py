"""The serpent's three heads: scans of a bull, a bearded god and a lion, made into one dark weathered stone.

In a head's own space the middle of its neck is the z axis, the serpent comes from below and the face looks along -y."""

import math
from typing import NamedTuple

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector
from mathutils.bvhtree import BVHTree

from film.constants import MODELS
from film.solid.egg_stage import new_material
from film.solid.serpent_path import STEP
from film.solid.serpent_tube import FLAT, SIDES, Sleeve

SWING, NOD = 0.05, 0.035  # how far the necks sway to the side and up
TURNING, NODDING = math.radians(2.6), math.radians(1.2)
GREYS = (0.035, 0.18)  # of the stone, at its darkest and its lightest
SKIN = 0.012  # the snake's skin lies this far above the stone
WIDENS = 0.12  # how fast the skin may widen on its way up; where the stone widens faster, the skin runs up under it
SPREAD = 0.9  # over this length below the head the round neck takes on the shape of the stone


class Head(NamedTuple):
    """Where a head stands, how it is turned (degrees: tipped forward, to our right), and how its neck clothes it."""

    place: tuple[float, float, float]
    pitch: float
    yaw: float
    phase: float
    top: float  # how high the neck reaches into the head
    # The skin lies on the stone from the first height on and goes under it from the second; and it is no thicker than the third.
    snug: tuple[float, float, float] | None
    photo: tuple[float, float]  # the darkest and the lightest of the scan's photograph


HEADS = {"bull": Head((-3.65, 0.3, 3.85), 40, -28, 0.0, 0.68, (0.12, 0.68, 0.66), (0.02, 1.30)),
         "god": Head((-0.08, 2.0, 3.92), 0, 0, 1.9, 1.15, (0.30, 0.40, 0.50), (0.12, 0.55)),
         "lion": Head((3.65, 0.3, 3.85), 34, 28, 3.4, 0.95, None, (0.01, 0.30))}


def standing(name: str, t: float) -> Matrix:
    """Where the head is at second t: it sways by a hair and turns a little."""
    head = HEADS[name]
    aside, up = SWING * math.sin(t * 0.62 + head.phase), NOD * math.sin(t * 0.83 + head.phase * 1.7)
    yaw = math.radians(head.yaw) + TURNING * math.sin(t * 0.41 + head.phase * 2.3)
    pitch = math.radians(head.pitch) + NODDING * math.sin(t * 0.53 + head.phase)
    return Matrix.Translation(Vector(head.place) + Vector((aside, 0, up))) @ Euler((pitch, 0, yaw)).to_matrix().to_4x4()


def stone(material: bpy.types.Material, tones: tuple[float, float]) -> bpy.types.Material:
    """Dark stone that keeps the light and dark of the scan's photograph, but none of its colour."""
    photo = next(node.image for node in material.node_tree.nodes if node.type == "TEX_IMAGE")
    made, nodes = new_material("Stone")
    grey = nodes.add("RGBToBW", {0: nodes.add("TexImage", image=photo).outputs[0]}).outputs[0]
    place = nodes.add("TexCoord").outputs["Object"]
    cloud = nodes.add("TexNoise", {"Vector": place, "Scale": 3.5, "Detail": 8.0, "Roughness": 0.65}).outputs["Fac"]
    grain = nodes.add("TexNoise", {"Vector": place, "Scale": 38.0, "Detail": 5.0, "Roughness": 0.7}).outputs["Fac"]
    worn = nodes.add("Math", {0: nodes.scale(grey, *tones, GREYS), 1: nodes.scale(cloud, 0.3, 0.7, (0.6, 1.15))},
                     operation="MULTIPLY").outputs[0]
    bump = nodes.add("Bump", {"Height": grey, "Strength": 0.5, "Distance": 0.03})
    bump = nodes.add("Bump", {"Height": grain, "Strength": 0.35, "Distance": 0.012, "Normal": bump.outputs[0]})
    nodes.fill(nodes.skin, {"Base Color": worn, "Normal": bump.outputs[0], "Specular IOR Level": 0.5,
                            "Roughness": nodes.scale(cloud, 0.3, 0.7, (0.38, 0.6))})
    return made


def add_head(name: str) -> bpy.types.Object:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(MODELS / f"{name}.glb"))
    head = next(iter(set(bpy.data.objects) - before))
    head.data.transform(head.matrix_world)
    head.data.materials[0] = stone(head.data.materials[0], HEADS[name].photo)
    return head


def sleeve(name: str, head: bpy.types.Object) -> Sleeve | None:
    """The shape of the neck's end: the snake's skin drawn over the stone neck, ring by ring from below."""
    top, snug = HEADS[name].top, HEADS[name].snug
    if snug is None:
        return None
    begin, under, most = snug
    surface = BVHTree.FromPolygons([v.co for v in head.data.vertices], [p.vertices for p in head.data.polygons])
    angle = np.linspace(0, math.tau, SIDES + 1)
    rings: list[np.ndarray] = []
    for z in np.arange(top, begin, -STEP)[::-1]:
        reach = np.full(SIDES + 1, np.nan)
        for i, a in enumerate(angle):
            ray = Vector((math.sin(a), -math.cos(a) * FLAT, 0))
            hit = surface.ray_cast(Vector((0, 0, z)), ray, most * 2)[0]
            if hit:
                reach[i] = (hit - Vector((0, 0, z))).length / ray.length + SKIN
        there = ~np.isnan(reach)
        reach = np.minimum(np.interp(angle, angle[there], reach[there], period=math.tau), most)
        reach -= 5 * SKIN if z > under else 0
        rings.append(np.minimum(reach, rings[-1] + WIDENS * STEP) if rings else reach)
    rise = np.linspace(0, 1, round(SPREAD / STEP))
    share = np.concatenate([rise ** 2 * (3 - 2 * rise), np.ones(len(rings))])
    return share, np.vstack([np.tile(rings[0], (len(rise), 1)), *rings])
