"""A piece of the serpent as a mesh that is laid anew along its line in every frame."""

import math

import bpy
import numpy as np

from film.solid.serpent_path import Tube
from film.solid.serpent_skin import ALONG, AROUND

SIDES = 104
RELIEF = 0.075  # how far the scales stand out, as a part of the body's thickness
FLAT = 0.90  # a resting snake is a little wider than high
MOST_RINGS = 2600

Sleeve = tuple[np.ndarray, np.ndarray]
"""The shape of a tube's last rings: how far each has taken it on (0 to 1), and its thickness all round."""


class TubeMesh:
    """Rings of vertices along a line. Rings that a shorter line leaves over are folded into its last point."""

    def __init__(self, name: str, material: bpy.types.Material, height: np.ndarray, rings: int = MOST_RINGS) -> None:
        self.rings, self.height = rings, height
        self.angle = np.linspace(0, math.tau, SIDES + 1)
        ring, side = np.meshgrid(np.arange(rings - 1), np.arange(SIDES), indexing="ij")
        first = (ring * (SIDES + 1) + side).ravel()
        faces = np.stack([first, first + SIDES + 1, first + SIDES + 2, first + 1], 1)
        self.mesh = bpy.data.meshes.new(name)
        self.mesh.vertices.add(rings * (SIDES + 1))
        self.mesh.loops.add(faces.size)
        self.mesh.polygons.add(len(faces))
        self.mesh.loops.foreach_set("vertex_index", faces.ravel())
        self.mesh.polygons.foreach_set("loop_start", np.arange(0, faces.size, 4))
        self.uv = self.mesh.uv_layers.new(name="skin")
        self.corner = faces.ravel()
        self.mesh.update(calc_edges=True)
        self.mesh.shade_smooth()
        self.mesh.materials.append(material)
        self.thing = bpy.data.objects.new(name, self.mesh)
        bpy.context.collection.objects.link(self.thing)

    def lay(self, tube: Tube, slid: float = 0, sleeve: Sleeve | None = None, from_end: bool = False) -> None:
        """Lays the mesh along the tube, with the skin moved `slid` along it, measured from the tube's start or its end."""
        line, thick, back = (np.pad(np.asarray(part), ((0, self.rings - len(part)), *((0, 0),) * (part.ndim - 1)), "edge")
                             for part in tube)
        count = len(tube[0])
        thick = np.where(np.arange(self.rings) < count, thick, 0)
        ahead = np.gradient(line[:count], axis=0)
        ahead = np.pad(ahead / np.linalg.norm(ahead, axis=1, keepdims=True), ((0, self.rings - count), (0, 0)), "edge")
        side = np.cross(ahead, back)
        side /= np.linalg.norm(side, axis=1, keepdims=True)
        up = np.cross(side, ahead)
        # A scale is as long as it is wide, so the pattern shrinks with the body.
        gone = np.linalg.norm(np.diff(line, axis=0, prepend=line[:1]), axis=1)
        along = np.cumsum(gone / np.maximum(thick, 0.05)) * AROUND / math.tau / ALONG
        along += slid - (along[count - 1] if from_end else 0)
        around = np.broadcast_to(self.angle / math.tau, (self.rings, SIDES + 1))
        u = np.broadcast_to(along[:, None], around.shape)
        rows, columns = self.height.shape
        relief = self.height[(around * rows).astype(int) % rows, (u * columns).astype(int) % columns]
        wide = np.repeat(thick[:, None], SIDES + 1, 1)
        if sleeve:
            share, shape = sleeve
            wide[count - len(share):count] += share[:, None] * (shape - wide[count - len(share):count])
        out = wide * (1 + RELIEF * (relief - 0.5))
        points = line[:, None] + side[:, None] * (np.sin(self.angle) * out)[..., None] \
            + up[:, None] * (np.cos(self.angle) * out * FLAT)[..., None]
        self.mesh.vertices.foreach_set("co", points.astype(np.float32).ravel())
        uv = np.stack([u - math.floor(slid), around], -1).reshape(-1, 2)[self.corner]
        self.uv.data.foreach_set("uv", uv.astype(np.float32).ravel())
        self.mesh.update()
