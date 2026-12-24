"""Shots 2 and 3: the winged serpent lies in the dark round the egg, tightens slowly, raises its three heads into the light, and
at the title sinks into the dark."""

import bpy

from film.solid.egg_shell import add_egg, shell_material
from film.solid.egg_stage import add_camera, add_light, shine, stand
from film.solid.egg_view import draw_back, mix, rise, soft
from film.solid.serpent_heads import HEADS, add_head, sleeve, standing
from film.solid.serpent_path import body, neck, slid
from film.solid.serpent_skin import fray, skin_material, strip
from film.solid.serpent_tube import TubeMesh
from film.solid.serpent_wings import add_wings, beat

SECONDS = 13
COOL = (0.88, 0.93, 1.0)
# The lamps: size, watts, the second each begins to come up, and how long that takes. The key is the one that we notice.
KEY, FILL, RIM, EDGE = (2.0, 2500, -0.6, 4), (4.0, 210, 1.0, 5), (3.0, 1300, 0.8, 4), (3.0, 420, 1.5, 4)
# The heads have lamps of their own: a key that travels round from behind them to where the other one stands, and a cool rim.
HEAD_KEY, HEAD_FILL, HEAD_RIM = (1.6, 3000, 2.3, 2.6), (4.0, 380, 3.0, 3), (2.0, 4200, 2.4, 2.4)
HEAD_KEY_FROM, HEAD_KEY_TO, HEAD_KEY_SECONDS = (-12.0, 5.0, 7.0), (-9.8, -6.4, 6.6), 3.4
HEADS_AT = (0, 0.5, 4.4)
NECK_RINGS = 260
DARK_AT, DARK_SECONDS = 11.2, 1.6

scene: dict = {}


def lit_by(lamps: dict[str, bpy.types.Object], things: list[bpy.types.Object]) -> None:
    """The lamps shine on these things alone."""
    group = bpy.data.collections.new("Lit")
    for thing in things:
        group.objects.link(thing)
    for each in lamps.values():
        each.light_linking.receiver_collection = group


def build() -> None:
    height, grey, scales = strip()
    neck_skin = skin_material(height, grey)
    fray(neck_skin, scales)
    lamps = {"key": add_light("Key", KEY[0]), "fill": add_light("Fill", FILL[0], COOL),
             "rim": add_light("Rim", RIM[0], COOL), "edge": add_light("Edge", EDGE[0], COOL)}
    head_lamps = {"head_key": add_light("Head key", HEAD_KEY[0]), "head_fill": add_light("Head fill", HEAD_FILL[0], COOL),
                  "head_rim": add_light("Head rim", HEAD_RIM[0], COOL)}
    heads = {name: add_head(name) for name in HEADS}
    necks = {name: TubeMesh(name, neck_skin, height, NECK_RINGS) for name in HEADS}
    egg, wings = add_egg(shell_material()), add_wings()
    coils = TubeMesh("Body", skin_material(height, grey), height)
    lit_by(lamps, [egg, coils.thing, *wings.values()])
    lit_by(head_lamps, [*heads.values(), *(tube.thing for tube in necks.values())])
    scene.update(lamps, **head_lamps, camera=add_camera(), body=coils, wings=wings, heads=heads, necks=necks,
                 sleeves={name: sleeve(name, head) for name, head in heads.items()})


def watts(lamp: tuple[float, float, float, float], t: float) -> float:
    """How bright a lamp is at second t."""
    _, full, begin, rises = lamp
    return full * soft((t - begin) / rises) * (1 - soft((t - DARK_AT) / DARK_SECONDS))


def pose(t: float) -> None:
    stand(scene["camera"], draw_back(t))
    scene["camera"].location.z += rise(t)
    scene["body"].lay(body(t), slid(t) / 6)
    for name, head in scene["heads"].items():
        head.matrix_world = standing(name, t)
        scene["necks"][name].lay(neck(name, head.matrix_world, HEADS[name].top), sleeve=scene["sleeves"][name], from_end=True)
    beat(scene["wings"], t)
    shine(scene["key"], (-8.6 + 0.12 * t, -7.8, 4.9), watts(KEY, t))
    shine(scene["fill"], (9.5, -7.0, 2.0), watts(FILL, t), (4, 0, 0.5))
    shine(scene["rim"], (8.0, 5.0, 4.5), watts(RIM, t))
    shine(scene["edge"], (-8.5, 5.5, -1.5), watts(EDGE, t))
    way = soft((t - HEAD_KEY[2]) / HEAD_KEY_SECONDS)
    x, y, z = (mix(a, b, way) for a, b in zip(HEAD_KEY_FROM, HEAD_KEY_TO, strict=True))
    shine(scene["head_key"], (x + 0.12 * t, y, z), watts(HEAD_KEY, t), HEADS_AT)
    shine(scene["head_fill"], (7.0, -9.0, 3.0), watts(HEAD_FILL, t), HEADS_AT)
    shine(scene["head_rim"], (9.0, 7.0, 8.0), watts(HEAD_RIM, t), HEADS_AT)
