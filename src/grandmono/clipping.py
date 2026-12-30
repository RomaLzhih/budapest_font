"""Exact clipping of outlines with half-planes, and where an outline crosses a level.

A cut is exact: a curve that crosses the cutting line is split there and stays
a curve, so a cut never leaves a run of short straight facets in the outline.
"""

from __future__ import annotations

import math
from typing import Sequence

from grandmono.drawing import Contour, GlyphCanvas, Point, _contour_signed_area

Plane = tuple[float, float, float]  # (a, b, c): the half-plane a*x + b*y <= c


def LEFT(x: float) -> Plane:
    return (1.0, 0.0, x)


def RIGHT(x: float) -> Plane:
    return (-1.0, 0.0, -x)


def ABOVE(y: float) -> Plane:
    return (0.0, -1.0, -y)


def SIDE(p: Point, q: Point) -> Plane:
    """Keep what lies to the LEFT of the directed line p -> q."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    return (dy, -dx, dy * p[0] - dx * p[1])


_ON_LINE = 1e-7  # a point this close to the cutting line counts as on it, and on it means kept
_SAMPLES = 32  # a cubic is tested at this many steps for crossings


def _lerp(p: Point, q: Point, t: float) -> Point:
    return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)


def split_cubic(pts: Sequence[Point], t: float) -> tuple[tuple[Point, ...], tuple[Point, ...]]:
    """de Casteljau: the two halves of a cubic at parameter t."""
    p0, p1, p2, p3 = pts
    a, b, c = _lerp(p0, p1, t), _lerp(p1, p2, t), _lerp(p2, p3, t)
    d, e = _lerp(a, b, t), _lerp(b, c, t)
    m = _lerp(d, e, t)
    return (p0, a, d, m), (m, e, c, p3)


def _sub_piece(pts: Sequence[Point], t0: float, t1: float) -> tuple[Point, ...]:
    """The part of a line (2 points) or cubic (4 points) between parameters t0 and t1."""
    if len(pts) == 2:
        return (_lerp(pts[0], pts[1], t0), _lerp(pts[0], pts[1], t1))
    piece: Sequence[Point] = pts
    if t1 < 1.0:
        piece = split_cubic(piece, t1)[0]
    if t0 > 0.0:
        piece = split_cubic(piece, t0 / t1)[1]
    return tuple(piece)


def _point_at(pts: Sequence[Point], t: float) -> Point:
    if len(pts) == 2:
        return _lerp(pts[0], pts[1], t)
    return split_cubic(pts, t)[0][3]


def segments(contour: Contour) -> list[tuple[Point, ...]]:
    """A closed M/L/C/Z contour as a list of lines (2 points) and cubics (4 points)."""
    segs: list[tuple[Point, ...]] = []
    start = cur = (0.0, 0.0)
    for cmd in contour:
        op = cmd[0]
        if op == "M":
            start = cur = cmd[1]
        elif op == "L":
            if math.dist(cur, cmd[1]) > 1e-9:
                segs.append((cur, cmd[1]))
            cur = cmd[1]
        elif op == "C":
            segs.append((cur, cmd[1], cmd[2], cmd[3]))
            cur = cmd[3]
        elif op == "Z":
            if math.dist(cur, start) > 1e-9:
                segs.append((cur, start))
            cur = start
    return segs


def level_crossings(g: GlyphCanvas, y: float) -> list[float]:
    """Where the outlines of a glyph cross the level y, from left to right.

    The first two are the edges of the leftmost stroke there.
    """
    xs = []
    for contour in g.contours:
        for seg in segments(contour):
            pts = seg if len(seg) == 2 else [_point_at(seg, i / _SAMPLES) for i in range(_SAMPLES + 1)]
            for p, q in zip(pts, pts[1:]):
                if (p[1] > y) != (q[1] > y):
                    xs.append(p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1]))
    return sorted(xs)


def clip_contour(contour: Contour, a: float, b: float, c: float) -> Contour | None:
    """Clip a closed contour to the half-plane a*x + b*y <= c, exactly.

    Curves are split where they cross the line and stay curves; every stretch
    that falls outside is replaced by one straight line along the cut. Returns
    None if nothing is left, and the input object itself if nothing is cut.
    """
    scale = a * a + b * b

    def side(pt: Point) -> float:
        return a * pt[0] + b * pt[1] - c

    def outside(pt: Point) -> bool:
        return side(pt) > _ON_LINE

    def on_line(pt: Point) -> Point:
        f = side(pt) / scale
        return (pt[0] - f * a, pt[1] - f * b)

    pieces: list[tuple[bool, tuple[Point, ...]]] = []
    for seg in segments(contour):
        if len(seg) == 2:
            f0, f1 = side(seg[0]), side(seg[1])
            crossings = [f0 / (f0 - f1)] if (f0 > _ON_LINE) != (f1 > _ON_LINE) else []
        else:
            crossings = []
            prev_t, prev_out = 0.0, outside(seg[0])
            for i in range(1, _SAMPLES + 1):
                t = i / _SAMPLES
                now_out = outside(_point_at(seg, t))
                if now_out != prev_out:
                    lo, hi = prev_t, t
                    while hi - lo > 1e-9:
                        mid = (lo + hi) * 0.5
                        if outside(_point_at(seg, mid)) == prev_out:
                            lo = mid
                        else:
                            hi = mid
                    crossings.append((lo + hi) * 0.5)
                prev_t, prev_out = t, now_out
        stops = [0.0] + [t for t in crossings if 1e-7 < t < 1.0 - 1e-7] + [1.0]
        for t0, t1 in zip(stops, stops[1:]):
            piece = _sub_piece(seg, t0, t1)
            if t0 > 0.0:  # put the split points exactly on the cutting line
                piece = (on_line(piece[0]),) + piece[1:]
            if t1 < 1.0:
                piece = piece[:-1] + (on_line(piece[-1]),)
            pieces.append((outside(_point_at(seg, (t0 + t1) * 0.5)), piece))

    if not any(out for out, _ in pieces):
        return contour
    if all(out for out, _ in pieces):
        return None

    # A kept stretch shorter than 2 units between two removed ones is the tail of what was removed.
    count = len(pieces)
    i = 0
    while i < count:
        if pieces[i][0] or not pieces[i - 1][0]:
            i += 1
            continue
        j = i
        length = 0.0
        while j < i + count and not pieces[j % count][0]:
            length += math.dist(pieces[j % count][1][0], pieces[j % count][1][-1])
            j += 1
        if length < 2.0 and j < i + count:
            for k in range(i, j):
                pieces[k % count] = (True, pieces[k % count][1])
        i = j
    if all(out for out, _ in pieces):
        return None

    # Start at a kept piece that follows a removed one, so every removed stretch lies between two kept runs.
    first = next(i for i, (out, _) in enumerate(pieces) if not out and pieces[i - 1][0])
    result: Contour = []
    last: Point | None = None
    for out, piece in pieces[first:] + pieces[:first]:
        if out:
            continue
        if last is None:
            result.append(("M", piece[0]))
        elif math.dist(last, piece[0]) > 1e-7:
            result.append(("L", piece[0]))  # the cut itself
        # A curve that runs along the cut is the cut: keep it straight.
        if len(piece) == 4 and all(abs(side(pt)) < 0.5 * math.sqrt(scale) for pt in piece):
            piece = (piece[0], piece[3])
        result.append(("L", piece[1]) if len(piece) == 2 else ("C", piece[1], piece[2], piece[3]))
        last = piece[-1]
    result.append(("Z",))
    result = _drop_backtracks(result)
    if abs(_contour_signed_area(result)) < 1e-4:
        return None
    return result


def _drop_backtracks(contour: Contour) -> Contour:
    """Remove a corner where two straight segments double back along the same line.

    A cut that ends on an existing straight edge (a stroke's flat end) leaves
    such a corner: out along the line and straight back. It has no area, only
    an extra point.
    """
    changed = True
    while changed and len(contour) > 4:
        changed = False
        pts = [cmd[-1] for cmd in contour[:-1]]  # end point of every command; the last command is "Z"
        n = len(pts)
        for i in range(n):
            # the corner at pts[i] is between two straight segments if command i and command i+1 are lines
            # (command 0 is the "M": the segment arriving there is the implicit closing line)
            nxt = (i + 1) % n
            arrives_straight = contour[i][0] == "L" or i == 0
            leaves_straight = contour[nxt][0] == "L" or nxt == 0
            if not (arrives_straight and leaves_straight):
                continue
            a_, b_, c_ = pts[i - 1], pts[i], pts[nxt]
            ux, uy = b_[0] - a_[0], b_[1] - a_[1]
            vx, vy = c_[0] - b_[0], c_[1] - b_[1]
            lu, lv = math.hypot(ux, uy), math.hypot(vx, vy)
            if lu < 1e-9 or lv < 1e-9:
                continue
            # doubling back: the far end of the shorter leg lies on the longer leg (within 0.01 units)
            if abs(ux * vy - uy * vx) <= 0.01 * max(lu, lv) and ux * vx + uy * vy < 0:
                if i == 0:  # the start point itself is the spike: start at the next point instead
                    contour = [("M", pts[1])] + contour[2:]
                else:
                    contour = contour[:i] + contour[i + 1:]
                changed = True
                break
    return contour
