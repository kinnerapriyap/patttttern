from __future__ import annotations

from math import hypot
from typing import Sequence, Tuple

Point = Tuple[float, float]


def get_horizontal_intersection_with_line(
    y: float, line1: Point, line2: Point
) -> Point:
    """Return the intersection of a horizontal line at y with the line through line1 and line2."""
    x1, y1 = line1
    x2, y2 = line2
    if y2 == y1:
        return (x1, y)
    t = (y - y1) / (y2 - y1)
    return (x1 + t * (x2 - x1), y)


def get_perpendicular_intersection_with_line(
    point: Point, line1: Point, line2: Point
) -> Point:
    """Return the intersection of a perpendicular line through point with the line through line1 and line2."""
    x0, y0 = point
    x1, y1 = line1
    x2, y2 = line2

    dx = x2 - x1
    dy = y2 - y1
    if dx == 0 and dy == 0:
        raise ValueError("line1 and line2 cannot be the same point")

    t = ((x0 - x1) * dx + (y0 - y1) * dy) / (dx * dx + dy * dy)
    return (x1 + t * dx, y1 + t * dy)


def reflect_point_across_line(point: Point, line1: Point, line2: Point) -> Point:
    x, y = point
    x1, y1 = line1
    x2, y2 = line2

    dx = x2 - x1
    dy = y2 - y1
    if dx == 0 and dy == 0:
        raise ValueError("line1 and line2 cannot be the same point")

    den = dx * dx + dy * dy
    if den == 0:
        return (x, y)

    t = ((x - x1) * dx + (y - y1) * dy) / den
    q = (x1 + t * dx, y1 + t * dy)
    return (2 * q[0] - x, 2 * q[1] - y)


def divide_segment_into_parts(start: Point, end: Point, parts: int) -> list[Point]:
    """Return equally spaced points dividing a segment into the requested number of parts."""
    if parts <= 1:
        return []

    step_x = (end[0] - start[0]) / parts
    step_y = (end[1] - start[1]) / parts
    return [(start[0] + step_x * i, start[1] + step_y * i) for i in range(1, parts)]


def get_point_on_line_at_distance(
    line1: Point,
    line2: Point,
    distance: float,
    from_point: Point | None = None,
) -> Point:
    """Return a point on the line from line1 to line2 at the given distance from the origin point."""
    origin = from_point or line1
    dx = line2[0] - line1[0]
    dy = line2[1] - line1[1]
    length = hypot(dx, dy)
    if length == 0:
        raise ValueError("line1 and line2 cannot be the same point")

    projection = get_perpendicular_intersection_with_line(origin, line1, line2)
    return (
        projection[0] + dx * (distance / length),
        projection[1] + dy * (distance / length),
    )


def get_midpoint(line1: Point, line2: Point) -> Point:
    """Return the midpoint between two points."""
    return ((line1[0] + line2[0]) / 2, (line1[1] + line2[1]) / 2)


def get_perpendicular_point_from_line(
    line1: Point, line2: Point, distance: float
) -> Point:
    """Return a point offset perpendicularly from the line defined by line1 and line2."""
    dx = line2[0] - line1[0]
    dy = line2[1] - line1[1]
    if dx == 0 and dy == 0:
        raise ValueError("line1 and line2 cannot be the same point")

    length = hypot(dx, dy)
    if length == 0:
        raise ValueError("line1 and line2 cannot be the same point")

    normal_x = -dy / length
    normal_y = dx / length

    return (line1[0] + normal_x * distance, line1[1] + normal_y * distance)


def get_french_curve_length(points: Sequence[Point], k: float) -> float:
    """Estimate the length of a french-curve path from its control points."""
    if len(points) < 2:
        return 0.0

    def bezier_point(p0: Point, p1: Point, p2: Point, p3: Point, t: float) -> Point:
        mt = 1 - t
        return (
            mt * mt * mt * p0[0]
            + 3 * mt * mt * t * p1[0]
            + 3 * mt * t * t * p2[0]
            + t * t * t * p3[0],
            mt * mt * mt * p0[1]
            + 3 * mt * mt * t * p1[1]
            + 3 * mt * t * t * p2[1]
            + t * t * t * p3[1],
        )

    total = 0.0
    samples = 100
    for i in range(len(points) - 1):
        p0 = points[i - 1] if i > 0 else points[i]
        p1 = points[i]
        p2 = points[i + 1]
        p3 = points[i + 2] if i + 2 < len(points) else points[i + 1]

        c1 = (p1[0] + (p2[0] - p0[0]) / k, p1[1] + (p2[1] - p0[1]) / k)
        c2 = (p2[0] - (p3[0] - p1[0]) / k, p2[1] - (p3[1] - p1[1]) / k)

        prev = bezier_point(p1, c1, c2, p2, 0.0)
        for step in range(1, samples + 1):
            t = step / samples
            current = bezier_point(p1, c1, c2, p2, t)
            total += hypot(current[0] - prev[0], current[1] - prev[1])
            prev = current

    return total


def get_distance(point1: Point, point2: Point) -> float:
    """Return the Euclidean distance between two points to 2 decimal places."""
    return round(hypot(point2[0] - point1[0], point2[1] - point1[1]), 2)


def move_shapes(shapes: Sequence[tuple], distance: float) -> list[tuple]:
    """Return a copy of shapes shifted sideways (along x) by the given distance."""

    def move_point(point: Point) -> Point:
        return (point[0] + distance, point[1])

    moved = []
    for shape in shapes:
        kind = shape[0]

        if kind in ("line", "dash"):
            _, a, b = shape
            moved.append((kind, move_point(a), move_point(b)))

        elif kind == "polyline":
            _, points = shape
            moved.append((kind, [move_point(p) for p in points]))

        elif kind == "curve":
            _, start, end, k = shape
            moved.append((kind, move_point(start), move_point(end), k))

        elif kind == "french_curve":
            _, points, k = shape
            moved.append((kind, [move_point(p) for p in points], k))

        elif kind == "circle":
            _, named_points = shape
            moved.append(
                (kind, {name: move_point(p) for name, p in named_points.items()})
            )

        else:
            moved.append(shape)

    return moved


def get_line_intersection(a1: Point, a2: Point, b1: Point, b2: Point) -> Point:
    d1 = (a2[0] - a1[0], a2[1] - a1[1])
    d2 = (b2[0] - b1[0], b2[1] - b1[1])
    den = d1[0] * d2[1] - d1[1] * d2[0]
    if den == 0:
        raise ValueError("lines are parallel")

    t = ((b1[0] - a1[0]) * d2[1] - (b1[1] - a1[1]) * d2[0]) / den
    return (a1[0] + t * d1[0], a1[1] + t * d1[1])


def _shape_points(shape: tuple) -> list[Point]:
    kind = shape[0]
    if kind in ("line", "dash"):
        return [shape[1], shape[2]]
    if kind in ("polyline", "french_curve"):
        return list(shape[1])
    if kind == "curve":
        return [shape[1], shape[2]]
    return []


def arrange_in_row(pieces: Sequence[Sequence[tuple]], gap: float) -> list[tuple]:
    arranged: list[tuple] = []
    next_x = None
    for piece in pieces:
        xs = [p[0] for shape in piece for p in _shape_points(shape)]
        if next_x is None:
            next_x = min(xs)
        arranged += move_shapes(piece, next_x - min(xs))
        next_x += max(xs) - min(xs) + gap
    return arranged
