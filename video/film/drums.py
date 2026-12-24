"""Frame drums, daf, bell and struck metal, every stroke starting exactly at its first sample."""

from functools import cache

import numpy as np
from scipy import ndimage

from .sound import EDGE, RATE, band, cut, fade, hertz, peak, recording, retune, samples

HOME = 33  # A1: both big drums are tuned down to it
DRUM_PITCH = {"drum-1": 35.96, "drum-2": 35.15}
BOOM_TOP, BOOM_LESS = 80, 0.6  # Hz and share: the deepest part is turned down, a phone cannot play it anyway
SKIN, SLAP = 0.8, 0.5  # the middle of the drum, and the hand on it (a daf stroke)
BELL_PITCH = 83.6
# Single strokes in the daf recording, chosen because nothing else sounds right after them.
DAF_LOW = (39.389, 42.667, 29.381, 37.965, 10.363, 26.021)
DAF_HIGH = (36.667, 19.973, 24.837, 9.051, 17.595, 15.917)
DAF_TUNE = -2.5
# Overtones of the metal: how many times the lowest one, strength, seconds to fade. Bent a little off the scale of the film, not against it.
METAL = ((1.0, 1.0, 2.6), (1.494, 0.8, 2.1), (2.008, 0.55, 1.9), (2.68, 0.6, 1.4), (3.57, 0.35, 1.1), (4.78, 0.4, 0.8), (6.02, 0.28, 0.5), (8.05, 0.2, 0.3))


def from_attack(x: np.ndarray) -> np.ndarray:
    """Cuts away everything before the moment the stroke grows fastest."""
    loud = ndimage.uniform_filter1d(np.abs(x).max(axis=1), samples(0.004))
    growth = loud[samples(0.004) :] - loud[: -samples(0.004)]
    return fade(x[int(growth.argmax()) :], 0.001, 0.05)


@cache
def frame_drum(name: str) -> np.ndarray:
    """A recorded frame drum tuned down to the home note, with its skin kept bright enough for small speakers."""
    whole = recording(name)
    deep = from_attack(retune(whole, HOME - DRUM_PITCH[name]))
    skin = from_attack(band(whole, 160, 5000))
    out = peak(deep)
    out[: len(skin)] += SKIN * peak(skin)[: len(out)]
    slap = band(daf(False, 1), 700, None)
    out[: len(slap)] += SLAP * peak(slap)
    out = np.tanh(1.7 * peak(out))
    return peak(out - BOOM_LESS * band(out, None, BOOM_TOP, 1))


@cache
def god_stroke() -> np.ndarray:
    """The huge stroke when a god appears: both drums side by side over a falling low note."""
    n = samples(4)
    t = np.arange(n) / RATE
    fall = hertz(HOME) * (1 + 0.7 * np.exp(-t / 0.035))
    sub = np.sin(2 * np.pi * np.cumsum(fall) / RATE) * np.exp(-t / 0.55) * np.clip(t / 0.004, 0, 1)
    out = np.repeat(0.5 * sub[:, None], 2, axis=1).astype(np.float32)
    for name, pan in (("drum-1", (1.0, 0.7)), ("drum-2", (0.7, 1.0))):
        drum = frame_drum(name)[:n]
        out[: len(drum)] += drum * np.array(pan, np.float32) * 0.7
    return peak(fade(out, EDGE / 6, 0.5))


@cache
def daf(low: bool, which: int) -> np.ndarray:
    """One stroke of the recorded daf, on the skin's middle (low) or its edge with the rings."""
    starts = DAF_LOW if low else DAF_HIGH
    at = starts[which % len(starts)]
    stroke = from_attack(cut("daf", at - 0.012, at + (0.3 if low else 0.22)))
    return peak(fade(band(retune(stroke, DAF_TUNE if low else 0), 45, None), 0.0015, 0.09))


@cache
def bell(midi: float) -> np.ndarray:
    """The temple bell, tuned to a note."""
    return peak(from_attack(band(retune(cut("bell", 0.05, 6), midi - BELL_PITCH), hertz(midi) * 0.6, None, 4)))


@cache
def struck_metal(midi: float) -> np.ndarray:
    """A heavy bar of metal: overtones that do not line up, and a short scrape at the start."""
    t = np.arange(samples(5)) / RATE
    rng, out = np.random.default_rng(3), np.zeros((len(t), 2))
    for ratio, gain, fall in METAL:
        for side in (0, 1):
            out[:, side] += gain * np.sin(2 * np.pi * hertz(midi) * ratio * (1 + 0.0012 * side) * t + rng.uniform(0, 6)) * np.exp(-t / fall)
    out += band(rng.standard_normal(out.shape), 2500, 9000) * (0.9 * np.exp(-t / 0.018))[:, None]
    return peak(fade(out.astype(np.float32), 0.001, 0.3))
