"""The planet Jupiter on the film's shared circle. Its bands flow at their own speeds, and its spots turn."""

import math

import bpy
import numpy as np

from film.constants import CIRCLE_R, CIRCLE_Y, HEIGHT, WIDTH

from .jupiter_clouds import clouds, drift

SECONDS = 8
FLATTENED = 0.935  # Jupiter spins so fast that it is wider than it is high
DISTANCE, SENSOR = 14.0, 36.0
BELOW, LEAN = math.radians(3), math.radians(3.1)  # we look from a little south, and its axis leans a little
TURN_START, TURN_SPEED = math.radians(-90 - 53), math.radians(1.3)  # the great spot's place, and the slow turn a second
STREAM_SPEED, WHIRL_SPEED = 0.42, 0.11  # degrees a second for the strongest stream, and for a whirl of strength 1
SUN_FROM, SUN_STRENGTH, SUN_SIZE = (-0.48, -0.84, 0.26), 3.75, math.radians(0.6)
LIMB = 0.42  # how much the air at the edge swallows
RELIEF, RELIEF_DEPTH = 0.12, 0.004
CLOCK = "Clock"


def image(name: str, rows: np.ndarray) -> bpy.types.Image:
    """Numbers from north to south as a picture that no colour setting touches."""
    height, width, channels = rows.shape
    made = bpy.data.images.new(name, width, height, float_buffer=True, is_data=True)
    pixels = np.ones((height, width, 4), np.float32)
    pixels[:, :, :channels] = rows[::-1]
    made.pixels.foreach_set(pixels.ravel())
    made.pack()
    return made


def linear(colour: np.ndarray) -> np.ndarray:
    return np.where(colour < 0.04045, colour / 12.92, ((colour + 0.055) / 1.055) ** 2.4)


def material() -> bpy.types.Material:
    """Cloud colours that slide along the winds: each place shows what the wind has brought there by now."""
    colour, east, north = clouds()
    wind = np.dstack([(drift() * STREAM_SPEED + east * WHIRL_SPEED) / 360, north * WHIRL_SPEED / 180])
    made = bpy.data.materials.new("Jupiter")
    made.use_nodes = True
    tree = made.node_tree
    tree.nodes.clear()

    def node(kind: str, *inputs: object, **settings: object) -> bpy.types.Node:
        """A node with its first inputs filled by numbers or by other nodes' outputs."""
        new = tree.nodes.new(f"ShaderNode{kind}")
        for key, value in settings.items():
            setattr(new, key, value)
        for socket, value in zip(new.inputs, inputs, strict=False):
            if isinstance(value, bpy.types.NodeSocket):
                tree.links.new(value, socket)
            elif value is not None:
                socket.default_value = value
        return new

    place = node("UVMap").outputs[0]
    blowing = node("TexImage", place, image=image("Wind", wind)).outputs[0]
    clock = node("Value", name=CLOCK).outputs[0]
    moved = node("VectorMath", blowing, clock, operation="SCALE")
    tree.links.new(clock, moved.inputs["Scale"])
    here = node("VectorMath", place, moved.outputs[0], operation="SUBTRACT").outputs[0]
    cloud = node("TexImage", here, image=image("Clouds", linear(colour)), interpolation="Cubic").outputs[0]
    facing = node("Math", 1.0, node("LayerWeight", 0.5).outputs["Facing"], operation="SUBTRACT").outputs[0]
    limb = node("Math", facing, LIMB, operation="POWER").outputs[0]
    dimmed = node("VectorMath", cloud, limb, operation="SCALE")
    tree.links.new(limb, dimmed.inputs["Scale"])
    relief = node("Bump")
    relief.inputs["Strength"].default_value = RELIEF
    relief.inputs["Distance"].default_value = RELIEF_DEPTH
    tree.links.new(cloud, relief.inputs["Height"])
    surface = node("BsdfDiffuse", dimmed.outputs[0], 1.0, relief.outputs[0])
    node("OutputMaterial", surface.outputs[0])
    return made


def camera() -> None:
    """A long lens, set so that the planet's equator is exactly as wide as the shared circle."""
    made = bpy.data.cameras.new("Camera")
    eye = bpy.data.objects.new("Camera", made)
    seen = math.tan(math.asin(1 / DISTANCE))
    made.sensor_width, made.lens = SENSOR, CIRCLE_R / WIDTH * SENSOR / seen
    made.shift_y = (CIRCLE_Y - HEIGHT / 2) / WIDTH
    eye.location = (0, -DISTANCE * math.cos(BELOW), -DISTANCE * math.sin(BELOW))
    eye.rotation_mode = "XYZ"
    eye.rotation_euler = (math.pi / 2 + BELOW, 0, 0)
    bpy.context.collection.objects.link(eye)
    bpy.context.scene.camera = eye


def build() -> None:
    bpy.context.scene.view_settings.view_transform = "Standard"  # the clouds' colours are final, no film curve on top
    bpy.ops.mesh.primitive_uv_sphere_add(segments=256, ring_count=128, radius=1)
    planet = bpy.context.object
    planet.name, planet.scale = "Jupiter", (1, 1, FLATTENED)
    bpy.ops.object.shade_smooth()
    planet.data.materials.append(material())
    sun = bpy.data.lights.new("Sun", "SUN")
    sun.energy, sun.angle = SUN_STRENGTH, SUN_SIZE
    lamp = bpy.data.objects.new("Sun", sun)
    lamp.location = SUN_FROM
    lamp.rotation_euler = lamp.location.to_track_quat("Z", "Y").to_euler()
    bpy.context.collection.objects.link(lamp)
    camera()


def pose(t: float) -> None:
    """Halfway the clouds lie as they were stirred; before and after, the winds pull them a little back or on."""
    planet = bpy.data.objects["Jupiter"]
    planet.rotation_euler = (0, LEAN, TURN_START + TURN_SPEED * t)
    planet.active_material.node_tree.nodes[CLOCK].outputs[0].default_value = t - SECONDS / 2
