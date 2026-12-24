#!/bin/sh
# Builds the film from nothing: sh build.sh, or sh build.sh fa for Persian.
# Makes makers-of-time.mp4 and subtitles.srt in video/build/en or fa, and video/build/credits.txt.
# With recordings in video/voice/en or fa (02.m4a to 19.m4a, one for each shot with words) it is narrated.
# Needs ffmpeg, and Blender 5 for the solid scenes: hours of drawing, and 8 GB for the fire.
set -e
cd "$(dirname "$0")"
export FILM_LANGUAGE="${1:-en}"
[ -d .venv ] || { uv venv .venv --python 3.12; uv pip install --python .venv/bin/python -r requirements.txt; }
.venv/bin/python -m film.fetch
.venv/bin/python -m film.solids && .venv/bin/python -m film.render &
picture=$!
.venv/bin/python -m film.music
[ ! -d "voice/$FILM_LANGUAGE" ] || .venv/bin/python -m film.narrate
wait "$picture"
.venv/bin/python -m film.assemble
