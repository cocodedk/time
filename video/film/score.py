"""What is played when. Home note A, sixty beats a minute, one melody in the old Phrygian mode."""

from dataclasses import dataclass, field

import numpy as np

from .drums import bell, daf, frame_drum, god_stroke, struck_metal
from .scenes.kronos import BETWEEN, FIRST_SWALLOWED
from .scenes.last_question import SECOND_AT
from .scenes.years import YEARS
from .shots import load_shots
from .sound import band, blank, cut, fade, level, put, retune, samples, sustain
from .voices import Note, bowed, choir_line, chord, ney_call, ney_line, sing, swell

START = {shot.id: shot.start for shot in load_shots()}
END = START[21] + load_shots()[-1].seconds
GOD_LATE = 0.4  # a god's stroke falls this long after the cut; the beat of chapters 1 to 3 follows it
BREAK = START[16] - 0.7  # Thor's lightning
EGG_OPENS = START[20] - 2  # shot 19: the crack is wide and the light pours out

RISE: list[Note] = [(0, 69, 2), (2, 72, 1), (3, 70, 1), (4, 69, 4)]
FALL: list[Note] = [(0, 76, 2), (2, 74, 1), (3, 72, 1), (4, 70, 2), (6, 69, 2)]
CLIMB: list[Note] = [(0, 72, 2), (2, 74, 1), (3, 76, 1), (4, 74, 4)]
CRY: list[Note] = [(0, 76, 2), (2, 72, 1), (3, 74, 1), (4, 77, 4)]  # ends on the note that wants to fall: it never does
LAST_CHORD = ((45, 0.8), (52, 0.8), (57, 0.9), (61, 0.7), (64, 0.8))
LAST_CHORD_HIGH = ((69, 0.7), (73, 0.75), (76, 0.7))

# How loud the singers and players are through the film: second, decibels.
VOICES_LOUDNESS = ((0, -3), (START[3], -5), (START[6], -6), (START[10], -8), (START[12] - 1, -6.5), (START[12], -6.5), (BREAK, -5.5), (START[16], -5),
                   (START[18], -5), (EGG_OPENS - 1, -3), (EGG_OPENS, -5))  # fmt: skip

STEADY = (1.0, 0.5, 0.8, 0.55, 0.95, 0.5, 0.8, 0.7)  # two strokes a beat over four beats
CHOIR_MURK_TUNE = -1.07  # brings the stretched voice's B flat down to A


@dataclass
class Mix:
    """Three tracks that ring differently in the hall."""

    voices: np.ndarray = field(default_factory=blank)
    strokes: np.ndarray = field(default_factory=blank)
    rhythm: np.ndarray = field(default_factory=blank)


def move(notes: list[Note], later: float = 0, higher: float = 0) -> list[Note]:
    return [(start + later, midi + higher, length) for start, midi, length in notes]


def hold(mix: Mix, name: str, at: float, seconds: float, gain: float, melt: float = 0.5) -> None:
    """A recorded chord, melting into its neighbours."""
    x = sustain(chord(name), seconds + melt, seed=int(at))
    put(mix.voices, fade(x, melt, melt), at - melt / 2, gain)


def murk(seconds: float, low: float, high: float) -> np.ndarray:
    """The one stretched voice, as dark breath under the choir."""
    x = band(retune(cut("choir", 32, 60), CHOIR_MURK_TUNE), low, high)
    return level(sustain(x, seconds, seed=4, grain=9, overlap=3))


def daf_beat(mix: Mix, at: float, gain: float, count: int, busy: bool) -> None:
    """One second of daf: a deep stroke, its answer, and small ones in between."""
    put(mix.rhythm, daf(True, count), at, gain, -0.25)
    put(mix.rhythm, daf(False, count), at + 0.5, 0.55 * gain, 0.3)
    small = ((0.25, 0.25), (0.75, 0.4), (0.875, 0.2)) if busy else ((0.75, 0.25),)
    for later, soft in small if busy or count % 2 else ():
        put(mix.rhythm, daf(False, count + 3), at + later, soft * gain, 0.5)


def before_anything(mix: Mix) -> None:
    """Chapter 1: one low note out of silence, a stroke for each god, and the first wide chord at the title."""
    end = START[6] + 4
    put(mix.voices, swell(murk(end, 70, 1100), ((0, 0), (5, 0.5), (17, 0.9), (33, 0.7), (end, 0))), 0, 0.55)
    drone = bowed([(0, 33, end - 1)], seed=5, bright=0) + bowed([(0, 45, end - 1)], seed=6, bright=0)
    put(mix.voices, swell(band(drone, None, 900), ((0, 0), (8, 0.6), (17, 1), (end - 4, 0.8), (end - 1, 0))), 0.5, 0.35)
    put(mix.voices, sing(45, START[3] + 1, rise=7, fall=3), 1, 0.55)
    put(mix.voices, sing(52, START[3] - START[2] + 1, rise=5, fall=2), START[2], 0.4)
    put(mix.voices, sing(57, 7, rise=5, fall=1), START[3] - 6, 0.4)
    title = START[3] + GOD_LATE
    hold(mix, "F", title, START[4] - START[3], 0.95, melt=0.3)
    put(mix.voices, sing(72, 5, high=True, rise=0.6, fall=1.5), title, 0.35)
    hold(mix, "Am soft", START[4] + GOD_LATE, 10, 0.75)
    for i, midi in enumerate((81, 88, 84, 93)):
        put(mix.strokes, bell(midi), START[4] + GOD_LATE + 2 * i, 0.07, (-0.6, 0.5, -0.2, 0.7)[i])
    twins = START[5] + GOD_LATE
    hold(mix, "Bb falling", twins, 5, 0.75)
    hold(mix, "Am soft", twins + 5, 7, 0.65, melt=1)
    for shot in (2, 3, 4, 5):
        put(mix.strokes, god_stroke(), START[shot] + GOD_LATE, 1.0)
    put(mix.strokes, struck_metal(45), title, 0.12)


def keepers(mix: Mix) -> None:
    """Chapter 2: the ney brings the melody, alone, over soft choir and murmuring daf."""
    first, second = START[6] + GOD_LATE + 2, START[9] + GOD_LATE
    put(mix.voices, ney_line(RISE + move(FALL, 8)), first, 0.85, -0.1)
    put(mix.voices, ney_call(17.0, 22.75), START[8] + GOD_LATE - 1.2, 0.8, -0.1)
    put(mix.voices, ney_line(move(RISE, higher=-12)), second, 0.95, -0.1)
    hold(mix, "F soft", first, 8, 0.42, melt=1.5)
    hold(mix, "Am soft", first + 8, second - first - 8, 0.38, melt=1.5)
    hold(mix, "F soft", second, 8, 0.42, melt=1.5)
    beats = int(START[10] - START[6]) - 4
    for i in range(beats):
        daf_beat(mix, START[6] + GOD_LATE + 4 + i, 0.16 + 0.14 * i / beats, i, busy=False)
    for shot in (6, 7, 8, 9):
        put(mix.strokes, god_stroke(), START[shot] + GOD_LATE, 0.95)


def devourers(mix: Mix) -> None:
    """Chapter 3: one heavy beat a second, the choir an octave down, metal for every year swallowed."""
    begin, peak_at = START[10] + GOD_LATE, START[12]
    dark = peak_at - START[10]
    beats = int(dark)
    beat = (peak_at - begin) / beats  # a touch under a second, so that the next chapter begins on the beat
    for i, root in enumerate((33, 31, 34, 33)):
        at, seconds = begin + 5 * beat * i, 5 * beat
        for midi, gain in ((root + 12, 0.8), (root + 19, 0.6), (root + 24, 0.35 + 0.15 * i)):
            put(mix.voices, sing(midi, seconds, rise=0.5, fall=0.6), at, gain * (0.8 + 0.12 * i))
        put(mix.voices, bowed([(0, root, seconds), (0.01, root, seconds)], seed=i, bright=0.5), at, 0.4)
    put(mix.voices, swell(murk(dark + 1.5, 90, 1500), ((0, 0), (3, 0.6), (dark, 1), (dark + 1.5, 0))), START[10], 0.5)
    for i in range(beats):
        at, strong = begin + i * beat, 0.27 + 0.013 * i
        put(mix.strokes, frame_drum("drum-1"), at, strong, -0.2)
        put(mix.rhythm, frame_drum("drum-2"), at, 0.6 * strong, 0.3)
        daf_beat(mix, at, 0.22 + 0.016 * i, i, busy=i > 9)
    for i in range(YEARS):
        swallowed = START[10] + FIRST_SWALLOWED + i * BETWEEN
        on_beat = begin + round((swallowed - begin) / beat * 2) / 2 * beat
        put(mix.strokes, struck_metal(57 if i % 2 else 50), on_beat, 0.13, -0.5 + i / YEARS)
    for at in (begin, begin + beats / 2 * beat):  # Kronos, and Yama half way
        put(mix.strokes, god_stroke(), at, 1.0)
    for i in range(12):  # a roll into the peak
        put(mix.rhythm, frame_drum("drum-2"), peak_at - 1.5 + i / 8, 0.12 + 0.035 * i, 0.4 * (-1) ** i)


def peak(mix: Mix) -> None:
    """Chapter 4: all drums, two strokes a beat, bells, and the full choir on the ney's melody, until it breaks off."""
    begin = START[12]
    phrases = [(begin, [(0, 69, 3), *move(RISE[1:], 1)]), (START[13], FALL), (START[14], CLIMB), (START[15], CRY)]
    song = [note for at, notes in phrases for note in move(notes, at - begin)]
    put(mix.voices, choir_line(song), begin, 1.05)
    put(mix.voices, choir_line(song, high=True), begin, 0.85)
    put(mix.voices, choir_line(move(song, higher=-12)), begin, 0.45)
    put(mix.voices, bowed(song, seed=11) + bowed(song, seed=12), begin, 0.22, 0.35)
    put(mix.voices, bowed(move(song, higher=-12), seed=13), begin, 0.22, -0.35)
    a, b, c, d = (at for at, _ in phrases)
    chords = (("F", a, 9, 29), ("Am", b, 4, 33), ("Bb", b + 4, 2, 34), ("Am", b + 6, 2, 33), ("Am", c, 4, 33), ("G", c + 4, 4, 31), ("Am", d, 4, 33), ("Bb", d + 4, 4, 34))
    for name, at, seconds, root in chords:
        hold(mix, name, at, seconds, 1.2, melt=0.25)
        put(mix.voices, bowed([(0, root + 12, seconds)], seed=root, bright=0.6), at, 0.4)
        put(mix.strokes, bell(69 + (root - 33)), at, 0.3, 0.4)
        put(mix.strokes, struck_metal(root + 12), at, 0.16, -0.4)
    strokes = round((BREAK - begin) * 2 + 0.4)
    for i in range(strokes):
        at, force, grow = begin + i / 2, STEADY[i % 8], 0.75 + 0.25 * i / strokes
        put(mix.rhythm, frame_drum("drum-1"), at, 0.85 * force * grow, -0.45)
        put(mix.rhythm, frame_drum("drum-2"), at, 0.85 * force * grow, 0.45)
        put(mix.rhythm, daf(True, i), at, 0.6 * force * grow, 0.15)
        put(mix.rhythm, daf(False, i), at, 0.85 * force * grow, -0.15)
        put(mix.rhythm, daf(False, i + 2), at + 0.25, 0.32 * grow, -0.6)
        if i >= strokes // 2:
            put(mix.rhythm, daf(False, i + 4), at + 0.375, 0.3 * grow, 0.6)
    for at in (a, b, c, d, d + 4):
        put(mix.strokes, god_stroke(), at, 1.0)


def old_man(mix: Mix) -> None:
    """Chapter 5: after the silence one tired string, and a single soft drum."""
    begin = START[16] + 1
    tune = move(RISE, higher=-12) + move(FALL, 8, -12)
    put(mix.voices, swell(bowed(tune, seed=21, tired=1, bright=0.8), ((0, 1), (8, 1), (13, 0.85), (17, 0.5))), begin, 0.85, 0.05)
    for i in range(1, 17):
        put(mix.strokes, band(frame_drum("drum-2"), None, 1500), begin + i, 0.24 - 0.006 * i)
    put(mix.voices, swell(band(bowed([(0, 33, 13)], seed=22, bright=0), None, 700), ((0, 0), (5, 1), (10, 1), (13, 0))), begin + 4, 0.16)


def again(mix: Mix) -> None:
    """Chapter 6: the recorded choir walks home by itself, and as the egg opens it reaches the major chord at last.

    Then the low breath of the beginning, and one bell for the last question."""
    way = EGG_OPENS - START[18]
    home = chord("homeward")
    home = home[len(home) - samples(way) :]
    put(mix.voices, swell(fade(home, 1.6, 0.25), ((0, 0.6), (6, 0.7), (way - 1, 1.15), (way, 1.15))), START[18], 0.9)
    for notes, high in ((LAST_CHORD, False), (LAST_CHORD_HIGH, True)):
        for i, (midi, gain) in enumerate(notes):
            voice = sing(midi, 4.2, high, rise=0.12, fall=4.5)
            put(mix.voices, voice, EGG_OPENS, gain * 0.75, 0.25 * (-1) ** i)
    bass = bowed([(0, 33, 8)], seed=31, bright=0.4) + bowed([(0, 45, 8)], seed=32, bright=0.4)
    put(mix.voices, swell(bass, ((0, 1), (3.5, 0.8), (8, 0))), EGG_OPENS, 0.4)
    put(mix.strokes, god_stroke(), EGG_OPENS, 1.0)
    put(mix.strokes, bell(69), EGG_OPENS, 0.3, 0.3)
    put(mix.strokes, bell(81), EGG_OPENS, 0.12, -0.3)
    breath = swell(murk(9, 70, 1100), ((0, 0), (4, 1), (6, 1), (9, 0)))
    put(mix.voices, breath, START[20] + 3, 0.35)
    put(mix.strokes, bell(57), START[20] + SECOND_AT, 0.5)
