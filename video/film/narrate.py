"""Lays the recorded voice over the music: python -m film.narrate writes narrated.wav for the chosen language."""

import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import ndimage

from .constants import CAPTION_IN, NARRATED, OUT, SOUNDTRACK, VOICE
from .music import limit
from .shots import Shot, load_shots
from .sound import RATE, TOTAL, samples

# Cuts the silence at both ends, takes away rumble, and brings every recording to the same loudness.
TRIM = "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05"
CLEAN = f"highpass=f=80,{TRIM},areverse,{TRIM},areverse,loudnorm=I=-17:TP=-2:LRA=7"
UNDER_VOICE = 10 ** (-10 / 20)  # how far the music goes down while someone speaks
AROUND = 0.35  # seconds the music stays down before and after the words
GLIDE = 0.5  # seconds it takes to go down or come back
BREATH = 0.3  # seconds a recording must end before its shot does


def recording(shot: Shot) -> Path:
    found = sorted(VOICE.glob(f"{shot.id:02d}.*"))
    if len(found) != 1:
        raise SystemExit(f"{VOICE} needs one recording for shot {shot.id}, named {shot.id:02d}, and has {len(found)}")
    return found[0]


def spoken(shot: Shot) -> np.ndarray:
    """The cleaned recording of one shot."""
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(recording(shot)), "-af", CLEAN, "-ac", "1",
                          "-ar", str(RATE), "-f", "f32le", "-"], check=True, stdout=subprocess.PIPE).stdout
    words = np.frombuffer(raw, np.float32)
    room = shot.seconds - CAPTION_IN - BREATH
    if len(words) > samples(room):
        raise SystemExit(f"shot {shot.id}: the recording is {len(words) / RATE:.1f} s and has room for {room:.1f} s")
    return words


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    music, _ = sf.read(SOUNDTRACK, dtype="float32")
    voice, speaking = np.zeros(TOTAL, np.float32), np.zeros(TOTAL, np.float32)
    for shot in load_shots():
        if shot.text:
            words, start = spoken(shot), samples(shot.start + CAPTION_IN)
            voice[start:start + len(words)] = words
            speaking[max(0, start - samples(AROUND + GLIDE / 2)):start + len(words) + samples(AROUND + GLIDE / 2)] = 1
    down = ndimage.uniform_filter1d(speaking, samples(GLIDE))
    mixed = music * (1 - (1 - UNDER_VOICE) * down)[:, None] + voice[:, None]
    sf.write(NARRATED, limit(mixed), RATE, subtype="PCM_24")


if __name__ == "__main__":
    main()
