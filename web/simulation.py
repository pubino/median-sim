"""Sample generation and three location estimates from the original MedianCanvas."""

import json
from math import cos, hypot, isfinite, pi, sin, sqrt, tan
from statistics import median
from typing import cast

Point = tuple[float, float]
Estimate = tuple[Point, float]
ITERATIONS = 10


class JavaRandom:
    """java.util.Random's 48-bit generator for repeatable desktop samples."""

    def __init__(self, seed: int) -> None:
        self.state = seed ^ 0x5DEECE66D

    def _bits(self, count: int) -> int:
        self.state = (self.state * 0x5DEECE66D + 11) & ((1 << 48) - 1)
        return self.state >> (48 - count)

    def random(self) -> float:
        return ((self._bits(26) << 27) + self._bits(27)) / (1 << 53)


def _sample(count: int, seed: int) -> list[Point]:
    rng = JavaRandom(seed)
    points = []
    extent = 0.0
    for _ in range(count):
        radius = tan((rng.random() - 0.5) * pi)
        angle = rng.random() * 2 * pi
        x, y = radius * cos(angle), radius * sin(angle)
        extent = max(extent, abs(x), abs(y))
        points.append((x, y))
    scale = extent * 2 or 1.0
    return [(x / scale, y / scale) for x, y in points]


def weiszfeld_step(points: list[Point], current: Point) -> Point:
    xw, yw = current
    wx = wy = weights = rx = ry = 0.0
    coincident = 0
    for x, y in points:
        dx, dy = x - xw, y - yw
        distance = sqrt(dx * dx + dy * dy)
        if distance == 0:
            coincident += 1
            continue
        wx += x / distance
        wy += y / distance
        weights += 1 / distance
        rx += dx / distance
        ry += dy / distance

    if not coincident:
        return wx / weights, wy / weights
    # At a sample point, the modified Weiszfeld rule uses its multiplicity.
    residual = hypot(rx, ry)
    if residual <= coincident:
        return current
    weight = coincident / residual
    return (1 - weight) * wx / weights + weight * xw, (
        (1 - weight) * wy / weights + weight * yw
    )


def analyze(parameters: str) -> tuple[list[Point], Estimate, Estimate, list[Estimate]]:
    values = json.loads(parameters, parse_int=float)
    if (
        not isinstance(values, list)
        or len(values) != 2
        or not all(type(value) is float and isfinite(value) for value in values)
    ):
        raise ValueError("Enter a point count and a seed.")
    count, seed = cast(list[float], values)
    if not count.is_integer() or not 1 <= count <= 100:
        raise ValueError("Use a whole-number point count from 1 to 100.")
    if not seed.is_integer() or not 0 <= seed <= 2**32 - 1:
        raise ValueError("Use a seed from 0 to 4,294,967,295.")

    points = _sample(int(count), int(seed))
    xc = yc = 0.0
    for x, y in points:
        xc += x
        yc += y
    centroid = xc / count, yc / count
    coordinate_median = median(x for x, _ in points), median(y for _, y in points)

    def evaluate(point: Point) -> Estimate:
        return point, sum(hypot(x - point[0], y - point[1]) for x, y in points)

    current = centroid
    iterations = [evaluate(current)]
    for _ in range(ITERATIONS):
        current = weiszfeld_step(points, current)
        iterations.append(evaluate(current))
    return points, evaluate(centroid), evaluate(coordinate_median), iterations
