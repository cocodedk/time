"""Shot 10: the sickle of Kronos, forged iron, swinging along the row of years. The suns light it until they go out."""

import math

import bpy

from ..constants import HEIGHT, WIDTH
from .sickle_blade import FERRULE, UNIT, WOOD, blade, turned
from .sickle_iron import black_wood, iron
from .sickle_path import SICKLE_FROM, YEARS, row_y, strokes, swallowed, year_x

SECONDS = 5.9

FAR, SENSOR = 40, 36
ROLL, YAW, LEAN = (13, -12), (30, -24), 7
NEAR, AWAY = 2.0, -2.0
CHOP, CHOP_LAG = 1.6, 0.18
SUN_NEAR, SUN_POWER = 1.1, 260
SUN_WHITE = (1, 0.97, 0.9)
# (where, power, size, colour): a strong light high on the left, a soft one that the ground edge catches on the right,
# and a thin cold one from behind.
KEY = ((-9, 9, 13), 3600, 4, (1, 1, 1))
FILL = ((13, 1, 15), 480, 5, (0.94, 0.97, 1))
RIM = ((9, 5, -9), 1500, 5, (0.86, 0.93, 1))


def point(x: float, y: float, z: float) -> tuple[float, float, float]:
    """A place in the world that the camera sees at pixel (x, y), `z` in front of the picture's plane."""
    share = (FAR - z) / FAR / UNIT
    return (x - WIDTH / 2) * share, (HEIGHT / 2 - y) * share, z


def lamp(kind: str, where: tuple, power: float, size: float, color: tuple) -> bpy.types.Object:
    data = bpy.data.lights.new(kind, kind)
    data.energy, data.color = power, color
    if kind == "AREA":
        data.size = size
    else:
        data.shadow_soft_size = size
    made = bpy.data.objects.new(kind, data)
    made.location = where
    bpy.context.collection.objects.link(made)
    return made


def aim(thing: bpy.types.Object) -> None:
    """Turns a lamp to the middle of the picture."""
    thing.rotation_euler = (-thing.location).to_track_quat("-Z", "Y").to_euler()


def dim_room() -> None:
    """A dark room with soft pale patches, so that the iron has something to reflect."""
    tree = bpy.context.scene.world.node_tree
    where = tree.nodes.new("ShaderNodeTexCoord")
    cloud = tree.nodes.new("ShaderNodeTexNoise")
    cloud.inputs["Scale"].default_value, cloud.inputs["Detail"].default_value = 1.7, 1
    ramp = tree.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = 0.48, (0.004, 0.0045, 0.005, 1)
    ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = 0.68, (0.3, 0.31, 0.33, 1)
    tree.links.new(where.outputs["Generated"], cloud.inputs["Vector"])
    tree.links.new(cloud.outputs["Fac"], ramp.inputs["Fac"])
    tree.links.new(ramp.outputs["Color"], tree.nodes["Background"].inputs["Color"])


def build() -> None:
    hand = bpy.data.objects.new("Sickle", None)
    bpy.context.collection.objects.link(hand)
    dark = iron("Iron", edge=False)
    for part in (blade(iron("Blade iron", edge=True)), turned("Ferrule", FERRULE, dark),
                 turned("Handle", WOOD, black_wood())):
        part.parent = hand
    for i in range(YEARS):
        lamp("POINT", point(year_x(i), row_y(year_x(i)), SUN_NEAR), SUN_POWER, 0.25, SUN_WHITE).name = f"Sun {i}"
    for setting in (KEY, FILL, RIM):
        aim(lamp("AREA", *setting))
    dim_room()
    eye = bpy.data.objects.new("Eye", bpy.data.cameras.new("Eye"))
    eye.location = (0, 0, FAR)
    eye.data.sensor_width, eye.data.lens = SENSOR, SENSOR * FAR * UNIT / WIDTH
    bpy.context.collection.objects.link(eye)
    bpy.context.scene.camera = eye


def pose(t: float) -> None:
    """The edge meets each sun on the beat, while the whole sickle turns over in one long swing."""
    now = t + SICKLE_FROM
    done = strokes(now)
    x = year_x(done)
    across = x / WIDTH
    chop = math.sin(math.tau * (done - CHOP_LAG))
    hand = bpy.data.objects["Sickle"]
    hand.location = point(x, row_y(x), NEAR + (AWAY - NEAR) * across)
    hand.rotation_euler = [math.radians(a) for a in (
        LEAN, YAW[0] + (YAW[1] - YAW[0]) * across, ROLL[0] + (ROLL[1] - ROLL[0]) * across + CHOP * chop)]
    for i in range(YEARS):
        bpy.data.objects[f"Sun {i}"].data.energy = SUN_POWER * (1 - swallowed(i, now))
