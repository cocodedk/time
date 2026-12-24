"""Shot 1: the egg comes out of the dark in the light of one lamp that travels slowly round behind it."""

import math

from film.solid.egg_shell import add_egg, shell_material
from film.solid.egg_stage import add_camera, add_light, shine, stand
from film.solid.egg_view import push, soft

SECONDS = 6
LAMP_FROM, LAMP_TO = 38, 122  # degrees around the egg, seen from the front: 0 is right, 90 above
LAMP_AWAY, LAMP_BEHIND = 9.0, 5.0
WATTS = 2600

lamp = camera = None


def build() -> None:
    global lamp, camera
    camera = add_camera()
    add_egg(shell_material())
    lamp = add_light("Lamp", 1.6)


def pose(t: float) -> None:
    stand(camera, push(t))
    angle = math.radians(LAMP_FROM + (LAMP_TO - LAMP_FROM) * soft(t / SECONDS * 0.9 + 0.05))
    place = (LAMP_AWAY * math.cos(angle), LAMP_BEHIND - 0.3 * t, LAMP_AWAY * math.sin(angle))
    shine(lamp, place, WATTS * soft(t / 3))
