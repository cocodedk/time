"""Shot 20: the egg of the beginning, whole again. The same lamp finds it, travels on and goes out."""

from film.solid.egg import build, light_up
from film.solid.egg_view import soft

__all__ = ["SECONDS", "build", "pose"]

SECONDS = 10
GOES_OUT, OUT_SECONDS = 6.8, 2.8


def pose(t: float) -> None:
    light_up(t, SECONDS, 1 - soft((t - GOES_OUT) / OUT_SECONDS))
