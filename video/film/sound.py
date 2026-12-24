"""Tools for sound: loading, tuning, stretching and placing recordings, and the stone hall they ring in."""

from functools import cache

import numpy as np
import soundfile as sf
from scipy import ndimage, signal

from .constants import ASSETS, FILM_SECONDS

RATE = 48000
TOTAL = RATE * FILM_SECONDS
A4_MIDI, A4_HZ = 69, 440.0
EDGE = 0.006  # seconds of fade on every cut, so that no edit clicks
RUMBLE_TOP = 420  # Hz: below this the drum roll is lifted off the recorded choir
HALL_BANDS = ((90, 300, 4.2, 1.0), (300, 1200, 3.8, 1.0), (1200, 4000, 2.6, 0.8), (4000, 11000, 1.3, 0.55))  # low, high, seconds to fall 60 dB, level


def samples(seconds: float) -> int:
    return round(seconds * RATE)


def hertz(midi: float) -> float:
    return A4_HZ * 2 ** ((midi - A4_MIDI) / 12)


def blank() -> np.ndarray:
    """An empty stereo track as long as the film."""
    return np.zeros((TOTAL, 2), np.float32)


@cache
def recording(name: str) -> np.ndarray:
    """A whole asset in stereo at the film's rate."""
    data, rate = sf.read(ASSETS / f"{name}.mp3", always_2d=True, dtype="float32")
    if data.shape[1] == 1:
        data = np.repeat(data, 2, axis=1)
    return data if rate == RATE else signal.resample_poly(data, RATE, rate).astype(np.float32)


def cut(name: str, start: float, end: float) -> np.ndarray:
    return recording(name)[samples(start) : samples(end)]


def fade(x: np.ndarray, rise: float = EDGE, fall: float = EDGE) -> np.ndarray:
    """Smooth sine-shaped fades at both ends."""
    x = x.copy()
    a, b = min(samples(rise), len(x)), min(samples(fall), len(x))
    x[:a] *= np.sin(np.linspace(0, np.pi / 2, a))[:, None]
    x[len(x) - b :] *= np.cos(np.linspace(0, np.pi / 2, b))[:, None]
    return x


def retune(x: np.ndarray, semitones: float) -> np.ndarray:
    """Plays a recording faster or slower, like a tape: pitch and length change together."""
    return signal.resample(x, round(len(x) / 2 ** (semitones / 12))).astype(np.float32)


def band(x: np.ndarray, low: float | None, high: float | None, order: int = 2) -> np.ndarray:
    """Keeps the sound between two frequencies; None leaves that side open."""
    if low:
        x = signal.sosfilt(signal.butter(order, low, "highpass", fs=RATE, output="sos"), x, axis=0)
    if high:
        x = signal.sosfilt(signal.butter(order, high, "lowpass", fs=RATE, output="sos"), x, axis=0)
    return x.astype(np.float32)


def level(x: np.ndarray, target: float = 0.1) -> np.ndarray:
    """Brings a sound to a known strength (root mean square)."""
    return x * (target / np.sqrt(np.mean(x**2)))


def peak(x: np.ndarray) -> np.ndarray:
    return x / np.abs(x).max()


def put(track: np.ndarray, x: np.ndarray, time: float, gain: float = 1, pan: float = 0) -> None:
    """Adds a sound to a track. Pan runs from -1 (left) to 1 (right)."""
    at = samples(time)
    x = x[: max(0, len(track) - at)]
    angle = (pan + 1) * np.pi / 4
    track[at : at + len(x)] += x * np.array([np.cos(angle), np.sin(angle)], np.float32) * np.float32(gain * np.sqrt(2))


def sustain(x: np.ndarray, seconds: float, seed: int, grain: float = 2.2, overlap: float = 0.8) -> np.ndarray:
    """Holds a chorus for as long as needed by melting random moments of it into each other."""
    if len(x) >= samples(seconds):
        return x[: samples(seconds)]
    rng = np.random.default_rng(seed)
    grain = min(grain, len(x) / RATE)
    overlap = min(overlap, grain * 0.4)
    out = np.zeros((samples(seconds + grain), 2), np.float32)
    for at in np.arange(0, seconds, grain - overlap):
        start = rng.integers(0, len(x) - samples(grain) + 1)
        piece = fade(x[start : start + samples(grain)], EDGE if at == 0 else overlap, overlap)
        out[samples(at) : samples(at) + len(piece)] += piece
    return out[: samples(seconds)]


def lift_rumble(x: np.ndarray) -> np.ndarray:
    """Takes the drum roll out from under a recorded choir: keeps what holds a pitch, drops what is spread out."""
    freq, _, spec = signal.stft(x, RATE, nperseg=16384, noverlap=12288, axis=0)
    low = freq < RUMBLE_TOP
    size = np.abs(spec[low])
    held = ndimage.median_filter(size, (1, 1, 15))
    spread = ndimage.median_filter(size, (25, 1, 1))
    spec[low] *= held**2 / (held**2 + (1.6 * spread) ** 2 + 1e-12)
    return signal.istft(spec, RATE, nperseg=16384, noverlap=12288, time_axis=-1, freq_axis=0)[1][..., : len(x)].T.astype(np.float32).reshape(-1, 2)


@cache
def hall(scale: float = 1.0) -> np.ndarray:
    """The echo of a large stone hall: a few early walls, then a tail whose high tones die first."""
    rng = np.random.default_rng(7)
    n = samples(6 * scale)
    t = np.arange(n) / RATE
    tail = np.zeros((n, 2), np.float32)
    for low, high, fall, gain in HALL_BANDS:
        noise = band(rng.standard_normal((n, 2)), low, high)
        tail += level(noise) * gain * (10 ** (-3 * t / (fall * scale)))[:, None]
    tail *= np.clip(t / 0.06, 0, 1)[:, None]
    for delay, gain in ((0.019, 1.6), (0.031, 1.3), (0.043, 1.1), (0.061, 0.9), (0.083, 0.7)):
        for side in (0, 1):
            tail[samples(delay * scale * (1 + 0.13 * side)), side] += gain
    return tail / np.sqrt(np.sum(tail**2, axis=0))


def in_hall(x: np.ndarray, wet: float, scale: float = 1.0, wait: float = 0.03) -> np.ndarray:
    """A sound and its echo in the hall; the echo starts after `wait` seconds."""
    echo = signal.oaconvolve(band(x, 90, None), hall(scale), axes=0)[: len(x)]
    out = x.copy()
    out[samples(wait) :] += wet * echo[: len(x) - samples(wait)].astype(np.float32)
    return out
