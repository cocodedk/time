"""Shots 2 and 3: the winged serpent lies in the dark round the egg, tightens slowly, and at the title sinks into the dark."""

from film.solid.egg_shell import add_egg, shell_material
from film.solid.egg_stage import add_camera, add_light, shine, stand
from film.solid.egg_view import NECK_TIPS, draw_back, mix, soft
from film.solid.serpent_path import body, neck, slid
from film.solid.serpent_skin import skin_material, strip, veil
from film.solid.serpent_tube import TubeMesh
from film.solid.serpent_wings import add_wings, beat

SECONDS = 13
COOL = (0.88, 0.93, 1.0)
# The lamps: size, watts, the second each begins to come up, and how long that takes. The key is the one that we notice.
KEY, FILL, RIM, EDGE = (2.0, 2500, -0.6, 4), (4.0, 210, 1.0, 5), (3.0, 1300, 0.8, 4), (3.0, 420, 1.5, 4)
NECK_RINGS = 260
# The necks stay dark above a height until their heads are there; the dark lifts from the first height to the second.
VEIL, VEIL_AT, VEIL_SECONDS = (1.9, 3.95), 2.6, 3.0
DARK_AT, DARK_SECONDS = 11.2, 1.6

scene: dict = {}


def build() -> None:
    height, grey = strip()
    neck_skin = skin_material(height, grey)
    necks = {name: TubeMesh(name, neck_skin, height, NECK_RINGS) for name in NECK_TIPS}
    scene.update(camera=add_camera(), egg=add_egg(shell_material()), body=TubeMesh("Body", skin_material(height, grey), height),
                 necks=necks, veil=veil(neck_skin), wings=add_wings(), key=add_light("Key", KEY[0]),
                 fill=add_light("Fill", FILL[0], COOL), rim=add_light("Rim", RIM[0], COOL),
                 edge=add_light("Edge", EDGE[0], COOL))


def watts(lamp: tuple[float, float, float, float], t: float) -> float:
    """How bright a lamp is at second t."""
    _, full, begin, rise = lamp
    return full * soft((t - begin) / rise) * (1 - soft((t - DARK_AT) / DARK_SECONDS))


def pose(t: float) -> None:
    stand(scene["camera"], draw_back(t))
    scene["body"].lay(body(t), slid(t) / 6)
    for name, tube in scene["necks"].items():
        tube.lay(neck(name, t), 0.02 * t)
    beat(scene["wings"], t)
    scene["veil"].default_value = mix(*VEIL, soft((t - VEIL_AT) / VEIL_SECONDS))
    shine(scene["key"], (-8.6 + 0.12 * t, -7.8, 4.9), watts(KEY, t))
    shine(scene["fill"], (9.5, -7.0, 2.0), watts(FILL, t), (4, 0, 0.5))
    shine(scene["rim"], (8.0, 5.0, 4.5), watts(RIM, t))
    shine(scene["edge"], (-8.5, 5.5, -1.5), watts(EDGE, t))
