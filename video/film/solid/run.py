"""Runs inside Blender: builds one solid scene and renders its frames on the graphics chip.

blender -b --python film/solid/run.py -- <scene> <first frame> <last frame> <step>
The scene is a module in film/solid/ with SECONDS, build() and pose(t). Frames go to build/solid/<scene>/.
"""

import importlib
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from film.constants import FPS, HEIGHT, SOLID, WIDTH  # noqa: E402

SAMPLES = 48


def prepare() -> bpy.types.Scene:
    """An empty black world, EEVEE with ray tracing, and see-through where there is nothing."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = SAMPLES
    scene.eevee.use_raytracing = True
    scene.render.resolution_x, scene.render.resolution_y = WIDTH, HEIGHT
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.image_settings.compression = 15
    scene.view_settings.view_transform = "AgX"
    scene.world = bpy.data.worlds.new("Night")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0, 0, 0, 1)
    return scene


def main() -> None:
    name, first, last, step = sys.argv[sys.argv.index("--") + 1:]
    scene, module = prepare(), importlib.import_module(f"film.solid.{name}")
    module.build()
    for frame in range(int(first), int(last) + 1, int(step)):
        module.pose(frame / FPS)
        scene.render.filepath = str(SOLID / name / f"{frame:04d}.png")
        bpy.ops.render.render(write_still=True)


main()
