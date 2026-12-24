"""The pieces of the game, turned on a lathe: ivory cones against reels of blue faience."""

import math
import random
from itertools import pairwise

import bpy

from .board_moves import Move, place
from .board_stuff import faience, ivory

# Half width and height up the piece, in squares; the shape is turned around its axis.
CONE = ((0, 0), (0.28, 0), (0.315, 0.03), (0.315, 0.08), (0.275, 0.11), (0.262, 0.125), (0.268, 0.15), (0.235, 0.26),
        (0.19, 0.44), (0.145, 0.62), (0.115, 0.735), (0.108, 0.755), (0.135, 0.775), (0.135, 0.80), (0.10, 0.82),
        (0.135, 0.855), (0.158, 0.91), (0.15, 0.975), (0.10, 1.025), (0, 1.04))
REEL = ((0, 0), (0.28, 0), (0.305, 0.025), (0.305, 0.075), (0.28, 0.10), (0.21, 0.14), (0.172, 0.20), (0.165, 0.25),
        (0.185, 0.262), (0.185, 0.30), (0.165, 0.312), (0.172, 0.37), (0.21, 0.43), (0.28, 0.47), (0.31, 0.50),
        (0.31, 0.55), (0.285, 0.575), (0.24, 0.578), (0.20, 0.56), (0, 0.55))
STEPS = 72  # around the axis
UNEVEN = 0.035  # how far a piece may stand from the middle of its square
Profile = tuple[tuple[float, float], ...]


def rounded(profile: Profile) -> Profile:
    """Cuts every corner twice, so that no edge is sharp."""
    for _ in range(2):
        cut = [profile[0]]
        for (r, h), (next_r, next_h) in pairwise(profile):
            cut += [(r * near + next_r * (1 - near), h * near + next_h * (1 - near)) for near in (0.75, 0.25)]
        profile = (*cut, profile[-1])
    return profile


def turned(name: str, profile: Profile, stuff: bpy.types.Material) -> bpy.types.Mesh:
    """The mesh that the profile makes when it goes round."""
    levels = rounded(profile)[1:-1]
    spots = [(r * math.cos(math.tau * i / STEPS), r * math.sin(math.tau * i / STEPS), h)
             for r, h in levels for i in range(STEPS)]
    faces = [(k * STEPS + i, k * STEPS + (i + 1) % STEPS, (k + 1) * STEPS + (i + 1) % STEPS, (k + 1) * STEPS + i)
             for k in range(len(levels) - 1) for i in range(STEPS)]
    top = (len(levels) - 1) * STEPS
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(spots, [], [*faces, tuple(range(top, top + STEPS))])
    mesh.shade_smooth()
    mesh.materials.append(stuff)
    return mesh


class Pieces:
    """All pieces of one shot. Even places in `squares` are cones, odd ones reels."""

    def __init__(self, squares: tuple[int, ...], moves: tuple[Move, ...]) -> None:
        self.squares, self.moves = squares, moves
        meshes = turned("Cone", CONE, ivory()), turned("Reel", REEL, faience())
        rng = random.Random(len(squares))
        self.made, self.faults = [], []
        for i in range(len(squares)):
            piece = bpy.data.objects.new("Piece", meshes[i % 2])
            bpy.context.collection.objects.link(piece)
            piece.rotation_euler.z, piece.scale.z = rng.uniform(0, math.tau), rng.uniform(0.96, 1.04)
            self.made.append(piece)
            self.faults.append((rng.uniform(-UNEVEN, UNEVEN), rng.uniform(-UNEVEN, UNEVEN)))

    def pose(self, t: float) -> None:
        for i, (piece, fault) in enumerate(zip(self.made, self.faults, strict=True)):
            x, y, lift = place(i, self.squares[i], self.moves, t)
            piece.location = (x + fault[0], y + fault[1], lift)
