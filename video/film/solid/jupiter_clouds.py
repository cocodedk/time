"""Jupiter's clouds, unrolled: bands of paint that a field of whirls has stirred for a long while. Only numpy.

A map has longitude from -180 to 180 along its rows and latitude from 90 down to -90 along its columns, in degrees.
"""

import numpy as np

from .jupiter_bands import (
    BANDS,
    OVALS,
    RIM,
    SPOT,
    WAKE,
    WAKE_STRENGTH,
    WHIRLS,
    WIND,
    Oval,
    table,
)

WIDTH, HEIGHT = 3072, 1536
FIELD_WIDTH, FIELD_HEIGHT = 1024, 512  # the winds are smooth: a smaller map holds them
SEED = 5
STEPS, STEP = 44, 0.20
WHIRL_SIZES = ((5.2, 0.75), (2.6, 1.0), (1.3, 0.75))  # degrees, and how much of the wind each size has
WHIRL_LENGTH, WHIRL_SPEED, SHEAR = 2.2, 0.25, 0.45
VORTEX_SPEED = 2.3


def grid(width: int, height: int) -> tuple[np.ndarray, np.ndarray]:
    longitude = (np.arange(width, dtype=np.float32) + 0.5) / width * 360 - 180
    latitude = 90 - (np.arange(height, dtype=np.float32) + 0.5) / height * 180
    return np.meshgrid(longitude, latitude)


def noise(rng: np.random.Generator, across: float, down: float, width: int = FIELD_WIDTH) -> np.ndarray:
    """Smooth noise with spread 1 that closes on itself, its grains `across` by `down` degrees."""
    height = width // 2
    fx, fy = np.fft.rfftfreq(width) * width / 360, np.fft.fftfreq(height) * height / 180
    keep = np.exp(-((fx[None, :] * across) ** 2 + (fy[:, None] * down) ** 2) * 4)
    made = np.fft.irfft2(np.fft.rfft2(rng.normal(size=(height, width))) * keep, s=(height, width))
    return (made / made.std()).astype(np.float32)


def sample(field: np.ndarray, longitude: np.ndarray, latitude: np.ndarray) -> np.ndarray:
    """The field at any place, smoothly between its points."""
    height, width = field.shape
    x, y = (longitude + 180) / 360 * width - 0.5, np.clip((90 - latitude) / 180 * height - 0.5, 0, height - 1.001)
    left, top = np.floor(x).astype(np.int32), y.astype(np.int32)
    fx, fy = (x - left).astype(np.float32), (y - top).astype(np.float32)
    flat, row, here, right = field.ravel(), top * width, left % width, (left + 1) % width
    upper = flat[row + here] * (1 - fx) + flat[row + right] * fx
    lower = flat[row + width + here] * (1 - fx) + flat[row + width + right] * fx
    return upper * (1 - fy) + lower * fy


def away(longitude: np.ndarray, latitude: np.ndarray, oval: Oval) -> np.ndarray:
    """Distance from an oval's middle, 1 on its edge."""
    return np.hypot(((longitude - oval.longitude + 180) % 360 - 180) / oval.across, (latitude - oval.latitude) / oval.down)


def whirls(rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    """The wind that curls the clouds, east and north, in degrees a step: whirls of every size and the great ovals."""
    longitude, latitude = grid(FIELD_WIDTH, FIELD_HEIGHT)
    rough = table(WHIRLS, latitude)
    rough = rough + WAKE_STRENGTH * np.exp(-(away(longitude, latitude, WAKE) ** 2))
    calm = np.ones_like(rough)
    for oval in (SPOT, *OVALS):
        calm *= 1 - np.exp(-((away(longitude, latitude, oval) / 1.5) ** 4))
    stream = sum(noise(rng, size * WHIRL_LENGTH, size) * size * part for size, part in WHIRL_SIZES)
    stream *= rough * calm * WHIRL_SPEED
    for oval in (SPOT, *OVALS):
        stream += VORTEX_SPEED * oval.down * 0.5 * np.exp(-(away(longitude, latitude, oval) ** 2))
    cell = 360 / FIELD_WIDTH
    north = (np.roll(stream, -1, 1) - np.roll(stream, 1, 1)) / (2 * cell)
    return np.gradient(stream, axis=0) / cell, north


def paint(longitude: np.ndarray, latitude: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """The colour that lay at each place before the winds stirred it. RGB from 0 to 1."""
    wander = 0.7 * noise(rng, 30, 5) + 0.5 * noise(rng, 10, 2)
    bent = latitude + sample(wander, longitude, latitude)
    colour = np.stack([table([(place, rgb[i]) for place, rgb in BANDS], bent) for i in range(3)], axis=-1)
    streaks = sample(noise(rng, 22, 0.9), longitude, latitude)
    fine = sample(noise(rng, 9, 0.45, FIELD_WIDTH * 2), longitude, latitude)
    hue = sample(noise(rng, 30, 2.2), longitude, latitude)
    colour *= (1 + 0.07 * streaks + 0.075 * fine)[..., None]
    colour *= 1 + 0.035 * hue[..., None] * np.array((0.6, -0.2, -1.2), np.float32)
    for oval in (SPOT, *OVALS):
        d = away(longitude, latitude, oval)
        ring = np.exp(-(((d - 1.32) / 0.20) ** 2))[..., None] * oval.rim
        colour = colour * (1 - ring) + np.array(RIM, np.float32) * (1 + 0.06 * fine[..., None]) * ring
        inside = np.clip((1.06 - d) * 6, 0, 1)[..., None]
        shade = (1 + oval.rim * (0.05 * np.cos(d * 11) - 0.12 * np.exp(-((d / 0.4) ** 2))) - 0.10 * np.exp(-(((d - 1) / 0.13) ** 2)) + 0.03 * fine)[..., None]
        colour = colour * (1 - inside) + np.array(oval.colour, np.float32) * shade * inside
    return colour


def clouds() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The finished colours, and the winds east and north that keep them moving."""
    rng = np.random.default_rng(SEED)
    east, north = whirls(rng)
    stream = drift() * SHEAR
    longitude, latitude = grid(WIDTH, HEIGHT)
    for _ in range(STEPS):
        longitude -= STEP * sample(east + stream, longitude, latitude)
        latitude -= STEP * sample(north, longitude, latitude)
    return np.clip(paint(longitude, latitude, rng), 0, 1), east, north


def drift() -> np.ndarray:
    """The eastward streams while we watch, as WIND has them, except that every oval moves as one piece."""
    longitude, latitude = grid(FIELD_WIDTH, FIELD_HEIGHT)
    stream = table(WIND, latitude)
    for oval in (SPOT, *OVALS):
        near = np.exp(-((away(longitude, latitude, oval) / 1.7) ** 4))
        stream = stream * (1 - near) + table(WIND, np.array([oval.latitude])) * near
    return stream
