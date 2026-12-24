"""The senet board: an ebony box inlaid with ivory, on a round table of black stone."""

import math
import random

import bpy

from .board_stuff import ebony, faience, ivory, stone
from .board_view import (
    BOX_HEIGHT,
    COLUMNS,
    FLOOR,
    HALF_LENGTH,
    HALF_WIDTH,
    RIM,
    ROWS,
    Spot,
    square_centre,
)

SQUARE, SQUARE_THICK = 0.865, 0.10
SQUARE_TOP = -0.012  # the squares lie a hair under the ebony between them
JITTER, TILT = 0.007, 0.006  # small faults of the hand: units, radians
TABLE_RADIUS, TABLE_THICK = 9.6, 0.7
PETALS, PETAL_FOOT, PETAL_HEIGHT = 27, -0.80, 0.50  # lotus petals along the front of the box
LINES = ((-0.17, 0.022), (-0.90, 0.022), (-1.10, 0.034))  # ivory lines round the box: height, half width
BAR, FOOT = 0.1, 0.34
Line = list[tuple[float, float]]


def slab(name: str, size: Spot, at: Spot, stuff: bpy.types.Material, bevel: float) -> bpy.types.Object:
    """A block with softly broken edges."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=at)
    made = bpy.context.object
    made.name, made.scale = name, size
    bpy.ops.object.transform_apply(location=False, rotation=False)
    made.data.materials.append(stuff)
    edge = made.modifiers.new("Edge", "BEVEL")
    edge.width, edge.segments = bevel, 4
    bpy.ops.object.shade_smooth_by_angle()
    return made


def ring(wide: float, high: float, x: float = 0, y: float = 0, start: float = 0, end: float = 360) -> Line:
    angles = [math.radians(start + (end - start) * i / 24) for i in range(25)]
    return [(x + wide * math.cos(a), y + high * math.sin(a)) for a in angles]


def signs() -> dict[int, list[Line]]:
    """What is cut into the special squares, each in a box from -0.5 to 0.5."""
    waves = [[(-0.30 + 0.0375 * i, y + 0.045 * math.cos(i * math.pi / 2)) for i in range(17)] for y in (-0.19, 0, 0.19)]
    return {
        15: [ring(0.10, 0.15, 0, 0.17, -80, 260), [(0, 0.02), (0, -0.32)], [(-0.18, -0.03), (0.18, -0.03)]],
        26: [ring(0.13, 0.13, 0, -0.18), [(0, -0.05), (0, 0.32)], [(-0.13, 0.17), (0.13, 0.17)],
             [(-0.09, 0.26), (0.09, 0.26)]],
        27: waves,
        28: [[(x, -0.24), (x, 0.24)] for x in (-0.18, 0, 0.18)],
        29: [[(x, -0.24), (x, 0.24)] for x in (-0.1, 0.1)],
        30: [ring(0.25, 0.25), ring(0.06, 0.06)],
    }


def drawn(name: str, lines: list[Line], stuff: bpy.types.Material, thick: float, filled: bool) -> bpy.types.Object:
    """Lines as round threads, or closed outlines as thin plates, flat in their own x and y."""
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "2D" if filled else "3D"
    if filled:
        curve.fill_mode, curve.extrude = "BOTH", thick
    curve.bevel_depth, curve.bevel_resolution = thick, 3
    for line in lines:
        spline = curve.splines.new("POLY")
        spline.points.add(len(line) - 1)
        spline.use_cyclic_u = filled
        for point, (x, y) in zip(spline.points, line, strict=True):
            point.co = (x, y, 0, 1)
    curve.materials.append(stuff)
    made = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(made)
    return made


def petals(stuffs: tuple[bpy.types.Material, bpy.types.Material]) -> None:
    """A row of pointed lotus petals let into the front, ivory and blue by turns."""
    step = 2 * (HALF_LENGTH + RIM - 0.08) / PETALS
    shape = [(math.sin(math.pi * k / 12) * step * 0.44, PETAL_HEIGHT * (1 - abs(k - 12) / 12) ** 1.3)
             for k in range(24)]
    for i in range(PETALS):
        petal = drawn("Petal", [shape], stuffs[i % 2], 0.008, True)
        petal.rotation_euler.x = math.pi / 2
        petal.location = ((i - (PETALS - 1) / 2) * step, -HALF_WIDTH - RIM, PETAL_FOOT)


def bar(number: int, last: int) -> tuple[float, float]:
    """Thickness and middle of one of the bars between the squares; the first and the last are the rim."""
    middle = number - last / 2
    if number in (0, last):
        return RIM, middle + math.copysign(RIM / 2, middle)
    return BAR, middle


def build_board() -> None:
    """The box with its thirty squares, its signs, its ornament and its feet."""
    rng = random.Random(30)
    wood, bone, blue = ebony(), ivory(), faience()
    long, wide = 2 * (HALF_LENGTH + RIM), 2 * (HALF_WIDTH + RIM)
    slab("Box", (long, wide, BOX_HEIGHT - SQUARE_THICK), (0, 0, -(BOX_HEIGHT + SQUARE_THICK) / 2), wood, 0.03)
    for column in range(COLUMNS + 1):
        thick, middle = bar(column, COLUMNS)
        slab("Bar", (thick, wide, SQUARE_THICK), (middle, 0, -SQUARE_THICK / 2), wood, 0.014)
    for row in range(ROWS + 1):
        thick, middle = bar(row, ROWS)
        slab("Bar", (long - 0.01, thick, SQUARE_THICK), (0, middle, -SQUARE_THICK / 2 - 0.001), wood, 0.014)
    for number in range(1, COLUMNS * ROWS + 1):
        x, y = square_centre(number)
        at = (x + rng.uniform(-JITTER, JITTER), y + rng.uniform(-JITTER, JITTER), SQUARE_TOP - SQUARE_THICK / 2)
        square = slab("Square", (SQUARE, SQUARE, SQUARE_THICK), at, bone, 0.02)
        square.rotation_euler = [rng.uniform(-TILT, TILT) for _ in range(3)]
    for number, lines in signs().items():
        drawn("Sign", lines, wood, 0.020, False).location = (*square_centre(number), SQUARE_TOP)
    for height, half in LINES:
        slab("Line", (long + 0.012, wide + 0.012, 2 * half), (0, 0, height), bone, 0.005)
    petals((bone, blue))
    for x in (-1, 1):
        for y in (-1, 1):
            under = (x * (long - FOOT) / 2, y * (wide - FOOT) / 2, (FLOOR - BOX_HEIGHT) / 2)
            slab("Foot", (FOOT, FOOT, -FLOOR - BOX_HEIGHT), under, wood, 0.02)


def build_table() -> bpy.types.Object:
    bpy.ops.mesh.primitive_cylinder_add(vertices=256, radius=TABLE_RADIUS, depth=TABLE_THICK,
                                        location=(0, 0, FLOOR - TABLE_THICK / 2))
    table = bpy.context.object
    table.data.materials.append(stone())
    edge = table.modifiers.new("Edge", "BEVEL")
    edge.width, edge.segments = 0.06, 5
    bpy.ops.object.shade_smooth_by_angle()
    return table
