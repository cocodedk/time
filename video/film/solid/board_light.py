"""The camera on the board, and the Moon's light on it."""

import math

import bpy
from mathutils import Vector

from ..constants import HEIGHT, WIDTH
from .board_view import View

SENSOR = 36.0  # millimetres
MOONLIGHT = (0.90, 0.95, 1.0)
KEY_POWER, KEY_SIZE = 6800, 1.3  # watts, and the lamp's width: small, so that shadows have an edge
KEY_AT = (-18, -2, 12)  # from the Moon's side, but higher, so that her light reaches over the board
FILL_POWER, FILL_SIZE, FILL_AT = 950, 12, (-8, -22, 8)  # what the sky gives back
RIM_POWER, RIM_SIZE, RIM_AT = 2200, 2, (-10, 20, 8)  # straight from the Moon: a bright edge on every piece
TABLE_GLEAM = 0.05  # the part of the lamps' mirror light that the table shows: the caption stands there
BLUR = 7.0  # f-stop
SHADOW_POOL = "1024"  # megabytes: the lamps on Thoth need more than Blender sets aside
MIDDLE = Vector((0, 0, 0))  # of the board


def only(table: bpy.types.Object, state: str) -> bpy.types.Collection:
    """What a lamp shines on: the table alone (INCLUDE), or all but the table (EXCLUDE)."""
    lights = bpy.data.collections.new("Lit")
    lights.objects.link(table)
    lights.collection_objects[0].light_linking.link_state = state
    return lights


def lamp(power: float, size: float, at: tuple[float, float, float], lights: bpy.types.Collection,
         aim: Vector = MIDDLE) -> bpy.types.Object:
    made = bpy.data.objects.new("Moonlight", bpy.data.lights.new("Moonlight", "AREA"))
    bpy.context.collection.objects.link(made)
    made.light_linking.receiver_collection = lights
    made.data.energy, made.data.size, made.data.color, made.data.shape = power, size, MOONLIGHT, "DISK"
    made.location = at
    made.rotation_euler = (aim - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    return made


class Eye:
    """The camera, moved so that a View's numbers come true on the screen."""

    def __init__(self, table: bpy.types.Object) -> None:
        scene = bpy.context.scene
        scene.eevee.shadow_pool_size = SHADOW_POOL
        scene.camera = self.camera = bpy.data.objects.new("Eye", bpy.data.cameras.new("Eye"))
        bpy.context.collection.objects.link(self.camera)
        lens = self.camera.data
        lens.sensor_width, lens.clip_end = SENSOR, 200
        lens.dof.use_dof, lens.dof.aperture_fstop = True, BLUR
        scene.view_settings.look = "AgX - Medium High Contrast"
        lamp(KEY_POWER, KEY_SIZE, KEY_AT, only(table, "INCLUDE")).data.specular_factor = TABLE_GLEAM
        self.others = only(table, "EXCLUDE")
        for power, size, at in ((KEY_POWER, KEY_SIZE, KEY_AT), (FILL_POWER, FILL_SIZE, FILL_AT),
                                (RIM_POWER, RIM_SIZE, RIM_AT)):
            lamp(power, size, at, self.others)

    def spare(self, things: list[bpy.types.Object]) -> None:
        """Keeps the Moon's lamps off these: they have their own."""
        for thing in things:
            self.others.objects.link(thing)
            self.others.collection_objects[-1].light_linking.link_state = "EXCLUDE"

    def pose(self, view: View) -> Vector:
        """Returns where the camera stands."""
        turn, tip, lens = math.radians(view.yaw), math.radians(view.pitch), self.camera.data
        self.camera.location = Vector((math.sin(turn) * math.cos(tip), -math.cos(turn) * math.cos(tip),
                                       math.sin(tip))) * view.distance
        self.camera.rotation_euler = (math.pi / 2 - tip, 0, turn)
        lens.lens = view.size * view.distance / WIDTH * SENSOR
        lens.shift_x, lens.shift_y = (WIDTH / 2 - view.x) / WIDTH, (view.y - HEIGHT / 2) / WIDTH
        lens.dof.focus_distance = view.distance
        return self.camera.location
