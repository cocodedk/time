"""The pieces of the game, turned on a lathe: worn alabaster cones against reels of blue faience."""

import math
import random
from itertools import pairwise

import bpy
from mathutils import Vector

from .board_moves import Move, place
from .board_stuff import alabaster, faience

# Half width and height up the piece, in squares; the shape is turned around its axis.
CONE = ((0, 0), (0.27, 0), (0.305, 0.03), (0.305, 0.075), (0.283, 0.16), (0.255, 0.26), (0.224, 0.37), (0.192, 0.48),
        (0.162, 0.58), (0.135, 0.67), (0.114, 0.74), (0.103, 0.785), (0.112, 0.815), (0.150, 0.845), (0.172, 0.895),
        (0.166, 0.95), (0.128, 0.995), (0.06, 1.015), (0, 1.02))
REEL = ((0, 0), (0.28, 0), (0.305, 0.025), (0.305, 0.075), (0.28, 0.10), (0.21, 0.14), (0.172, 0.20), (0.165, 0.25),
        (0.185, 0.262), (0.185, 0.30), (0.165, 0.312), (0.172, 0.37), (0.21, 0.43), (0.28, 0.47), (0.31, 0.50),
        (0.31, 0.55), (0.285, 0.575), (0.24, 0.578), (0.20, 0.56), (0, 0.55))
STEPS = 144  # around the axis
UNEVEN = 0.035  # how far a piece may stand from the middle of its square
CHIPS = ((7, 0.055, 0.303), (3, 0.90, 0.170))  # how many flakes are gone from foot and knob: height, half width there
SEED = 5
DEEP = (0.008, 0.030)  # how much a flake took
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


def chipped(mesh: bpy.types.Mesh, rng: random.Random) -> bpy.types.Mesh:
    """Breaks small flat flakes off the edges, so that no two cones are alike."""
    for count, height, half in CHIPS:
        for _ in range(count):
            turn, tilt = rng.uniform(0, math.tau), rng.uniform(-0.9, 0.9)
            out = Vector((math.cos(turn) * math.cos(tilt), math.sin(turn) * math.cos(tilt), math.sin(tilt)))
            middle = Vector((0, 0, height))
            near = [v for v in mesh.vertices if abs(v.co.z - height) < half / 2]
            cut = max(out.dot(v.co - middle) for v in near) - rng.uniform(*DEEP)
            for v in near:
                v.co -= out * max(0, out.dot(v.co - middle) - cut)
    return mesh


class Pieces:
    """All pieces of one shot. Even places in `squares` are cones, odd ones reels."""

    def __init__(self, squares: tuple[int, ...], moves: tuple[Move, ...]) -> None:
        self.squares, self.moves = squares, moves
        white, reel = alabaster(), turned("Reel", REEL, faience())
        rng, wear = random.Random(len(squares)), random.Random(SEED)
        self.made, self.faults = [], []
        for i in range(len(squares)):
            piece = bpy.data.objects.new("Piece", reel if i % 2 else chipped(turned("Cone", CONE, white), wear))
            bpy.context.collection.objects.link(piece)
            piece.rotation_euler.z, piece.scale.z = rng.uniform(0, math.tau), rng.uniform(0.96, 1.04)
            self.made.append(piece)
            self.faults.append((rng.uniform(-UNEVEN, UNEVEN), rng.uniform(-UNEVEN, UNEVEN)))

    def pose(self, t: float) -> None:
        for i, (piece, fault) in enumerate(zip(self.made, self.faults, strict=True)):
            x, y, lift = place(i, self.squares[i], self.moves, t)
            piece.location = (x + fault[0], y + fault[1], lift)
