"""Draws every shot and joins them into one silent film.

python -m film.render                 all shots
python -m film.render --shots 6 7     only these clips
python -m film.render --stills 6 7    six frames of each on one sheet, for looking at
"""

import argparse
import importlib
import os
import subprocess
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache

import cv2
import numpy as np
import skia

from .constants import (
    CLIPS,
    FADE_SECONDS,
    FPS,
    HEIGHT,
    SILENT_FILM,
    STILLS,
    VOICE,
    WIDTH,
)
from .shots import Shot, load_shots
from .stage import caption, clamp

STILLS_PER_SHOT = 6
SHEET_COLUMNS = 3
QUALITY = "18"
GRAIN_FRAMES, GRAIN_STRENGTH = 8, 0.9
WORKERS = max(1, (os.cpu_count() or 2) * 3 // 4)


def draw_frame(surface: skia.Surface, shot: Shot, t: float) -> None:
    """One frame: the scene, its words (only the name when a voice says the rest), and a fade from and to black where the shot asks for one."""
    module, name = shot.scene.split(".")
    canvas = surface.getCanvas()
    canvas.save()
    getattr(importlib.import_module(f"film.scenes.{module}"), name)(canvas, t, shot.seconds)
    canvas.restore()
    caption(canvas, shot.name if VOICE.is_dir() else shot.text, t, shot.words_gone)
    since = t if shot.fade_in else FADE_SECONDS
    left = shot.seconds - t if shot.fade_out else FADE_SECONDS
    dark = 1 - clamp(min(since, left) / FADE_SECONDS)
    if dark > 0:
        canvas.drawPaint(skia.Paint(Color4f=skia.Color4f(0, 0, 0, dark)))


def new_surface(width: int = WIDTH, height: int = HEIGHT) -> skia.Surface:
    return skia.Surface.MakeRaster(skia.ImageInfo.Make(width, height, skia.kRGBA_8888_ColorType,
                                                       skia.kPremul_AlphaType))


@lru_cache(maxsize=1)
def grain() -> list[np.ndarray]:
    """Fine film grain. It also hides the steps in very dark, soft light."""
    rng = np.random.default_rng(7)
    noise = [rng.normal(0, GRAIN_STRENGTH, (HEIGHT, WIDTH, 1)).round().astype(np.int16) for _ in range(GRAIN_FRAMES)]
    return [np.repeat(n, 4, axis=2) for n in noise]


def render_clip(shot: Shot) -> str:
    out = CLIPS / f"{shot.id:02d}.mp4"
    encoder = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{WIDTH}x{HEIGHT}",
         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", QUALITY, "-threads", "2",
         "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
    pipe, surface = encoder.stdin, new_surface()
    assert pipe is not None
    for frame in range(round(shot.seconds * FPS)):
        draw_frame(surface, shot, frame / FPS)
        pixels = surface.toarray(colorType=skia.kRGBA_8888_ColorType)
        pipe.write(cv2.add(pixels, grain()[frame % GRAIN_FRAMES], dtype=cv2.CV_8U).tobytes())
    pipe.close()
    if encoder.wait() != 0:
        raise RuntimeError(f"ffmpeg failed on shot {shot.id}")
    return str(out)


def render_stills(shot: Shot) -> str:
    """A sheet of evenly spaced frames, half size, left to right and top to bottom."""
    rows = STILLS_PER_SHOT // SHEET_COLUMNS
    w, h = WIDTH // 2, HEIGHT // 2
    sheet, surface = new_surface(w * SHEET_COLUMNS, h * rows), new_surface()
    for i in range(STILLS_PER_SHOT):
        draw_frame(surface, shot, shot.seconds * (i + 0.5) / STILLS_PER_SHOT)
        x, y = i % SHEET_COLUMNS * w, i // SHEET_COLUMNS * h
        sheet.getCanvas().drawImageRect(surface.makeImageSnapshot(), skia.Rect.MakeXYWH(x, y, w, h),
                                        skia.SamplingOptions(skia.FilterMode.kLinear))
    out = STILLS / f"{shot.id:02d}.png"
    sheet.makeImageSnapshot().save(str(out), skia.kPNG)
    return str(out)


def join() -> None:
    parts = CLIPS / "list.txt"
    parts.write_text("".join(f"file '{CLIPS / f'{s.id:02d}.mp4'}'\n" for s in load_shots()), encoding="utf-8")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(parts), "-c", "copy",
                    str(SILENT_FILM)], check=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--shots", type=int, nargs="+")
    parser.add_argument("--stills", type=int, nargs="+")
    args = parser.parse_args()
    CLIPS.mkdir(parents=True, exist_ok=True)
    STILLS.mkdir(parents=True, exist_ok=True)
    wanted = args.stills or args.shots
    shots = [s for s in load_shots() if not wanted or s.id in wanted]
    with ProcessPoolExecutor(WORKERS) as pool:
        for path in pool.map(render_stills if args.stills else render_clip, sorted(shots, key=lambda s: -s.seconds)):
            print(path)
    if not wanted:
        join()


if __name__ == "__main__":
    main()
