"""Shot 5's fire as plain light, not yet coloured. Red: the bright twin. Green: the glowing edge of the dark one. Blue: its smoke.

The drawn scene (film/scenes/flames.py) gives each its colours."""

import math

import bpy

from ..constants import CIRCLE_X, HEIGHT, WIDTH
from .fire_air import TWINS, burn, frame
from .fire_way import BASE_Y, TALL, UNIT

SECONDS = 10
SAMPLES, SLICES, CAMERA_AWAY = 16, 128, 10
# How much light gas gives by how fresh it is: 0 is burnt out, 1 has just left the hearth and is still dark.
Curve = tuple[tuple[float, float], ...]
SHEET: Curve = ((0, 0), (0.05, 0.1), (0.25, 1), (0.6, 0.8), (0.9, 0.12), (1, 0.03))
RIM: Curve = ((0, 0), (0.04, 0.2), (0.12, 1), (0.22, 0.5), (0.34, 0.05), (1, 0))
# The dark twin's heart hides what is behind it.
HEART: Curve = ((0, 0), (0.12, 0), (0.4, 1), (1, 1))
SHEET_LIGHT, RIM_LIGHT, HEART_THICK, SMOKE_THICK = 0.6, 2.5, 5, 40
SUN = 6


def curve(tree: bpy.types.NodeTree, points: Curve) -> bpy.types.NodeSocket:
    """How strong something is by how fresh the burning gas is."""
    gas, ramp = tree.nodes.new("ShaderNodeAttribute"), tree.nodes.new("ShaderNodeValToRGB")
    gas.attribute_name = "flame"
    stops = ramp.color_ramp.elements
    while len(stops) < len(points):
        stops.new(0.5)
    for stop, (at, value) in zip(stops, points, strict=True):
        stop.position, stop.color = at, (value, value, value, 1)
    tree.links.new(gas.outputs["Fac"], ramp.inputs["Fac"])
    return ramp.outputs["Color"]


def times(tree: bpy.types.NodeTree, value: bpy.types.NodeSocket, factor: float) -> bpy.types.NodeSocket:
    node = tree.nodes.new("ShaderNodeMath")
    node.operation = "MULTIPLY"
    node.inputs[1].default_value = factor
    tree.links.new(value, node.inputs[0])
    return node.outputs[0]


def gas_stuff(air: bpy.types.Object, parts: list[tuple[str, tuple[float, float, float], str, Curve | None, float]]) -> None:
    """Gives the air what it is made of: each part a kind of volume, its colour, and how strong it is where."""
    stuff = bpy.data.materials.new("gas")
    stuff.use_nodes = True
    tree = stuff.node_tree
    tree.nodes.clear()
    whole = None
    for kind, color, strength, points, factor in parts:
        node = tree.nodes.new(kind)
        node.inputs["Color"].default_value = (*color, 1)
        if points:
            amount = curve(tree, points)
        else:
            smoke = tree.nodes.new("ShaderNodeAttribute")
            smoke.attribute_name = "density"
            amount = smoke.outputs["Fac"]
        tree.links.new(times(tree, amount, factor), node.inputs[strength])
        if whole:
            both = tree.nodes.new("ShaderNodeAddShader")
            tree.links.new(whole, both.inputs[0])
            tree.links.new(node.outputs[0], both.inputs[1])
            node = both
        whole = node.outputs[0]
    tree.links.new(whole, tree.nodes.new("ShaderNodeOutputMaterial").inputs["Volume"])
    air.data.materials.append(stuff)


def look() -> None:
    """A flat view without any lens, straight at the fire, and a light for the smoke."""
    scene = bpy.context.scene
    render, eevee = scene.render, scene.eevee
    render.film_transparent, scene.view_settings.view_transform = False, "Standard"
    render.pixel_aspect_x = TALL
    eevee.taa_render_samples, eevee.volumetric_tile_size, eevee.volumetric_samples = SAMPLES, "2", SLICES
    eevee.volumetric_sample_distribution = 0
    eevee.use_volume_custom_range = True
    eevee.volumetric_start, eevee.volumetric_end = CAMERA_AWAY - 1, CAMERA_AWAY + 1
    lens = bpy.data.cameras.new("eye")
    lens.type, lens.sensor_fit, lens.ortho_scale = "ORTHO", "HORIZONTAL", WIDTH / UNIT
    eye = bpy.data.objects.new("eye", lens)
    eye.location = ((WIDTH / 2 - CIRCLE_X) / UNIT, -CAMERA_AWAY, (BASE_Y - HEIGHT / 2) / (UNIT * TALL))
    eye.rotation_euler = (math.pi / 2, 0, 0)
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy, sun.data.use_shadow = SUN, False  # its shadow would be that of the whole box of air
    for thing in (eye, sun):
        scene.collection.objects.link(thing)
    scene.camera = eye


def build() -> None:
    bright, dark = (burn(twin, SECONDS) for twin in TWINS)
    gas_stuff(bright, [("ShaderNodeEmission", (1, 0, 0), "Strength", SHEET, SHEET_LIGHT)])
    gas_stuff(dark, [("ShaderNodeEmission", (0, 1, 0), "Strength", RIM, RIM_LIGHT),
                     ("ShaderNodeVolumeAbsorption", (0, 0, 0), "Density", HEART, HEART_THICK),
                     ("ShaderNodeVolumeScatter", (0, 0, 1), "Density", None, SMOKE_THICK)])
    look()


def pose(t: float) -> None:
    bpy.context.scene.frame_set(frame(t))
