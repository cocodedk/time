"""Builds the film's music: python -m film.music writes build/soundtrack.wav."""

import numpy as np
import soundfile as sf
from scipy import ndimage, signal

from .constants import SOUNDTRACK
from .score import (
    BREAK,
    END,
    VOICES_LOUDNESS,
    Mix,
    again,
    before_anything,
    devourers,
    keepers,
    old_man,
    peak,
)
from .sound import RATE, TOTAL, band, in_hall, samples

VOICES_WET, STROKES_WET, RHYTHM_WET = 0.42, 0.40, 0.16
RHYTHM_HALL = 0.45  # the fast drums ring in a smaller room, or they would drown each other
MASTER_GAIN = 0.7
AIR_FROM, AIR = 1500, 0.5  # Hz and share: a little more edge, so small speakers carry the drums and the voices
CEILING = 10 ** (-1.4 / 20)  # highest peak, measured between the samples
LOOK_AHEAD = 0.02  # seconds the limiter needs to turn down and up again
CUT_OFF = 0.09  # how fast everything dies when the lightning strikes
LAST_FADE = 2.5
LOWEST = 35  # Hz


def ring(mix: Mix) -> np.ndarray:
    """All tracks of one mix, each in its room."""
    times, decibels = zip(*VOICES_LOUDNESS, strict=True)
    loudness = 10 ** (np.interp(np.arange(TOTAL) / RATE, times, decibels).astype(np.float32) / 20)
    return in_hall(mix.voices * loudness[:, None], VOICES_WET) + in_hall(mix.strokes, STROKES_WET) + in_hall(mix.rhythm, RHYTHM_WET, RHYTHM_HALL, 0.01)


def limit(x: np.ndarray) -> np.ndarray:
    """Turns down only the moments that would go over the ceiling, looking a little ahead."""
    between = np.abs(signal.resample_poly(x, 4, 1, axis=0)).max(axis=1)[: 4 * len(x)].reshape(-1, 4).max(axis=1)
    width = samples(LOOK_AHEAD)
    need = np.minimum(1, CEILING / np.maximum(between, 1e-9))
    held = ndimage.minimum_filter1d(need, 2 * width + 1)
    return x * ndimage.uniform_filter1d(held, width)[:, None]


def main() -> None:
    first, second = Mix(), Mix()
    for chapter in (before_anything, keepers, devourers, peak):
        chapter(first)
    for chapter in (old_man, again):
        chapter(second)
    t = np.arange(TOTAL) / RATE
    whole = ring(first) * np.exp(-np.clip(t - BREAK, 0, None) / CUT_OFF)[:, None] + ring(second)
    whole = band(whole, LOWEST, None, 4)
    whole = limit((whole + AIR * band(whole, AIR_FROM, None, 1)) * MASTER_GAIN)
    whole *= np.clip((END - t) / LAST_FADE, 0, 1)[:, None] ** 2
    sf.write(SOUNDTRACK, whole, RATE, subtype="PCM_24")


if __name__ == "__main__":
    main()
