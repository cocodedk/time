"""Shots 6 to 9: the keepers of time."""

import skia

from ..constants import CIRCLE_R, CIRCLE_X, CIRCLE_Y, WIDTH
from ..solid.moon_way import (
    ages,
    born,
    days_moon,
    days_view,
    game_moon,
    slivers,
    sun_place,
)
from ..solids import solid
from ..stage import SMOOTH, camera, clear, ease, mix, picture, stars, with_alpha
from .aion_ring import CENTRE, PICTURE, turned_ring
from .aion_wall import SCALE, wall
from .moon import moon_halo, sliver_halo, small_sun
from .motion import along
from .torch import RELIEF, lit_relief

LINEAR = skia.SamplingOptions(skia.FilterMode.kLinear)
TURN_SPEED = 6  # degrees a second, clockwise
AION_RADIUS = 0.309  # the ring's radius in parts of the picture's width
AION_NEAR, AION_FAR = 1.24, 1.0  # the ring's size at the start and end, in parts of the shared circle
LAMP_X, LAMP_REACH, LAMP_WIDE = 985, 860, 1.35  # the white light on the mosaic, wider than it is high
LAMP_FALL = ((0, 0), (0.35, 0.07), (0.52, 0.28), (0.7, 0.62), (0.86, 0.9), (1, 1))  # how far out, how dark

# The lamp's way over the lion-headed god: second, x and y in parts of the picture's width and height.
LAMP_PATH = ((0, 0.60, 0.60), (1.4, 0.50, 0.50), (2.8, 0.42, 0.30), (3.9, 0.455, 0.14), (5.4, 0.465, 0.085),
             (10, 0.61, 0.065))
LAMP_HEIGHT = 0.08  # in front of the stone, in parts of the width: low, so that the carving throws light and dark
# The camera's way: second, focus x and y, and its nearness (1 shows the whole width of the picture).
CAMERA_PATH = ((0, 0.53, 0.56, 1.85), (1, 0.525, 0.53, 1.8), (3.7, 0.51, 0.25, 1.7), (5.2, 0.513, 0.212, 1.76),
               (10, 0.54, 0.205, 2.3))

SKY = 0.7  # how bright the stars over the game are


def aion(canvas: skia.Canvas, t: float, seconds: float) -> None:
    """The zodiac turns around Aion while he stands still; the camera draws back until the ring is the film's circle."""
    clear(canvas)
    width, height = picture(PICTURE).width(), picture(PICTURE).height()
    zoom = mix(AION_NEAR, AION_FAR, ease(t / seconds)) * CIRCLE_R / (AION_RADIUS * width)
    image, side, above = wall()
    ring, left, top = turned_ring(TURN_SPEED * t)
    canvas.save()
    camera(canvas, CENTRE[0] * width, CENTRE[1] * height, zoom, CIRCLE_X, CIRCLE_Y)
    canvas.save()
    canvas.translate(-side, -above)
    canvas.scale(1 / SCALE, 1 / SCALE)
    canvas.drawImage(image, 0, 0, LINEAR)
    canvas.restore()
    canvas.drawImage(ring, left, top, SMOOTH)
    canvas.restore()
    lamp = skia.GradientShader.MakeRadial(
        (0, 0), LAMP_REACH, [with_alpha(0, dark) for _, dark in LAMP_FALL], [at for at, _ in LAMP_FALL])
    canvas.translate(LAMP_X, CIRCLE_Y)
    canvas.scale(LAMP_WIDE, 1)
    canvas.drawPaint(skia.Paint(Shader=lamp))


def lion_head(canvas: skia.Canvas, t: float, seconds: float) -> None:
    """A white light wanders over the stone in the dark: the snake, the wings, and last the lion's face."""
    clear(canvas)
    width, height = picture(RELIEF).width(), picture(RELIEF).height()
    at_x, at_y, zoom = along(CAMERA_PATH, t)
    x, y = along(LAMP_PATH, t)
    canvas.save()
    camera(canvas, at_x * width, at_y * height, zoom * WIDTH / width)
    lit_relief(canvas, x * width, y * height, LAMP_HEIGHT * width, 0.19 * width, 2.9)
    canvas.restore()


def moon_game(canvas: skia.Canvas, t: float, seconds: float) -> None:
    """The Moon rises over the board while the pieces glide from square to square."""
    clear(canvas)
    stars(canvas, t, SKY, seed=8)
    moon_halo(canvas, *game_moon(t, seconds))
    solid(canvas, "board_game", t)


def five_days(canvas: skia.Canvas, t: float, seconds: float) -> None:
    """Thoth plays: five slivers leave the Moon, cross the board and become five small suns."""
    clear(canvas)
    stars(canvas, t, SKY, seed=8)
    moon = days_moon(t, seconds)
    moon_halo(canvas, *moon)
    solid(canvas, "board_days", t)
    for points in slivers(days_view(t, seconds), t, moon).values():
        sliver_halo(canvas, points)
    for i, age in enumerate(ages(t)):
        small_sun(canvas, *sun_place(i), born(age), 4 * t + 9 * i)
