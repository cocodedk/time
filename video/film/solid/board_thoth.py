"""Thoth at the end of the board: the scan of a bronze statuette, seated on black stone and lit by Moon and new days."""

import math

import bpy
from mathutils import Matrix, Vector

from ..constants import MODELS
from .board_light import (
    FILL_AT,
    FILL_POWER,
    FILL_SIZE,
    KEY_AT,
    KEY_POWER,
    KEY_SIZE,
    RIM_AT,
    RIM_POWER,
    RIM_SIZE,
    lamp,
    only,
)
from .board_moves import Move, ease
from .board_seat import build_seat
from .board_stuff import bronze
from .board_view import FLOOR, Spot, View
from .moon_way import SUNS, sun_place

Lamp = tuple[float, float, Spot]
MODEL = "thoth.glb"
TALL = 8.2  # his height with the crown, in squares
AT, TURN = (5.65, 0.75), math.radians(24)  # where his toes begin, and how far he turns from the board's line to us
LAP, FEET = (0.30, 0.0, 0.31), (0.10, 0.0, 0.04)  # in parts of his height: his feet stay still when he leans
LEAN, LEAN_IN, LEAN_OUT = math.radians(1.3), 1.0, 1.8  # how far he leans over a move, and seconds in and out
LAMPS: tuple[Lamp, ...] = (  # watts, width, place: he is dark metal and shows only what he mirrors
    (KEY_POWER, KEY_SIZE, KEY_AT), (FILL_POWER, FILL_SIZE, FILL_AT), (RIM_POWER, RIM_SIZE, RIM_AT),  # as on the pieces
    (6200, 5, (-9, -8, 9)),  # the Moon's glow on his front
    (1700, 8, (14, -20, 7)),  # the sky, so that the seat is not lost in the dark
    (9000, 2.5, (2, 17, 12)),  # a rim along beak, crown and arm
    (6500, 1.5, (19, 9, 9)))  # and one down his back
FLOOR_LAMP, FLOOR_GLEAM = (6000, 4, (8, 17, 10)), 0.018  # from behind, on the table: his seat stands dark in it
COMES, COMING = 0.2, 2.6  # seconds: he comes out of the dark while the camera draws back
DAY_POWER, DAY_SIZE, DAY_COLOUR = 170, 0.5, (1.0, 0.95, 0.84)  # what each new day throws on him


def statue() -> bpy.types.Object:
    """The scan, one unit high: toes at 0, looking along -x."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(MODELS / MODEL))
    come = set(bpy.data.objects) - before
    bpy.context.view_layer.update()
    made = next(thing for thing in come if thing.type == "MESH")
    mesh, place = made.data, made.matrix_world.copy()
    for thing in come - {made}:
        bpy.data.objects.remove(thing)
    mesh.transform(Matrix.Rotation(-math.pi / 2, 4, "Z") @ place)
    low, high = ([pick(v.co[i] for v in mesh.vertices) for i in range(3)] for pick in (min, max))
    size = 1 / (high[2] - low[2])
    mesh.transform(Matrix.Scale(size, 4) @ Matrix.Translation((-low[0], -(low[1] + high[1]) / 2, -low[2])))
    bronze(mesh.materials[0])
    return made


def leaning(t: float, moves: tuple[Move, ...]) -> float:
    """0 to 1: he bends a little over the board with each of his own moves, the blue reels, and sits back after it."""
    upright = 1.0
    for move in moves:
        if move.piece % 2:
            over = ease((t - move.start + LEAN_IN / 2) / LEAN_IN) * (1 - ease((t - move.start - move.seconds) / LEAN_OUT))
            upright *= 1 - over
    return 1 - upright


class Thoth:
    """The figure on its seat, and the lamps that shine on him alone."""

    def __init__(self, table: bpy.types.Object) -> None:
        self.figure = statue()
        self.place = Matrix.Translation((*AT, FLOOR)) @ Matrix.Rotation(TURN, 4, "Z") @ Matrix.Scale(TALL, 4)
        self.middle = self.place @ Vector(LAP)
        him = bpy.data.collections.new("Thoth")
        self.things = [self.figure, *build_seat()]
        for thing in self.things:
            thing.matrix_world = self.place
            him.objects.link(thing)
        self.lamps = [lamp(*each, him, self.middle) for each in LAMPS]
        self.lamps.append(lamp(*FLOOR_LAMP, only(table, "INCLUDE"), self.place @ Vector(FEET)))
        self.lamps[-1].data.specular_factor = FLOOR_GLEAM
        self.days = [lamp(0, DAY_SIZE, (0, 0, 1), him, self.middle) for _ in range(SUNS)]
        for day in self.days:
            day.data.color = DAY_COLOUR

    def pose(self, view: View, t: float, moves: tuple[Move, ...], shining: list[float]) -> None:
        """`shining` is how far each new day has opened."""
        for each, (power, _, _) in zip(self.lamps, (*LAMPS, FLOOR_LAMP), strict=True):
            each.data.energy = power * ease((t - COMES) / COMING)
        feet = Matrix.Translation(FEET)
        lean = Matrix.Rotation(-LEAN * leaning(t, moves), 4, "Y")
        self.figure.matrix_world = self.place @ feet @ lean @ feet.inverted()
        for number, (day, open_) in enumerate(zip(self.days, shining, strict=True)):
            day.location = view.point(*sun_place(number), 0)
            day.rotation_euler = (self.middle - day.location).to_track_quat("-Z", "Y").to_euler()
            day.data.energy, day.hide_render = DAY_POWER * open_, open_ <= 0
