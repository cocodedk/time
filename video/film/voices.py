"""The singers and players: a recorded choir played note by note, a recorded ney, and a bowed string made in code."""

from functools import cache

import numpy as np
from scipy import ndimage, signal

from .sound import (
    RATE,
    band,
    cut,
    fade,
    hertz,
    level,
    lift_rumble,
    recording,
    retune,
    samples,
    sustain,
)

Note = tuple[float, float, float]  # start in seconds from the phrase, pitch (MIDI), length in seconds

# Kevin MacLeod, "Night Vigil": the only places where the choir holds one clean note or one clean chord.
UNISONS = {60: (239.6, 246.0), 69: (215.0, 216.9), 72: (213.2, 214.4)}
CHORDS = {
    "F soft": (2.6, 10.6), "Am soft": (11.3, 19.3), "F": (20.4, 28.3), "Am": (265.9, 270.8), "G": (253.0, 259.4),
    "Bb": (260.15, 261.9), "Bb falling": (260.0, 265.4), "homeward": (247.05, 265.45),
}  # fmt: skip
SINGERS = 3  # copies of the choir, each from another moment, so a held note does not pulse

# The ney: held notes in the recording, by the pitch they are nearest to.
NEY_NOTES = {60: (15.02, 15.64), 65: (12.1, 13.85), 69: (9.85, 11.75)}
NEY_HISS = (3300, 4600)  # Hz: a steady hiss in the room of the recording, turned down by half
NEY_SCALE = np.array([57, 58, 60, 62, 64, 65, 67, 69, 70, 72, 74, 76])  # Phrygian on A
TRACK_HOP, TRACK_WINDOW = 480, 3600
NEY_LOW, NEY_HIGH = 190.0, 720.0

STRING_BODY = ((290, 1.0, 90), (520, 1.1, 130), (980, 0.75, 220), (1650, 0.45, 350), (2900, 0.38, 700))  # Hz, strength, width
STRING_PARTIALS, STRING_TOP = 44, 11000
GLIDE = 0.075
BOW_NEVER_BELOW = 0.45  # between two notes of a phrase


def swell(x: np.ndarray, points: tuple[tuple[float, float], ...]) -> np.ndarray:
    """Shapes loudness along straight lines between (second, gain) points."""
    times, gains = zip(*points, strict=True)
    return x * np.interp(np.arange(len(x)) / RATE, times, gains)[:, None].astype(np.float32)


def smooth(x: np.ndarray, seconds: float) -> np.ndarray:
    """Rounds the corners of a curve."""
    return ndimage.uniform_filter1d(ndimage.uniform_filter1d(x, samples(seconds)), samples(seconds))


@cache
def chord(name: str) -> np.ndarray:
    return level(lift_rumble(cut("night-vigil", *CHORDS[name])))


@cache
def unison(midi: float, source: int) -> np.ndarray:
    return level(retune(band(cut("night-vigil", *UNISONS[source]), 150, None), midi - source))


def sing(midi: float, seconds: float, high: bool = False, rise: float = 0.18, fall: float = 0.35) -> np.ndarray:
    """The choir on one note. Low voices come with their own octave; `high` uses the women's line."""
    source = (69 if midi < 71 else 72) if high else 60
    total = np.zeros((samples(seconds + fall), 2), np.float32)
    for i in range(SINGERS):
        voice = sustain(unison(midi + (i - 1) * 0.05, source), seconds + fall, seed=int(midi * 10) + i, grain=1.6, overlap=0.7)
        total += voice[:, :: 1 if i % 2 else -1]
    return fade(total / np.sqrt(SINGERS), rise, fall)


def choir_line(notes: list[Note], high: bool = False) -> np.ndarray:
    """A melody for the choir, each note melting into the next."""
    end = max(start + length for start, _, length in notes) + 1
    out = np.zeros((samples(end), 2), np.float32)
    for start, midi, length in notes:
        voice = sing(midi, length, high)
        out[samples(start) : samples(start) + len(voice)] += voice
    return out


def pitch_track(x: np.ndarray) -> np.ndarray:
    """The pitch of a single instrument every 10 ms (MIDI), by autocorrelation."""
    frames = np.lib.stride_tricks.sliding_window_view(np.pad(x, TRACK_WINDOW // 2), TRACK_WINDOW)[::TRACK_HOP] * np.hanning(TRACK_WINDOW)
    power = np.abs(np.fft.rfft(frames, 2 * TRACK_WINDOW)) ** 2
    lags = np.arange(int(RATE / NEY_HIGH), int(RATE / NEY_LOW))
    match = np.fft.irfft(power)[:, lags] / np.linspace(1, 1.12, len(lags))
    return 69 + 12 * np.log2(RATE / lags[match.argmax(axis=1)] / 440)


def bend(x: np.ndarray, semitones: np.ndarray) -> np.ndarray:
    """Changes pitch from moment to moment, like a hand on the tape."""
    curve = np.interp(np.arange(len(x)) / TRACK_HOP, np.arange(len(semitones)), semitones)
    clock = np.concatenate([[0], np.cumsum(2 ** (-curve / 12))])
    wanted = np.interp(np.arange(int(clock[-1])), clock, np.arange(len(clock)))
    return ndimage.map_coordinates(x, [wanted], order=3, mode="nearest")


@cache
def ney_recording() -> np.ndarray:
    """The ney in one channel, with less hiss from its room."""
    x = recording("ney").mean(axis=1)
    return x - 0.5 * signal.sosfiltfilt(signal.butter(1, NEY_HISS, "bandpass", fs=RATE, output="sos"), x)


@cache
def ney_tone(source: int) -> np.ndarray:
    """One held note of the recorded ney, made perfectly even in pitch."""
    start, end = NEY_NOTES[source]
    x = ney_recording()[samples(start) : samples(end)]
    track = ndimage.gaussian_filter1d(np.clip(ndimage.median_filter(pitch_track(x), 9), source - 1, source + 1), 3)
    even = bend(x, source - track)
    loud = np.sqrt(ndimage.uniform_filter1d(even**2, samples(0.25)))
    return even / (loud + 0.2 * loud.max())


def ney_note(midi: float, seconds: float, seed: int) -> np.ndarray:
    """A ney note of any length: whole waves of the recording are repeated, then breath and vibrato are laid on."""
    source = min(NEY_NOTES, key=lambda s: abs(s - midi))
    tone, wave = ney_tone(source), RATE / hertz(source)
    need, join = samples(seconds * 2 ** ((midi - source) / 12)) + RATE // 5, samples(0.07)
    rng, out = np.random.default_rng(seed), tone[samples(0.02) :].copy()
    ramp = np.linspace(0, 1, join)
    while len(out) < need:
        back = round(rng.integers(int(0.3 * len(tone) / wave), int(0.75 * len(tone) / wave)) * wave)
        tail = tone[len(tone) - join - back :]
        out[-join:] = out[-join:] * (1 - ramp) + tail[:join] * ramp
        out = np.concatenate([out, tail[join:]])
    t = np.arange(len(out) // TRACK_HOP + 2) * TRACK_HOP / RATE
    vibrato = 0.22 * np.clip((t - 0.7) / 1.2, 0, 1) * np.sin(2 * np.pi * 4.7 * t + rng.uniform(0, 6))
    return bend(out, midi - source - 0.5 * np.exp(-t / 0.045) + vibrato)[: samples(seconds)]


def ney_line(notes: list[Note]) -> np.ndarray:
    """A melody for the ney, one breath for each note."""
    out = np.zeros(samples(max(start + length for start, _, length in notes) + 1), np.float32)
    for i, (start, midi, length) in enumerate(notes):
        note = ney_note(midi, length + 0.06, i)
        t = np.arange(len(note)) / RATE
        breath = np.clip(t / 0.07, 0, 1) * np.clip((length + 0.06 - t) / (0.5 if length > 2.5 else 0.08), 0, 1)
        note = note * breath * (0.75 + 0.35 * np.sin(np.pi * np.clip(t / length, 0, 1) ** 0.7))
        out[samples(start) : samples(start) + len(note)] += note.astype(np.float32)
    return level(np.repeat(out[:, None], 2, axis=1))


def ney_call(start: float, end: float) -> np.ndarray:
    """A phrase exactly as the ney player played it, with each note drawn onto the scale of the film."""
    x = ney_recording()[samples(start) : samples(end)]
    track = ndimage.median_filter(pitch_track(x), 15)
    wanted = NEY_SCALE[np.abs(track[:, None] - NEY_SCALE).argmin(axis=1)]
    shift = ndimage.gaussian_filter1d(ndimage.median_filter(wanted - track, 15), 4)
    return fade(level(np.repeat(bend(x, shift)[:, None], 2, axis=1)), 0.03, 0.15).astype(np.float32)


def bowed(notes: list[Note], seed: int = 1, tired: float = 0, bright: float = 1) -> np.ndarray:
    """A kamancheh-like string: many overtones through a small wooden body, bow noise, late vibrato, sliding fingers."""
    seconds = max(start + length for start, _, length in notes)
    n, rng = samples(seconds + 0.5), np.random.default_rng(seed)
    t = np.arange(n) / RATE
    pitch, bow = np.full(n, float(notes[0][1])), np.zeros(n)
    for start, midi, length in notes:
        a, b, own = samples(start), samples(start + length), t - start
        pitch[a:] = midi
        shape = np.clip(own / 0.16, 0, 1) * np.clip((start + length - t) / 0.13, 0, 1) * (0.72 + 0.28 * np.sin(np.pi * np.clip(own / length, 0, 1)))
        bow[a:b] = np.maximum(bow[a:b], shape[a:b])
        late = np.clip((own - 0.35) / 0.8, 0, 1) * (own < length)
        pitch += late * (0.16 + 0.08 * tired) * np.sin(2 * np.pi * (5.3 - 0.9 * tired) * own) - tired * 0.25 * np.exp(-np.clip(own, 0, None) / 0.12) * (own > 0)
    phrase = slice(samples(notes[0][0] + 0.16), samples(seconds - 0.13))
    bow[phrase] = np.maximum(bow[phrase], BOW_NEVER_BELOW)
    drift = ndimage.gaussian_filter1d(rng.standard_normal(n // TRACK_HOP + 2), 25)
    pitch = smooth(pitch, GLIDE) + np.interp(t, np.arange(len(drift)) * TRACK_HOP / RATE, drift / drift.std() * 0.04)
    freq = np.asarray(hertz(pitch))
    turn = 2 * np.pi * np.cumsum(freq) / RATE
    slow, slow_t = freq[::TRACK_HOP], t[::TRACK_HOP]
    wave, step, tone = np.ones(n, np.complex64), np.exp(1j * turn).astype(np.complex64), np.zeros(n)
    for k in range(1, STRING_PARTIALS + 1):
        f = slow * k
        body = 0.12 + sum(g / (1 + ((f - c) / w) ** 2) for c, g, w in STRING_BODY)
        wave *= step
        tone += (wave * np.exp(1j * rng.uniform(0, 6))).imag * np.interp(t, slow_t, body / k ** (1.15 - 0.2 * bright) * (f < STRING_TOP))
    rasp = signal.sosfilt(signal.butter(2, (900, 5200), "bandpass", fs=RATE, output="sos"), rng.standard_normal(n))
    tone += rasp * (0.5 + 0.5 * np.sin(turn)) * (0.06 + 0.06 * tired) * tone.std() / rasp.std()
    out = np.repeat((tone * smooth(bow, 0.04))[:, None], 2, axis=1)
    return level(out.astype(np.float32))
