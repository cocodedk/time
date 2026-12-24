"""The slivers of light as things in space, and the lamps that let them and the five small suns light the board."""

import math

import bpy

from .board_view import View
from .moon_way import (
    SLIVER_LENGTH,
    SLIVER_POINTS,
    SLIVER_WIDTH,
    SUNS,
    ages,
    born,
    sun_place,
)

SLIVER_COLOUR, SUN_COLOUR = (0.93, 0.96, 1.0), (1.0, 0.93, 0.78)
SLIVER_SHINE = 8
SLIVER_POWER, SUN_POWER = 260, 50  # watts
GLEAM = 0.06  # the part of their mirror light that is shown: the caption stands on the polished table
NEAR = 3.2  # how near the board a sliver begins to light it


def shining() -> bpy.types.Material:
    stuff = bpy.data.materials.new("Sliver")
    stuff.use_nodes = True
    main = stuff.node_tree.nodes["Principled BSDF"]
    main.inputs["Base Color"].default_value = (0, 0, 0, 1)
    main.inputs["Emission Color"].default_value = (*SLIVER_COLOUR, 1)
    main.inputs["Emission Strength"].default_value = SLIVER_SHINE
    return stuff


class Slivers:
    """Five threads of light, and a lamp that goes with each and stays where its sun is."""

    def __init__(self) -> None:
        self.threads, self.lamps, white = [], [], shining()
        for _ in range(SUNS):
            curve = bpy.data.curves.new("Sliver", "CURVE")
            curve.dimensions, curve.bevel_depth, curve.use_fill_caps = "3D", 1, True
            curve.splines.new("POLY").points.add(SLIVER_POINTS - 1)
            curve.materials.append(white)
            self.threads.append(bpy.data.objects.new("Sliver", curve))

            self.lamps.append(bpy.data.objects.new("Lamp", bpy.data.lights.new("Lamp", "POINT")))
            self.lamps[-1].data.shadow_soft_size, self.lamps[-1].data.specular_factor = 0.25, GLEAM
            for made in (self.threads[-1], self.lamps[-1]):
                bpy.context.collection.objects.link(made)
            self.threads[-1].visible_shadow = False

    def pose(self, view: View, t: float, ways: dict[int, list[tuple[float, ...]]]) -> None:
        """`ways` are the slivers under way, by number, as moon_way gives them."""
        for i, age in enumerate(ages(t)):
            thread, lamp, open_ = self.threads[i], self.lamps[i], born(age)
            lamp.location = view.point(*sun_place(i), 0)
            lamp.data.energy, lamp.data.color = SUN_POWER * open_, SUN_COLOUR
            lamp.hide_render, thread.hide_render = open_ <= 0, i not in ways
            if i not in ways:
                continue
            points = [view.point(*spot) for spot in ways[i]]
            wide = SLIVER_WIDTH * min(1, age / SLIVER_LENGTH, (1 - age) / SLIVER_LENGTH + 1)
            for k, (point, spot) in enumerate(zip(thread.data.splines[0].points, points, strict=True)):
                point.co = (*spot, 1)
                thick = math.sin(math.pi * k / (SLIVER_POINTS - 1)) * wide / 2
                point.radius = max(thick, 0.05) / view.scale(ways[i][k][2])
            if open_ <= 0:
                middle = points[SLIVER_POINTS // 3]
                near = max(0.0, 1 - math.hypot(max(abs(middle[0]) - 5, 0), middle[1], middle[2]) / NEAR)
                lamp.location, lamp.data.color = middle, SLIVER_COLOUR
                lamp.data.energy = SLIVER_POWER * near
                lamp.hide_render = near <= 0
