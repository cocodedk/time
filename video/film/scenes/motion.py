"""Smooth ways through a few points."""

from ..stage import clamp

Path = tuple[tuple[float, ...], ...]


def along(path: Path, t: float) -> tuple[float, ...]:
    """A soft curve through the path's points (Catmull-Rom); the first number of each point is its second."""
    i = max(0, min(len(path) - 2, sum(p[0] <= t for p in path) - 1))
    before, a, b, after = path[max(i - 1, 0)], path[i], path[i + 1], path[min(i + 2, len(path) - 1)]
    x = clamp((t - a[0]) / (b[0] - a[0]))
    span = b[0] - a[0]
    found = []
    for k in range(1, len(a)):
        out = (b[k] - before[k]) / (b[0] - before[0]) * span
        into = (after[k] - a[k]) / (after[0] - a[0]) * span
        found.append((2 * x**3 - 3 * x**2 + 1) * a[k] + (x**3 - 2 * x**2 + x) * out + (3 * x**2 - 2 * x**3) * b[k]
                     + (x**3 - x**2) * into)
    return tuple(found)
