#!/bin/sh
# Builds the film from nothing: video/build/makers-of-time.mp4 and video/build/credits.txt
# Needs ffmpeg, and Blender 5 for the solid scenes: about two hours of drawing and 8 GB for the fire the first time.
set -e
cd "$(dirname "$0")"
[ -d .venv ] || { uv venv .venv --python 3.12; uv pip install --python .venv/bin/python -r requirements.txt; }
.venv/bin/python -m film.fetch
.venv/bin/python -m film.solids && .venv/bin/python -m film.render &
picture=$!
.venv/bin/python -m film.music
wait "$picture"
.venv/bin/python -m film.assemble
