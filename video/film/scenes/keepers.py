"""Shots 6 to 9: the keepers of time."""

import math

import skia

from ..constants import CIRCLE_R, CIRCLE_X, CIRCLE_Y, WIDTH
from ..stage import SMOOTH, camera, clear, ease, mix, picture, ramp, stars, with_alpha
from .aion_ring import CENTRE, PICTURE, turned_ring
from .aion_wall import SCALE, wall
from .moon import moon, sliver, small_sun
from .moon_board import View, draw_box, draw_top, square_centre
from .motion import Path, along
from .pieces import Move, draw_pieces
from .thoth import thoth
from .torch import RELIEF, flicker, torchlit

LINEAR = skia.SamplingOptions(skia.FilterMode.kLinear)
TURN_SPEED = 6  # degrees a second, clockwise
AION_RADIUS = 0.309  # the ring's radius in parts of the picture's width
AION_NEAR, AION_FAR = 1.24, 1.0  # the ring's size at the start and end, in parts of the shared circle

# The flame's way over the lion-headed god: second, x and y in parts of the picture's width and height.
FLAME_PATH = ((0, 0.60, 0.60), (1.4, 0.50, 0.50), (2.8, 0.42, 0.30), (3.9, 0.47, 0.13), (5.4, 0.49, 0.11),
              (10, 0.53, 0.13))
# The camera's way: second, focus x and y, and its nearness (1 shows the whole width of the picture).
CAMERA_PATH = ((0, 0.53, 0.56, 1.85), (1, 0.525, 0.53, 1.8), (3.7, 0.51, 0.25, 1.7), (5.2, 0.513, 0.212, 1.76),
               (10, 0.54, 0.205, 2.3))

# The game: where the pieces stand (cone, reel, cone, ...) and their moves in the two shots.
FIRST_SQUARES = (3, 5, 6, 10, 9, 12, 14, 17, 21, 23)
FIRST_MOVES = (Move(3, 0.8, 1.2, 11), Move(5, 1.9, 1.2, 13), Move(9, 3.0, 1.4, 25), Move(2, 4.1, 1.3, 8),
               Move(7, 5.2, 1.3, 19))
NEXT_SQUARES = (3, 5, 8, 11, 9, 13, 14, 19, 21, 25)
NEXT_MOVES = (Move(1, 0.5, 1.3, 7), Move(9, 1.9, 1.3, 27), Move(0, 3.2, 1.3, 5), Move(7, 4.5, 1.1, 20),
              Move(4, 5.8, 1.1, 10))
SUNS = 5
FIRST_SLIVER, SLIVER_EVERY, SLIVER_WAY = 0.9, 1.12, 2.1  # seconds: first start, time between, time under way
SLIVER_LENGTH, SLIVER_POINTS, SLIVER_WIDTH = 0.26, 40, 10
EDGE_WAY = ((0, -78), (0.08, -54), (0.16, -30))  # when a sliver passes which angle of the Moon's edge
LOST_LIGHT = 0.024  # of the Moon's width, for each sliver
SUN_X, SUN_STEP, SUN_Y, SUN_RADIUS = 625, 152, 345, 25
THOTH_FOOT, THOTH_TALL = 888, 845  # he stands behind the right end of the board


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
        (CIRCLE_X, CIRCLE_Y), CIRCLE_R * 2.6,
        [0, with_alpha(0, 0.05), with_alpha(0, 0.5), with_alpha(0, 0.9), 0xFF000000], [0, 0.36, 0.55, 0.78, 1])
    canvas.drawPaint(skia.Paint(Shader=lamp))


def lion_head(canvas: skia.Canvas, t: float, seconds: float) -> None:
    """A torch wanders over the stone in the dark: the snake, the wings, and last the lion's face."""
    clear(canvas)
    width, height = picture(RELIEF).width(), picture(RELIEF).height()
    at_x, at_y, zoom = along(CAMERA_PATH, t)
    x, y = along(FLAME_PATH, t)
    canvas.save()
    camera(canvas, at_x * width, at_y * height, zoom * WIDTH / width)
    torchlit(canvas, x * width, y * height, 0.11 * width, 0.19 * width, 3.0 * flicker(t))
    canvas.restore()


def moon_game(canvas: skia.Canvas, t: float, seconds: float) -> None:
    """A full Moon rises over the board while the pieces glide from square to square."""
    clear(canvas)
    stars(canvas, t, 0.55, seed=8)
    way = t / seconds
    moon(canvas, mix(740, 800, way), mix(320, 262, way), 232)
    view = View(mix(1070, 1040, way), mix(640, 625, way), mix(25, 17, way), 33, mix(104, 111, way))
    draw_box(canvas, view)
    draw_top(canvas, view, -2.2, {})
    draw_pieces(canvas, view, FIRST_SQUARES, FIRST_MOVES, t)


def sliver_way(view: View, number: int, moon_x: float, moon_y: float, radius: float) -> Path:
    """Down the Moon's right edge, over the board, and up to the sun's place."""
    touch = -2.6 + number * 1.25
    edge = [(at, moon_x + radius * math.cos(math.radians(a)), moon_y + radius * math.sin(math.radians(a)))
            for at, a in EDGE_WAY]
    return (*edge, (0.42, *view.spot(-3.9, 0.3, 0.5)), (0.66, *view.spot(touch, 0.2, 0)),
            (1, SUN_X + number * SUN_STEP, SUN_Y))


def five_days(canvas: skia.Canvas, t: float, seconds: float) -> None:
    """Thoth plays: five slivers leave the Moon, cross the board and become five small suns."""
    clear(canvas)
    stars(canvas, t, 0.55, seed=8)
    way = t / seconds
    moon_x, moon_y, radius = mix(345, 315, way), 262, 172
    view = View(mix(980, 945, way), 668, mix(17, 11, way), 31, 84)
    ages = [(t - FIRST_SLIVER - i * SLIVER_EVERY) / SLIVER_WAY for i in range(SUNS)]
    moon(canvas, moon_x, moon_y, radius, LOST_LIGHT * sum(ramp(age, 0, 0.35) for age in ages))
    ribbons, lit = [], {}
    for i, age in enumerate(ages):
        if 0 < age < 1 + SLIVER_LENGTH:
            path = sliver_way(view, i, moon_x, moon_y, radius)
            places = [max(0, min(1, age - SLIVER_LENGTH * k / SLIVER_POINTS)) for k in range(SLIVER_POINTS)]
            ribbons.append([(x, y) for x, y in (along(path, u) for u in dict.fromkeys(places))])
    for number in range(1, 31):
        x, y = view.spot(square_centre(number)[0], 0, square_centre(number)[1])
        near = min((math.hypot(x - r[len(r) // 2][0], y - r[len(r) // 2][1]) for r in ribbons), default=math.inf)
        lit[number] = max(0, 1 - near / (view.size * 1.5))
    won = sum(ramp(age, 0.95, 0.4) for age in ages) / SUNS
    thoth(canvas, mix(1452, 1430, way), THOTH_FOOT, THOTH_TALL, ramp(t, 0.2, 1.8), won)
    draw_box(canvas, view)
    draw_top(canvas, view, -4, lit)
    draw_pieces(canvas, view, NEXT_SQUARES, NEXT_MOVES, t)
    for i, age in enumerate(ages):
        small_sun(canvas, SUN_X + i * SUN_STEP, SUN_Y, SUN_RADIUS, ramp(age, 0.93, 0.35), 4 * t + 9 * i)
    for ribbon in ribbons:
        sliver(canvas, ribbon, SLIVER_WIDTH, 1)
