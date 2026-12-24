"""Shot 19: the egg of the beginning comes back out of the night, cracks, and opens; its light breaks out at OPENS."""

import math

import bpy

from film.solid.egg_pieces import REACH, Piece, break_shell
from film.solid.egg_shell import SOFT_WALL, add_egg, shell_material
from film.solid.egg_stage import (
    Nodes,
    add_camera,
    add_light,
    new_material,
    shine,
    stand,
)
from film.solid.egg_view import OPENS, mix, push, soft

SECONDS = 10
FIRST_LIGHT, LIGHT_SECONDS = 2.0, 3.0
# The lamp travels from behind the egg to its front: degrees round it as we see it, and how far behind it. When the egg
# opens it goes down to a part of its light, so that the egg's own light is the stronger one.
ANGLE, BEHIND, AWAY, SWING_SECONDS = (60, 142), (5.4, -7.0), 9.0, 6.0
LAMP_WATTS, LAMP_LEFT, LAMP_DOWN_SECONDS = 2700, 0.13, 0.45
# Fine dark cracks run out from the break: when, seconds for each radian, and how wide they gape.
CRACKS_AT, CRACKS_PACE, CRACKS_SECONDS, CRACKS_WIDE = 6.7, 0.75, 0.5, 0.022
HARDEN_SECONDS = 1.2  # before the cracks light stops wandering inside the shell: it would stop at each piece's edge
JOLT, JOLT_PACE, DRIFT, TURN = 0.13, 14, 0.75, 0.20
INNER_LIGHT = (0.93, 0.965, 1.0)  # white, only just cool
CORE_SIZE, CORE, THROUGH_SHELL = 0.9, 11, 5.0
FLARE_SECONDS, SWELL_SECONDS, FLARE = 0.16, 1.2, 0.5  # the light leaps to FLARE of its strength, then swells

scene: dict = {}


def light_through(material: bpy.types.Material) -> bpy.types.NodeSocket:
    """Lets white light shine through the thin wall beside the cracks. Gives back its strength."""
    nodes = Nodes(material)
    strength = nodes.add("Value").outputs[0]
    glow = nodes.add("Attribute", attribute_name="glow").outputs["Fac"]
    glow = nodes.add("Math", {0: glow, 1: strength}, operation="MULTIPLY").outputs[0]
    nodes.fill(nodes.skin, {"Emission Color": (*INNER_LIGHT, 1), "Emission Strength": glow})
    return strength


def add_core() -> tuple[bpy.types.Object, bpy.types.NodeSocket]:
    """The light inside: a shining egg a little smaller than the shell, and its strength."""
    material, nodes = new_material("Core")
    nodes.fill(nodes.skin, {"Base Color": (0, 0, 0, 1), "Emission Color": (*INNER_LIGHT, 1)})
    core = add_egg(material)
    core.scale = (CORE_SIZE,) * 3
    return core, nodes.skin.inputs["Emission Strength"]


def build() -> None:
    whole, broken = shell_material(), shell_material()
    core, core_strength = add_core()
    scene.update(camera=add_camera(), lamp=add_light("Lamp", 1.6), whole=add_egg(whole), pieces=break_shell(broken),
                 core=core, core_strength=core_strength, through=light_through(broken),
                 soft_walls=[Nodes(m).skin.inputs["Subsurface Weight"] for m in (whole, broken)])


def open_up(piece: Piece, t: float) -> None:
    """First a hairline, then a jolt, then a slow drift; the pieces near the break go farthest."""
    since, close = max(0.0, t - OPENS), math.exp(-((piece.away / REACH) ** 2))
    hairline = CRACKS_WIDE * close * soft((t - CRACKS_AT - CRACKS_PACE * piece.away) / CRACKS_SECONDS)
    out = close * (JOLT * (1 - math.exp(-JOLT_PACE * since)) + DRIFT * since ** 1.15)
    piece.move(out, TURN * out * (0.4 + close), hairline)


def pose(t: float) -> None:
    stand(scene["camera"], push(t - FIRST_LIGHT))
    swing, since = soft((t - FIRST_LIGHT) / SWING_SECONDS), t - OPENS
    angle = math.radians(mix(*ANGLE, swing))
    watts = LAMP_WATTS * soft((t - FIRST_LIGHT) / LIGHT_SECONDS) * mix(1, LAMP_LEFT, soft(since / LAMP_DOWN_SECONDS))
    shine(scene["lamp"], (AWAY * math.cos(angle), mix(*BEHIND, swing), AWAY * math.sin(angle)), watts)
    broken, lit = t >= CRACKS_AT, soft(since / FLARE_SECONDS) * mix(FLARE, 1, soft(since / SWELL_SECONDS))
    scene["whole"].hide_render = broken
    scene["core"].hide_render = lit == 0
    for piece in scene["pieces"]:
        piece.show(broken)
        open_up(piece, t)
    scene["core_strength"].default_value = CORE * lit
    scene["through"].default_value = THROUGH_SHELL * lit
    for soft_wall in scene["soft_walls"]:
        soft_wall.default_value = SOFT_WALL * (1 - soft((t - CRACKS_AT) / HARDEN_SECONDS + 1))
