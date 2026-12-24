"""The face of the Moon as numbers: how pale each spot is, and which way it leans."""

import math

import numpy as np

SIZE = 1400  # pixels across the map, which shows the near side as seen from far away
SEED = 7
# The dark seas, as on the real Moon: x to the right, y up, radius, in parts of the Moon's radius, and depth.
SEAS = ((-.30, .52, .30, .9), (.24, .46, .19, 1), (.40, .14, .22, 1), (.72, .30, .10, 1), (.62, -.10, .16, .8),
        (.42, -.28, .11, .8), (-.62, .22, .30, .8), (-.58, -.10, .26, .8), (-.56, -.42, .12, .9), (-.20, -.34, .20, .7),
        (-.05, .82, .16, .5), (.18, .80, .14, .5), (-.02, .10, .12, .6))
# Young craters with rays: x, y, their own radius, and the reach of the rays.
YOUNG = ((-.12, -.68, .040, 1.1), (-.33, .17, .042, .36), (-.61, .14, .022, .26), (.55, -.58, .030, .34),
         (-.68, .40, .022, .16), (.33, .72, .020, .22))
CRATERS, SMALLEST, LARGEST, STEEP = 7000, 0.007, 0.15, 1.7  # how many, radii, and how much rarer the large ones are
DEEP = 0.14  # a crater's depth in parts of its radius
IN_SEA = 0.12  # the part of the craters that a sea still shows
HIGHLAND, SEA = 0.80, 0.27  # paleness


def cloud(rng: np.random.Generator, fall: float, coarse: float = 1) -> np.ndarray:
    """Noise around 0 with a spread of 1, softer the greater `fall`; nothing in it is larger than 1 / `coarse`."""
    waves = np.hypot(np.fft.fftfreq(SIZE)[:, None], np.fft.rfftfreq(SIZE)[None, :]) * SIZE
    strength = np.where(waves >= coarse, 1 / np.maximum(waves, 1) ** fall, 0)
    noise = np.fft.irfft2(np.fft.rfft2(rng.normal(size=(SIZE, SIZE))) * strength, s=(SIZE, SIZE))
    return noise / noise.std()


def dent(far: np.ndarray, radius: float) -> np.ndarray:
    """A crater's shape against the distance from its middle in parts of its radius: bowl, rim, thrown earth."""
    bowl = np.maximum(far**2 - 1, -0.75 if radius > 0.03 else -1) + 0.25
    peak = 0.35 * np.exp(-((far / 0.16) ** 2)) if radius > 0.045 else 0
    return radius * DEEP * np.where(far < 1, bowl + peak, 0.25 * np.exp(-(far - 1) * 3.2))


def face() -> tuple[np.ndarray, np.ndarray]:
    """Paleness (size, size) and direction (size, size, 3); the first row is the lowest."""
    rng = np.random.default_rng(SEED)
    axis = (np.arange(SIZE) + 0.5) / SIZE * 2 - 1
    x, y = np.meshgrid(axis, axis)
    ball = np.stack([x, y, np.sqrt(np.clip(1 - x**2 - y**2, 0, 1))], 2)
    bent_x, bent_y = x + 0.05 * cloud(rng, 1.9, 4), y + 0.05 * cloud(rng, 1.9, 4)
    sea = np.zeros_like(x)
    for at_x, at_y, radius, depth in SEAS:
        sea = np.maximum(sea, depth * np.clip((1.12 - np.hypot(bent_x - at_x, bent_y - at_y) / radius) / 0.42, 0, 1))
    height = 0.0016 * cloud(rng, 1.5, 6) * (1 - 0.8 * sea)
    pale = HIGHLAND + (SEA - HIGHLAND) * sea + 0.07 * cloud(rng, 1.3, 4) + 0.03 * cloud(rng, 0.7, 30)

    chance = rng.uniform(size=CRATERS)
    sizes = (LARGEST**-STEEP + chance * (SMALLEST**-STEEP - LARGEST**-STEEP)) ** (-1 / STEEP)
    middles = rng.normal(size=(CRATERS, 3))
    middles[:, 2] = np.abs(middles[:, 2])
    middles /= np.linalg.norm(middles, axis=1, keepdims=True)
    young = [((a, b, math.sqrt(1 - a * a - b * b)), radius) for a, b, radius, _ in YOUNG]
    for i, (middle, radius) in enumerate([*zip(middles, sizes, strict=True), *young]):
        low, high = (np.clip(((np.array(middle[1::-1]) + s * 2.4 * radius) + 1) / 2 * SIZE, 0, SIZE).astype(int)
                     for s in (-1, 1))
        part = slice(low[0], high[0]), slice(low[1], high[1])
        far = np.linalg.norm(ball[part] - np.array(middle), axis=2) / radius
        seen = 1 if i >= CRATERS else 1 - (1 - IN_SEA) * sea[part]
        height[part] += dent(far, radius) * seen
        pale[part] += 0.09 * np.exp(-(((far - 1) / 0.25) ** 2)) * seen

    for at_x, at_y, radius, reach in YOUNG:
        away, angle = np.hypot(x - at_x, y - at_y), np.arctan2(y - at_y, x - at_x)
        rays = sum(np.clip(np.cos((angle - turn) * 0.5), 0, 1) ** sharp
                   for turn, sharp in zip(rng.uniform(-math.pi, math.pi, 13), rng.uniform(300, 2200, 13), strict=True))
        patch = np.clip(1 - away / reach, 0, 1) ** 1.3 * np.clip(0.75 + 0.35 * cloud(rng, 1.0, 12), 0, 1.6)
        pale += 0.30 * np.minimum(rays, 1) * patch + 0.30 * np.exp(-((away / radius / 1.9) ** 2))

    ground = ball * (1 + height[:, :, None])
    lean = np.cross(np.gradient(ground, axis=1), np.gradient(ground, axis=0))
    lean /= np.linalg.norm(lean, axis=2, keepdims=True) + 1e-12
    inside = np.clip((ball[:, :, 2:] - 0.10) / 0.15, 0, 1)
    return np.clip(pale, 0.08, 1), lean * inside + ball * (1 - inside)
