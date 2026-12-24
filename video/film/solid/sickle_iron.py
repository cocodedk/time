"""What the sickle is made of: forged iron with a bright ground edge, and wood gone black with age."""

import bpy
from bpy.types import Material, Node, NodeSocket, NodeTree

from .sickle_blade import GROUND_FROM


def start(name: str) -> tuple[Material, NodeTree, Node]:
    made = bpy.data.materials.new(name)
    made.use_nodes = True
    return made, made.node_tree, made.node_tree.nodes["Principled BSDF"]


def noise(tree: NodeTree, vector: NodeSocket, scale: float, detail: float, stretch: tuple = (1, 1, 1)) -> NodeSocket:
    """Noise from 0 to 1, drawn out along an axis by a small `stretch`."""
    mapping = tree.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = stretch
    tree.links.new(vector, mapping.inputs["Vector"])
    made = tree.nodes.new("ShaderNodeTexNoise")
    made.inputs["Scale"].default_value, made.inputs["Detail"].default_value = scale, detail
    tree.links.new(mapping.outputs["Vector"], made.inputs["Vector"])
    return made.outputs["Fac"]


def spread(tree: NodeTree, value: NodeSocket, low: float, high: float, to_low: float, to_high: float) -> NodeSocket:
    """The part of `value` between low and high, spread softly over to_low..to_high."""
    made = tree.nodes.new("ShaderNodeMapRange")
    made.interpolation_type = "SMOOTHSTEP"
    for name, number in zip(("From Min", "From Max", "To Min", "To Max"), (low, high, to_low, to_high), strict=True):
        made.inputs[name].default_value = number
    tree.links.new(value, made.inputs["Value"])
    return made.outputs["Result"]


def blend(tree: NodeTree, share: NodeSocket, a: NodeSocket, b: NodeSocket) -> NodeSocket:
    made = tree.nodes.new("ShaderNodeMix")
    for socket, name in ((share, "Factor"), (a, "A"), (b, "B")):
        tree.links.new(socket, made.inputs[name])
    return made.outputs["Result"]


def bump(tree: NodeTree, height: NodeSocket, distance: float) -> NodeSocket:
    made = tree.nodes.new("ShaderNodeBump")
    made.inputs["Distance"].default_value = distance
    tree.links.new(height, made.inputs["Height"])
    return made.outputs["Normal"]


def iron(name: str, edge: bool) -> Material:
    """Dark forged iron. With `edge`, the last part of the blade is ground bright."""
    made, tree, shader = start(name)
    where = tree.nodes.new("ShaderNodeTexCoord")
    patches, grit = noise(tree, where.outputs["Object"], 1.6, 12), noise(tree, where.outputs["Object"], 9, 14)
    color, rough = spread(tree, grit, 0.25, 0.75, 0.13, 0.3), spread(tree, patches, 0.3, 0.7, 0.26, 0.4)
    height = spread(tree, grit, 0, 1, 0, 0.006)
    if edge:
        split = tree.nodes.new("ShaderNodeSeparateXYZ")
        tree.links.new(where.outputs["UV"], split.inputs["Vector"])
        ground = spread(tree, split.outputs["Y"], GROUND_FROM - 0.012, GROUND_FROM + 0.012, 0, 1)
        scratches = noise(tree, where.outputs["UV"], 60, 4, (4, 0.05, 1))
        color = blend(tree, ground, color, spread(tree, scratches, 0.25, 0.75, 0.7, 0.86))
        rough = blend(tree, ground, rough, spread(tree, scratches, 0.3, 0.7, 0.3, 0.38))
        height = blend(tree, ground, height, spread(tree, scratches, 0, 1, 0, 0.0025))
    tree.links.new(color, shader.inputs["Base Color"])
    tree.links.new(rough, shader.inputs["Roughness"])
    tree.links.new(bump(tree, height, 1), shader.inputs["Normal"])
    shader.inputs["Metallic"].default_value = 1
    return made


def black_wood() -> Material:
    """Hard black wood, worn smooth, with its grain along the handle."""
    made, tree, shader = start("Black wood")
    grain = noise(tree, tree.nodes.new("ShaderNodeTexCoord").outputs["UV"], 14, 8, (0.5, 8, 1))
    tree.links.new(spread(tree, grain, 0.3, 0.7, 0.005, 0.014), shader.inputs["Base Color"])
    tree.links.new(spread(tree, grain, 0.3, 0.7, 0.6, 0.42), shader.inputs["Roughness"])
    tree.links.new(bump(tree, grain, 0.008), shader.inputs["Normal"])
    return made
