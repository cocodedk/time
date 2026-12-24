"""What the egg's scenes have in common inside Blender: the camera on the shared circle, lights, and small node helpers."""

import bpy
from mathutils import Vector

from film.constants import CIRCLE_X, CIRCLE_Y, HEIGHT, WIDTH
from film.solid.egg_view import EGG_DOWN, UNIT

LENS, SENSOR = 135, 36
SHADOW_RAYS, SHADOW_STEPS = 3, 8
DISTANCE = LENS / SENSOR * WIDTH / UNIT

Vec = tuple[float, float, float]


def smooth_shadows() -> None:
    """More shadow rays, and no ray tracing: it only adds sparkles to the shell's dark side."""
    eevee = bpy.context.scene.eevee
    eevee.use_raytracing = False
    eevee.shadow_ray_count, eevee.shadow_step_count = SHADOW_RAYS, SHADOW_STEPS


def add_camera() -> bpy.types.Object:
    """A long lens whose axis meets the screen exactly in the middle of the shared circle."""
    smooth_shadows()
    data = bpy.data.cameras.new("Camera")
    data.lens, data.sensor_width, data.clip_end = LENS, SENSOR, 4 * DISTANCE
    data.shift_x, data.shift_y = (WIDTH / 2 - CIRCLE_X) / WIDTH, (CIRCLE_Y - HEIGHT / 2) / WIDTH
    camera = bpy.data.objects.new("Camera", data)
    camera.rotation_euler = Vector((0, 1, 0)).to_track_quat("-Z", "Z").to_euler()
    bpy.context.collection.objects.link(camera)
    bpy.context.scene.camera = camera
    return camera


def stand(camera: bpy.types.Object, zoom: float) -> None:
    """Moves the camera to where one unit at the egg's middle is `zoom` * UNIT pixels long."""
    camera.location = (0, -DISTANCE / zoom, EGG_DOWN)


def add_light(name: str, size: float, color: Vec = (1, 1, 1)) -> bpy.types.Object:
    """A square, white, soft light. Aim it with shine()."""
    data = bpy.data.lights.new(name, "AREA")
    data.size, data.color = size, color
    light = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(light)
    return light


def shine(light: bpy.types.Object, place: Vec, watts: float, at: Vec = (0, 0, 0)) -> None:
    light.location, light.data.energy = place, watts
    light.rotation_euler = (Vector(at) - Vector(place)).to_track_quat("-Z", "Y").to_euler()


class Nodes:
    """Builds a material's node tree in few words."""

    def __init__(self, material: bpy.types.Material) -> None:
        self.tree = material.node_tree
        self.skin = self.tree.nodes["Principled BSDF"]

    def add(self, kind: str, inputs: dict[str | int, object] | None = None, **settings: object) -> bpy.types.Node:
        """A node; an input that is a socket gets linked, anything else is its value."""
        node = self.tree.nodes.new(f"ShaderNode{kind}")
        for name, value in settings.items():
            setattr(node, name, value)
        self.fill(node, inputs or {})
        return node

    def fill(self, node: bpy.types.Node, inputs: dict[str | int, object]) -> None:
        for name, value in inputs.items():
            if isinstance(value, bpy.types.NodeSocket):
                self.tree.links.new(value, node.inputs[name])
            else:
                node.inputs[name].default_value = value

    def scale(self, value: bpy.types.NodeSocket, low: float, high: float, to: tuple[float, float]) -> bpy.types.NodeSocket:
        """Maps low..high to the two numbers of `to`, softly, and holds them outside."""
        return self.add("MapRange", {0: value, 1: low, 2: high, 3: to[0], 4: to[1]}, interpolation_type="SMOOTHSTEP").outputs[0]


def new_material(name: str) -> tuple[bpy.types.Material, Nodes]:
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    return material, Nodes(material)
