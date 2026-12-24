"""Thoth's seat: a plain block of black stone with a low back, on a slab that holds his feet."""

import bmesh
import bpy

from .board_stuff import basalt

# From the side, in parts of his height: how far behind his toes, how high. The top follows his thighs.
SEAT = ((0.197, 0.03), (0.197, 0.280), (0.205, 0.287), (0.26, 0.300), (0.30, 0.312), (0.34, 0.323), (0.362, 0.336),
        (0.373, 0.355), (0.378, 0.38), (0.383, 0.391), (0.393, 0.395), (0.403, 0.391), (0.408, 0.38), (0.410, 0.03))
SLAB = ((0.012, 0), (0.012, 0.042), (0.424, 0.042), (0.424, 0))
SEAT_WIDE, SLAB_WIDE = 0.205, 0.235
BEVEL = 0.005
Outline = tuple[tuple[float, float], ...]


def face_out(mesh: bpy.types.Mesh) -> None:
    work = bmesh.new()
    work.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(work, faces=work.faces)
    work.to_mesh(mesh)
    work.free()


def block(name: str, outline: Outline, wide: float, stuff: bpy.types.Material) -> bpy.types.Object:
    """The outline drawn out sideways, with softly broken edges; he looks along -x."""
    count = len(outline)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(back, side * wide / 2, up) for side in (-1, 1) for back, up in outline], [],
                     [tuple(range(count)), tuple(reversed(range(count, 2 * count))),
                      *((i, i + count, (i + 1) % count + count, (i + 1) % count) for i in range(count))])
    mesh.materials.append(stuff)
    face_out(mesh)
    made = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(made)
    edge = made.modifiers.new("Edge", "BEVEL")
    edge.width, edge.segments, edge.harden_normals = BEVEL, 4, True
    mesh.shade_smooth()
    return made


def build_seat() -> list[bpy.types.Object]:
    stone = basalt()
    return [block("Seat", SEAT, SEAT_WIDE, stone), block("Slab", SLAB, SLAB_WIDE, stone)]
