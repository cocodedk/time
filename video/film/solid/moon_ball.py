"""The Moon as a ball that the Sun lights from the left: the shadow's edge moves over it as she loses light."""

import math

import bpy
import numpy as np
from mathutils import Vector

from .board_view import View
from .moon_map import face
from .moon_way import LEAN, MOON_DEEP

SHINE = 1.0  # brightness of her palest ground
NIGHT = 0.004  # her dark side, just darker than the sky's stars
FLAT = 0.6  # the real Moon looks flat: how much of that against a plain ball


def as_image(name: str, values: np.ndarray) -> bpy.types.Image:
    size = values.shape[0]
    image = bpy.data.images.new(name, size, size, float_buffer=True, is_data=True)
    image.pixels.foreach_set(np.dstack([values, np.ones((size, size))]).astype(np.float32).ravel())
    image.pack()
    return image


class Moon:
    """The ball and the direction of the light on it."""

    def __init__(self) -> None:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=192, ring_count=96)
        self.ball = bpy.context.object
        self.ball.data.shade_smooth()
        self.ball.visible_shadow = False
        stuff = bpy.data.materials.new("Moon")
        stuff.use_nodes = True
        self.nodes, self.links = stuff.node_tree.nodes, stuff.node_tree.links
        self.nodes.clear()
        self.ball.data.materials.append(stuff)
        pale, lean = face()
        where = self.nodes.new("ShaderNodeTexCoord").outputs["Object"]
        spot = self.vector("MULTIPLY_ADD", where, (0.5, 0.5, 0), (0.5, 0.5, 0))
        pictures = []
        for name, values in (("Paleness", np.repeat(pale[:, :, None], 3, 2)), ("Lean", lean)):
            picture = self.nodes.new("ShaderNodeTexImage")
            picture.image, picture.extension = as_image(name, values), "EXTEND"
            self.links.new(spot, picture.inputs[0])
            pictures.append(picture.outputs[0])
        facing = self.nodes.new("ShaderNodeVectorMath")
        facing.operation = "DOT_PRODUCT"
        self.links.new(pictures[1], facing.inputs[0])
        self.sun = facing.inputs[1]
        lit = self.maths("MAXIMUM", facing.outputs["Value"], 0)
        apart = self.nodes.new("ShaderNodeSeparateXYZ")
        self.links.new(where, apart.inputs[0])
        both = self.maths("ADD", self.maths("MAXIMUM", apart.outputs["Z"], 0.05), lit)
        flat = self.maths("MULTIPLY", self.maths("DIVIDE", lit, both), 2 * FLAT)
        shade = self.maths("ADD", flat, self.maths("MULTIPLY", lit, 1 - FLAT))
        glow, out = self.nodes.new("ShaderNodeEmission"), self.nodes.new("ShaderNodeOutputMaterial")
        self.links.new(pictures[0], glow.inputs["Color"])
        self.links.new(self.maths("MULTIPLY_ADD", shade, SHINE, NIGHT), glow.inputs["Strength"])
        self.links.new(glow.outputs[0], out.inputs["Surface"])

    def maths(self, kind: str, *values: object) -> bpy.types.NodeSocket:
        return self.node("ShaderNodeMath", kind, values)

    def vector(self, kind: str, *values: object) -> bpy.types.NodeSocket:
        return self.node("ShaderNodeVectorMath", kind, values)

    def node(self, sort: str, kind: str, values: tuple[object, ...]) -> bpy.types.NodeSocket:
        """One step of arithmetic; each value is a number or what another step gives."""
        made = self.nodes.new(sort)
        made.operation = kind
        for value, into in zip(values, made.inputs, strict=False):
            if isinstance(value, bpy.types.NodeSocket):
                self.links.new(value, into)
            else:
                into.default_value = value
        return made.outputs[0]

    def pose(self, view: View, eye: Vector, x: float, y: float, radius: float, edge: float) -> None:
        """Her place and radius in pixels; `edge` is how far right of her middle the shadow begins, 1 being full."""
        self.ball.location = view.point(x, y, MOON_DEEP)
        self.ball.scale = [radius / view.scale(MOON_DEEP)] * 3
        self.ball.rotation_mode = "QUATERNION"
        self.ball.rotation_quaternion = (eye - self.ball.location).to_track_quat("Z", "Y")
        side = math.sqrt(1 - edge * edge)
        self.sun.default_value = (-side * math.cos(LEAN), side * math.sin(LEAN), edge)
