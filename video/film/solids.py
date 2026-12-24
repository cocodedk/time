"""Has Blender render the solid scenes, and hands their frames to the drawn ones.

python -m film.solids                   every scene, all frames
python -m film.solids egg --stills 6    six evenly spaced frames of one scene, for looking at
"""

import argparse
import ast
import math
import shutil
import subprocess
from functools import lru_cache
from pathlib import Path

import skia

from .constants import FPS, SOLID

SCENES = Path(__file__).parent / "solid"
HELPERS = {"__init__", "run"}


def seconds(scene: str) -> float:
    """SECONDS as the scene's file states it, read without importing Blender's own modules."""
    for node in ast.parse((SCENES / f"{scene}.py").read_text(encoding="utf-8")).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "SECONDS":
            return float(ast.literal_eval(node.value))
    raise ValueError(f"{scene} has no SECONDS")


def names() -> list[str]:
    """The scene modules: those that state SECONDS."""
    return [p.stem for p in sorted(SCENES.glob("*.py")) if p.stem not in HELPERS and "\nSECONDS = " in p.read_text()]


def last_frame(scene: str) -> int:
    return round(seconds(scene) * FPS) - 1


@lru_cache(maxsize=2)
def load(path: str) -> skia.Image:
    return skia.Image.open(path)


def solid(canvas: skia.Canvas, scene: str, t: float, alpha: float = 1) -> None:
    """Draws the solid scene's frame at t over what is on the canvas. Between stills it takes the nearest one before."""
    frame = max(0, min(round(t * FPS), last_frame(scene)))
    path = SOLID / scene / f"{frame:04d}.png"
    if not path.exists():
        path = max((p for p in path.parent.glob("*.png") if p.stem <= path.stem), default=path)
    canvas.drawImage(load(str(path)), 0, 0, skia.SamplingOptions(), skia.Paint(Alphaf=alpha))


def render(scene: str, stills: int | None) -> None:
    """Old frames go first, so that a scene is never half old and half new."""
    shutil.rmtree(SOLID / scene, ignore_errors=True)
    (SOLID / scene).mkdir(parents=True)
    last = last_frame(scene)
    step = math.ceil((last + 1) / stills) if stills else 1
    subprocess.run(["blender", "-b", "--python-exit-code", "1", "--python", str(SCENES / "run.py"), "--", scene, "0",
                    str(last), str(step)], check=True, stdout=subprocess.DEVNULL)
    print(SOLID / scene)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("scenes", nargs="*")
    parser.add_argument("--stills", type=int)
    args = parser.parse_args()
    for scene in args.scenes or names():
        render(scene, args.stills)


if __name__ == "__main__":
    main()
