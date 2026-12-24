"""The body of the horse of stars: its outline, how it gallops, and the star dust that gives it round, lit flesh."""

import math
from functools import cache
from typing import NamedTuple

import cv2
import numpy as np
from scipy.sparse import diags
from scipy.sparse.linalg import spsolve

from .ink import Points, smooth

AREA = (560, 1000)
BODY: Points = (
    (262, 226), (290, 202), (330, 190), (375, 196), (430, 211), (490, 211), (535, 196), (572, 176), (610, 144), (652, 102),
    (696, 66), (736, 46), (744, 18), (756, 46), (770, 64), (796, 104), (824, 146), (835, 166), (831, 182), (819, 188),
    (810, 197), (794, 193), (778, 180), (756, 176), (734, 170), (716, 176), (703, 204), (695, 240), (683, 272),
    (640, 310), (600, 331), (550, 343), (490, 343), (430, 332), (380, 340), (320, 330), (282, 290))
NEAR_FORE: Points = (
    (676, 256), (704, 269), (736, 279), (772, 285), (800, 289), (816, 299), (850, 319), (880, 334), (893, 343), (906, 353),
    (931, 373), (930, 379), (902, 377), (896, 368), (884, 358), (867, 353), (857, 343), (836, 331), (806, 317), (790, 315),
    (740, 322), (690, 336), (640, 328), (622, 300))
FAR_FORE: Points = (
    (664, 300), (704, 336), (730, 364), (739, 380), (732, 392), (716, 398), (690, 408), (664, 419), (652, 428), (645, 439),
    (639, 462), (633, 463), (613, 446), (618, 440), (630, 430), (637, 416), (648, 405), (676, 395), (700, 385), (704, 376),
    (676, 352), (640, 334), (612, 316))
NEAR_HIND: Points = (
    (420, 312), (398, 342), (352, 360), (306, 367), (268, 381), (244, 395), (222, 411), (196, 433), (171, 453), (158, 465),
    (148, 477), (130, 501), (124, 501), (109, 479), (115, 475), (130, 463), (138, 447), (150, 438), (180, 413), (206, 387),
    (217, 361), (228, 352), (246, 350), (268, 336), (278, 306), (269, 270), (284, 240))
FAR_HIND: Points = (
    (330, 356), (290, 353), (250, 349), (218, 351), (190, 363), (158, 379), (135, 389), (122, 397), (103, 415), (97, 415),
    (80, 394), (86, 389), (106, 382), (115, 369), (128, 362), (156, 349), (186, 331), (199, 312), (212, 304), (232, 308),
    (262, 304), (290, 300))
# The far ear stands behind the near one, closed along the line of the forehead.
FAR_EAR: Points = ((756, 46), (763, 32), (773, 23), (777, 38), (776, 53), (770, 64))
# The furrows between the muscles, seen as soft shadows.
FURROWS: tuple[Points, ...] = (
    ((734, 168), (756, 156), (764, 130), (752, 100)), ((816, 176), (806, 178), (798, 184)),
    ((690, 92), (672, 134), (640, 176), (622, 214)), ((572, 182), (596, 218), (628, 246), (664, 262)),
    ((572, 188), (570, 230), (590, 276), (622, 304)), ((640, 268), (672, 284), (726, 296), (786, 302)),
    ((330, 196), (352, 226), (356, 268), (330, 306)), ((390, 312), (400, 280), (420, 250), (450, 228)),
    ((276, 252), (310, 270), (336, 300), (330, 336)), ((560, 330), (520, 322), (470, 322), (430, 318)),
)
FURROW_DEEP, FURROW_WIDE = 7, 7
# Star dust: how many specks to one square of the outline's grid, and how much thicker it lies along the edges.
DUST, EDGE_DUST, EDGE_WIDE = 0.34, 1.1, 3
GALLOP, HEAVE, ROCK = 2.4, 6, 1.4
MIDDLE = (500, 280)


class Joint(NamedTuple):
    """Everything from `at` towards `to` swings around `at`: over how many units it gives, how many degrees, and when."""

    at: tuple[int, int]
    to: tuple[int, int]
    soft: float
    swing: float
    phase: float


class Part(NamedTuple):
    """A piece of the horse, with its joints from the far end inwards."""

    outline: Points
    joints: tuple[Joint, ...]


TRUNK_JOINTS = (Joint((640, 240), (735, 110), 130, 2.6, 0.6),)
FAR_PARTS = (
    Part(FAR_HIND, (Joint((203, 346), (115, 395), 44, 10, 1.3), Joint((290, 326), (215, 336), 80, 7, 0.4))),
    Part(FAR_FORE, (Joint((724, 384), (650, 420), 40, 15, 2.6), Joint((672, 326), (728, 380), 60, 9, 3.4))),
    Part(FAR_EAR, TRUNK_JOINTS),
)
NEAR_PARTS = (
    Part(BODY, TRUNK_JOINTS),
    Part(NEAR_HIND, (Joint((232, 384), (150, 455), 50, 10, 0.7), Joint((345, 300), (250, 370), 110, 7, 0))),
    Part(NEAR_FORE, (Joint((814, 306), (900, 352), 40, 11, 2.2), Joint((668, 290), (814, 305), 80, 7, 3.0))),
)


def turned(points: np.ndarray, at: tuple[int, int], degrees: np.ndarray | float) -> np.ndarray:
    """The points swung around `at`."""
    angle = np.radians(degrees)
    x, y = points[:, 0] - at[0], points[:, 1] - at[1]
    return np.stack([at[0] + x * np.cos(angle) - y * np.sin(angle), at[1] + x * np.sin(angle) + y * np.cos(angle)], 1)


def running(points: np.ndarray, joints: tuple[Joint, ...], t: float) -> np.ndarray:
    """Where points of one part are at time `t` of the slow gallop."""
    for at, to, soft, swing, phase in joints:
        toward = np.subtract(to, at) / math.dist(to, at)
        bend = np.clip((points - at) @ toward / soft + 0.5, 0, 1)
        points = turned(points, at, bend * bend * (3 - 2 * bend) * swing * math.sin(GALLOP * t + phase))
    points = turned(points, MIDDLE, ROCK * math.sin(GALLOP * t + 1.2))
    return points + (0, HEAVE * math.sin(GALLOP * t))


class Flesh(NamedTuple):
    """Points on the horse: where they are, how far they stand out towards us, which way they face, and their part."""

    spots: np.ndarray
    height: np.ndarray
    facing: np.ndarray
    part: np.ndarray


def rounded(inside: np.ndarray) -> np.ndarray:
    """A height for each place inside a flat shape, as if it were blown up: a long limb becomes a round one."""
    rows, columns = np.nonzero(inside)
    index = np.full(inside.shape, -1)
    index[rows, columns] = np.arange(len(rows))
    beside = [np.where(index[:, 1:] >= 0, index[:, 1:], -1)[rows, np.minimum(columns, inside.shape[1] - 2)],
              index[np.minimum(rows + 1, inside.shape[0] - 1), columns]]
    size = len(rows)
    matrix = diags([4.0], shape=(size, size), format="lil")
    for other in beside:
        here = np.nonzero(other >= 0)[0]
        matrix[here, other[here]] = matrix[other[here], here] = -1
    height = np.zeros(inside.shape, np.float32)
    height[rows, columns] = np.sqrt(2 * np.maximum(spsolve(matrix.tocsc(), np.ones(size)), 0))
    return height


@cache
def relief(parts: tuple[Part, ...]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """For each place of the grid: how high the flesh stands, how deep inside the outline it is, and which part it is."""
    owner = np.full(AREA, 255, np.uint8)
    for i, part in enumerate(parts):
        cv2.fillPoly(owner, [smooth(part.outline, closed=True).astype(np.int32)], i)
    inside = (owner < 255).astype(np.uint8)
    half = cv2.resize(inside, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_NEAREST)
    height = 2 * cv2.resize(rounded(half), AREA[::-1], interpolation=cv2.INTER_CUBIC)
    lines = np.full(AREA, 255, np.uint8)
    cv2.polylines(lines, [smooth(line).astype(np.int32) for line in FURROWS], False, 0)
    away = cv2.distanceTransform(lines, cv2.DIST_L2, 5)
    height -= FURROW_DEEP * np.exp(-(away / FURROW_WIDE) ** 2) * np.minimum(height / 20, 1)
    return cv2.GaussianBlur(height, (0, 0), 2.5), cv2.distanceTransform(inside, cv2.DIST_L2, 5), owner


def flesh(parts: tuple[Part, ...], spots: np.ndarray) -> Flesh:
    """What the horse is like at each of the spots."""
    height, _, owner = relief(parts)
    rows, columns = np.clip(spots[:, 1].astype(int), 0, AREA[0] - 1), np.clip(spots[:, 0].astype(int), 0, AREA[1] - 1)
    down, right = np.gradient(height)
    facing = np.stack([-right[rows, columns], -down[rows, columns], np.ones(len(spots))], 1)
    return Flesh(spots, height[rows, columns], facing / np.linalg.norm(facing, axis=1, keepdims=True), owner[rows, columns])


@cache
def dust(parts: tuple[Part, ...], seed: int) -> Flesh:
    """Specks of star dust all over these parts, thicker along the edges."""
    deep, rng = relief(parts)[1], np.random.default_rng(seed)
    rows, columns = np.nonzero(rng.random(AREA) < np.where(deep > 0, DUST + EDGE_DUST * np.exp(-deep / EDGE_WIDE), 0))
    return flesh(parts, np.stack([columns, rows], 1) + rng.uniform(0, 1, (len(rows), 2)))


def moved(points: Flesh, parts: tuple[Part, ...], t: float) -> np.ndarray:
    """Where all these points are at time `t`."""
    places = points.spots.copy()
    for i, part in enumerate(parts):
        mine = points.part == i
        places[mine] = running(places[mine], part.joints, t)
    return places
