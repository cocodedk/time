"""The burning air of shot 5: Blender's own fire, one box of air for each twin, worked out once and kept on disk."""

import inspect
import math
import shutil
from pathlib import Path
from typing import NamedTuple

import bpy
import numpy as np

from ..constants import BUILD, FPS
from . import fire_way
from .board_moves import ease
from .fire_way import APART, BRIGHT, DARK, hearth, strength

AIR = BUILD / "fire"
# The box: how far it reaches beside a hearth, how deep and high it is, its floor, and the size of one cell of air.
BESIDE, DEEP, HIGH, FLOOR, CELL = 2.9, 1.7, 5.3, -0.2, 0.026
# Hot gas rises this hard; no more than so many steps a frame, each no longer than so many cells of way.
LIFT, STEPS, STEP_CELLS, WHIRLS = 5, 4, 4, 0.05
# A hearth is a row of small mouths of gas: half its width, their depth and sizes, and how far they wander.
HALF, BACK, SIZES, WANDER, RISE_OUTSIDE = 0.95, 0.3, (0.09, 0.19), 0.12, 0.18
# How fast the gas leaves upwards, swings aside and leans to the middle; how much sooner it burns out at the sides.
UP, ASIDE, INWARD, TAPER = 1.0, 1.0, 0.6, 0.55
PACE, KEY_EVERY = (2.5, 8), 2


class Twin(NamedTuple):
    """How one twin burns: its side, luck, mouths, how fast its gas burns up, how unsteadily, and how it smokes."""

    side: int
    seed: int
    mouths: int
    burning: float
    unsteady: float
    smoke: float
    smoke_frames: int


TWINS = Twin(BRIGHT, 1, 13, 0.42, 0.4, 0, 5), Twin(DARK, 4, 13, 0.46, 0.45, 2.0, 45)


def frame(t: float) -> int:
    return round(t * FPS) + 1


def mouth(twin: Twin, number: int, rng: np.random.Generator, seconds: float) -> bpy.types.Object:
    """One small mouth of gas that flickers and wanders."""
    out = (number + 0.5 + rng.uniform(-0.5, 0.5)) / twin.mouths * 2 - 1
    back = rng.uniform(-BACK, BACK) * (1 - 0.5 * abs(out))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=rng.uniform(*SIZES), segments=16, ring_count=8)
    thing = bpy.context.object
    thing.hide_render = True
    fluid = thing.modifiers.new("gas", "FLUID")
    fluid.fluid_type = "FLOW"
    gas = fluid.flow_settings
    gas.flow_type, gas.flow_behavior, gas.surface_distance, gas.use_initial_velocity = "FIRE", "INFLOW", 0.5, True
    beat, pace = rng.uniform(0, math.tau, 6), rng.uniform(*PACE, 3)
    for key in range(1, frame(seconds) + 1, KEY_EVERY):
        t = (key - 1) / FPS
        a, b, c = t * pace
        gust, force = math.sin(a + beat[0]) + 0.6 * math.sin(1.9 * b + beat[1]), strength(twin.side, t)
        gas.use_inflow = force > 0
        gas.fuel_amount = force * (1 - TAPER * abs(out) ** 1.3) * max(0.02, 0.8 + twin.unsteady * gust)
        gas.velocity_coord = (ASIDE * math.sin(b + beat[2]) - INWARD * out, 0.6 * ASIDE * math.sin(c + beat[3]),
                              force * UP * (1 + 0.4 * gust))
        thing.location = (hearth(twin.side, t) + HALF * out + WANDER * math.sin(0.8 * c + beat[4]),
                          back + WANDER * math.sin(a + beat[5]), RISE_OUTSIDE * abs(out))
        for what in ("use_inflow", "fuel_amount", "velocity_coord"):
            gas.keyframe_insert(what, frame=key)
        thing.keyframe_insert("location", frame=key)
    return thing


def box(twin: Twin) -> bpy.types.Object:
    """The air around one twin, from the middle to where it ends."""
    size = 2 * BESIDE + APART, DEEP, HIGH
    bpy.ops.mesh.primitive_cube_add(size=1, location=(twin.side * APART / 2, 0, FLOOR + HIGH / 2), scale=size)
    bpy.ops.object.transform_apply(location=False, rotation=False)
    air = bpy.context.object
    fluid = air.modifiers.new("air", "FLUID")
    fluid.fluid_type = "DOMAIN"
    rules = fluid.domain_settings
    rules.domain_type, rules.resolution_max = "GAS", round(max(size) / CELL)
    rules.use_adaptive_domain, rules.adapt_margin, rules.adapt_threshold = True, 6, 0.005
    rules.alpha, rules.beta, rules.vorticity = 0, LIFT, WHIRLS
    rules.cfl_condition, rules.timesteps_max = STEP_CELLS, STEPS
    rules.burning_rate, rules.flame_smoke = twin.burning, twin.smoke
    rules.use_dissolve_smoke, rules.dissolve_speed = True, twin.smoke_frames
    for wall in ("front", "back", "left", "right", "top", "bottom"):
        setattr(rules, f"use_collision_border_{wall}", False)
    return air


def burn(twin: Twin, seconds: float) -> bpy.types.Object:
    """One twin's fire over the whole shot. It takes long, so it is worked out anew only when its recipe has changed."""
    air, rng = box(twin), np.random.default_rng(twin.seed)
    rules, kept = air.modifiers["air"].domain_settings, AIR / str(twin.seed)
    hearths = bpy.data.collections.new(f"hearth {twin.seed}")
    for number in range(twin.mouths):
        hearths.objects.link(mouth(twin, number, rng, seconds))
    rules.fluid_group = hearths
    rules.cache_type, rules.cache_frame_end = "ALL", frame(seconds)
    rules.cache_directory = str(kept)
    recipe = "\n".join([f"{twin} {seconds}", *(Path(module).read_text() for module in (__file__, fire_way.__file__)), inspect.getsource(ease)])
    done = kept / "recipe.txt"
    if not done.exists() or done.read_text() != recipe:
        shutil.rmtree(kept, ignore_errors=True)
        with bpy.context.temp_override(object=air, active_object=air):
            bpy.ops.fluid.bake_all()
        done.write_text(recipe)
    return air
