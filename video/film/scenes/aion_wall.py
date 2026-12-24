"""The wall behind Aion's ring: the mosaic in its own colours, its white tesserae carried on past its black border."""

from functools import cache

import cv2
import numpy as np
import skia

from .aion_ring import mosaic

SIDE = 0.42  # how much wall is added left and right, and above, in parts of the picture's width
ABOVE = 0.08
MARGIN = (0.002, 0.999, 0.002)  # where the white strip outside the border ends: left, right, top
SEAM = 0.004  # the new wall takes over within this much
SCALE = 0.75  # the wall is kept a little larger than it is ever shown, so that it draws fast
PLAIN = (0.54, 0.645, 0.21, 0.50)  # a patch of empty ground: left, right, top, bottom
EVEN = 16  # pixels; softer light and dark than this is taken out of the patch
BLOCK, OVERLAP = 132, 32  # the new wall is laid in blocks of this many pixels
CHOICES = 6  # each block is picked from this many that fit well


def cut(cost: np.ndarray) -> np.ndarray:
    """Splits an overlap along its cheapest way down: 0 left of the way, 1 right of it."""
    total = cost.copy()
    for i in range(1, len(total)):
        before = np.pad(total[i - 1], 1, constant_values=np.inf)
        total[i] += np.minimum(np.minimum(before[:-2], before[1:-1]), before[2:])
    way = np.empty(len(total), int)
    way[-1] = total[-1].argmin()
    for i in range(len(total) - 2, -1, -1):
        low = max(way[i + 1] - 1, 0)
        way[i] = low + total[i, low:way[i + 1] + 2].argmin()
    return (np.arange(total.shape[1])[None] > way[:, None]).astype(np.float32)


def tesserae(patch: np.ndarray, width: int, height: int) -> np.ndarray:
    """Empty mosaic of any size: blocks of one patch, joined where their tesserae meet."""
    rng = np.random.default_rng(6)
    step = BLOCK - OVERLAP
    made = np.zeros((height + 2 * BLOCK, width + 2 * BLOCK, 3), np.float32)
    for top in range(0, height, step):
        for left in range(0, width, step):
            here = made[top:top + BLOCK, left:left + BLOCK]
            known = np.zeros((BLOCK, BLOCK, 3), np.float32)
            known[:OVERLAP] = top > 0
            known[:, :OVERLAP] = np.maximum(known[:, :OVERLAP], float(left > 0))
            misfit = cv2.matchTemplate(patch, here, cv2.TM_SQDIFF, mask=known)
            pick = rng.choice(np.argpartition(misfit.ravel(), CHOICES)[:CHOICES])
            y, x = np.unravel_index(pick, misfit.shape)
            block = patch[y:y + BLOCK, x:x + BLOCK]
            miss = ((block - here) ** 2).sum(axis=2)
            new = np.ones((BLOCK, BLOCK), np.float32)
            if left:
                new[:, :OVERLAP] = cut(miss[:, :OVERLAP])
            if top:
                new[:OVERLAP] = np.minimum(new[:OVERLAP], cut(miss[:OVERLAP].T).T)
            here += (block - here) * new[:, :, None]
    return made[:height, :width]


@cache
def wall() -> tuple[skia.Image, int, int]:
    """The wall at SCALE, and where the picture's top left corner lies in it."""
    height, width = mosaic().shape[:2]
    image = cv2.resize(mosaic(), None, fx=SCALE, fy=SCALE, interpolation=cv2.INTER_AREA).astype(np.float32)
    h, w = image.shape[:2]
    side, above = int(SIDE * w), int(ABOVE * w)
    x, y = np.arange(w + 2 * side)[None] - side, np.arange(h + above)[:, None] - above
    left, right, top = MARGIN
    inside = np.minimum(np.minimum(x - left * w, right * w - x), y - top * w) / (SEAM * w)
    inside = np.clip(inside, 0, 1).astype(np.float32)[:, :, None]
    left, right, top, bottom = PLAIN
    patch = image[int(top * h):int(bottom * h), int(left * w):int(right * w)]
    patch = patch * (patch.mean((0, 1)) / cv2.GaussianBlur(patch, (0, 0), EVEN))
    ground = tesserae(patch, w + 2 * side, h + above)
    pixels = np.pad(image, ((above, 0), (side, side), (0, 0))) * inside + ground * (1 - inside)
    rgba = cv2.cvtColor(np.clip(pixels, 0, 255).astype(np.uint8), cv2.COLOR_RGB2RGBA)
    return skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType, copy=True), round(side * width / w), \
        round(above * height / h)
