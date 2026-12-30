"""Melt the strokes a glyph is put together from into the border of its ink.

London, Paris, Milan and Copenhagen lay a letter together from strokes that run into each other. On a
sharp screen that costs crispness: a rasterizer adds up how much of a pixel every outline covers, so an
edge comes out too dark where two of them cross, and FreeType, told that outlines overlap, samples the
whole glyph more coarsely. `weld` keeps the border only: one outline around the ink and one around
every white inside it. No curve is sampled or fitted; it is cut where another stroke takes over.

Outlines that touch no other one come back as they are.
"""

from __future__ import annotations

import math
from collections import defaultdict
from typing import Sequence

from grandmono.clipping import _sub_piece, segments, split_cubic
from grandmono.drawing import Contour, Point, _contour_signed_area

Seg = tuple[Point, ...]  # a line (2 points) or a cubic (4 points)

SNAP = 0.01  # two points this close are the same corner
SPECK = 1.0  # an outline around less than this is no shape (square units)
ASIDE = 0.0005  # how far beside an edge to look for ink: less than an edge strays from the one it parts from smoothly


# ----------------------------------------------------------------------
# single segments
# ----------------------------------------------------------------------


def _at(seg: Seg, t: float) -> Point:
    if len(seg) == 2:
        (x0, y0), (x1, y1) = seg
        return (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t)
    u = 1.0 - t
    a, b, c, d = u * u * u, 3 * u * u * t, 3 * u * t * t, t * t * t
    return tuple(a * seg[0][i] + b * seg[1][i] + c * seg[2][i] + d * seg[3][i] for i in (0, 1))


def _slope(seg: Seg, t: float) -> Point:
    if len(seg) == 2:
        return (seg[1][0] - seg[0][0], seg[1][1] - seg[0][1])
    u = 1.0 - t
    return tuple(3 * (u * u * (seg[1][i] - seg[0][i]) + 2 * u * t * (seg[2][i] - seg[1][i]) + t * t * (seg[3][i] - seg[2][i])) for i in (0, 1))


def _box(seg: Seg) -> tuple[float, float, float, float]:
    xs, ys = [p[0] for p in seg], [p[1] for p in seg]
    return min(xs), min(ys), max(xs), max(ys)


def _apart(a, b, gap: float = SNAP) -> bool:
    return a[0] > b[2] + gap or b[0] > a[2] + gap or a[1] > b[3] + gap or b[1] > a[3] + gap


def _halves(seg: Seg) -> tuple[Seg, Seg]:
    if len(seg) == 2:
        m = _at(seg, 0.5)
        return (seg[0], m), (m, seg[1])
    return split_cubic(seg, 0.5)


def _bow(seg: Seg) -> float:
    """How far a curve strays from its chord, at most."""
    if len(seg) == 2:
        return 0.0
    (x0, y0), (x1, y1) = seg[0], seg[3]
    dx, dy = x1 - x0, y1 - y0
    n = math.hypot(dx, dy)
    if n < 1e-9:
        return max(math.dist(seg[0], p) for p in seg)
    return max(abs((p[0] - x0) * dy - (p[1] - y0) * dx) / n for p in seg[1:3])


def _nearest(seg: Seg, p: Point) -> tuple[float, float]:
    """(parameter, distance) of the point of a segment that lies nearest to p."""
    if len(seg) == 2:
        d = _slope(seg, 0.0)
        t = min(max(((p[0] - seg[0][0]) * d[0] + (p[1] - seg[0][1]) * d[1]) / (d[0] ** 2 + d[1] ** 2), 0.0), 1.0)
        return t, math.dist(_at(seg, t), p)
    n = 16
    i = min(range(n + 1), key=lambda i: math.dist(_at(seg, i / n), p))
    lo, hi = max(i - 1, 0) / n, min(i + 1, n) / n
    for _ in range(48):
        a, b = lo + (hi - lo) * 0.382, lo + (hi - lo) * 0.618
        if math.dist(_at(seg, a), p) < math.dist(_at(seg, b), p):
            hi = b
        else:
            lo = a
    t = (lo + hi) / 2
    return t, math.dist(_at(seg, t), p)


# ----------------------------------------------------------------------
# where two segments meet
# ----------------------------------------------------------------------


def crossings(a: Seg, b: Seg) -> list[tuple[float, float]]:
    """The parameters on a and on b of the points where they cross."""
    out: list[tuple[float, float]] = []
    todo = [(a, 0.0, 1.0, b, 0.0, 1.0)]
    while todo:
        p, p0, p1, q, q0, q1 = todo.pop()
        if _apart(_box(p), _box(q), 1e-7):
            continue
        bend_p, bend_q = _bow(p), _bow(q)
        if max(bend_p, bend_q) > 2e-3:
            if len(todo) > 4000:
                raise ValueError(f"two curves run along each other near {p[0]}")
            if bend_p >= bend_q:
                m = (p0 + p1) / 2
                h0, h1 = _halves(p)
                todo += [(h0, p0, m, q, q0, q1), (h1, m, p1, q, q0, q1)]
            else:
                m = (q0 + q1) / 2
                h0, h1 = _halves(q)
                todo += [(p, p0, p1, h0, q0, m), (p, p0, p1, h1, m, q1)]
            continue
        (x0, y0), (x1, y1), (x2, y2), (x3, y3) = p[0], p[-1], q[0], q[-1]
        dx, dy, ex, ey = x1 - x0, y1 - y0, x3 - x2, y3 - y2
        den = dx * ey - dy * ex
        if abs(den) < 1e-9 * (math.hypot(dx, dy) * math.hypot(ex, ey) + 1e-12):
            continue  # along each other: their ends say where (see `_cuts`)
        t = ((x2 - x0) * ey - (y2 - y0) * ex) / den
        u = ((x2 - x0) * dy - (y2 - y0) * dx) / den
        if -1e-3 <= t <= 1.001 and -1e-3 <= u <= 1.001:
            s, r = p0 + (p1 - p0) * t, q0 + (q1 - q0) * u
            for _ in range(4):  # Newton, from the chords to the curves
                f, g, d, e = _at(a, s), _at(b, r), _slope(a, s), _slope(b, r)
                det = d[1] * e[0] - d[0] * e[1]
                if abs(det) < 1e-9:
                    break
                fx, fy = f[0] - g[0], f[1] - g[1]
                s, r = s + (fx * e[1] - fy * e[0]) / det, r + (fx * d[1] - fy * d[0]) / det
            if -1e-6 <= s <= 1 + 1e-6 and -1e-6 <= r <= 1 + 1e-6 and math.dist(_at(a, s), _at(b, r)) < 1e-3:
                if all(abs(s - x) > 1e-6 or abs(r - y) > 1e-6 for x, y in out):
                    out.append((min(max(s, 0.0), 1.0), min(max(r, 0.0), 1.0)))
    return out


def _cuts(segs: Sequence[Seg], owners: Sequence[int]) -> tuple[list[list[float]], set[int]]:
    """For every segment, the parameters at which another one meets it; and the outlines that meet another one."""
    cuts: list[list[float]] = [[] for _ in segs]
    met: set[int] = set()
    boxes = [_box(s) for s in segs]
    for i in range(len(segs)):
        for j in range(i + 1, len(segs)):
            if _apart(boxes[i], boxes[j]):
                continue
            for t, u in crossings(segs[i], segs[j]):
                cuts[i].append(t)
                cuts[j].append(u)
                if owners[i] != owners[j]:
                    met |= {owners[i], owners[j]}
            for a, b in ((i, j), (j, i)):  # an end of one that lies on the other
                for p in (segs[a][0], segs[a][-1]):
                    x0, y0, x1, y1 = boxes[b]
                    if x0 - SNAP <= p[0] <= x1 + SNAP and y0 - SNAP <= p[1] <= y1 + SNAP:
                        t, far = _nearest(segs[b], p)
                        if far < SNAP:
                            cuts[b].append(t)
                            if owners[i] != owners[j]:
                                met |= {owners[i], owners[j]}
    return cuts, met


# ----------------------------------------------------------------------
# inside and outside
# ----------------------------------------------------------------------


class _Ink:
    """How often the outlines run round a point: 0 is white."""

    def __init__(self, segs: Sequence[Seg]):
        self.runs = []  # pieces that only rise or only fall: (segment, t0, t1, y0, y1, box)
        for seg in segs:
            stops = [0.0, 1.0]
            if len(seg) == 4:
                y = [p[1] for p in seg]
                a, b, c = -y[0] + 3 * y[1] - 3 * y[2] + y[3], 2 * (y[0] - 2 * y[1] + y[2]), y[1] - y[0]
                if abs(a) < 1e-12:
                    roots = [-c / b] if abs(b) > 1e-12 else []
                else:
                    disc = b * b - 4 * a * c
                    roots = [(-b + k * math.sqrt(disc)) / (2 * a) for k in (-1, 1)] if disc > 0 else []
                stops[1:1] = sorted(t for t in roots if 1e-9 < t < 1 - 1e-9)
            for t0, t1 in zip(stops, stops[1:]):
                y0, y1 = _at(seg, t0)[1], _at(seg, t1)[1]
                if y0 != y1:
                    self.runs.append((seg, t0, t1, y0, y1, _box(seg)))

    def around(self, p: Point) -> int:
        x, y, total = p[0], p[1], 0
        for seg, t0, t1, y0, y1, box in self.runs:
            if (y0 > y) == (y1 > y) or box[2] <= x:
                continue
            if box[0] <= x:
                lo, hi = t0, t1
                if len(seg) == 2:
                    lo = hi = (y - y0) / (y1 - y0)
                else:
                    for _ in range(44):
                        m = (lo + hi) / 2
                        if (_at(seg, m)[1] > y) == (y0 > y):
                            lo = m
                        else:
                            hi = m
                if _at(seg, (lo + hi) / 2)[0] <= x:
                    continue
            total += 1 if y1 > y0 else -1
        return total


# ----------------------------------------------------------------------
# the border
# ----------------------------------------------------------------------


class _Piece:
    __slots__ = ("src", "t0", "t1", "seg", "p", "q")

    def __init__(self, src: int, t0: float, t1: float, seg: Seg, p: int, q: int):
        self.src, self.t0, self.t1, self.seg, self.p, self.q = src, t0, t1, seg, p, q

    def turned(self) -> "_Piece":
        return _Piece(self.src, self.t1, self.t0, tuple(reversed(self.seg)), self.q, self.p)


class _Corners:
    """Numbers for points: those that lie together have the same one."""

    def __init__(self):
        self.points: list[Point] = []
        self.near: dict[tuple[int, int], list[int]] = defaultdict(list)

    def number(self, p: Point) -> int:
        cx, cy = math.floor(p[0] / SNAP), math.floor(p[1] / SNAP)
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for n in self.near[(cx + i, cy + j)]:
                    if math.dist(self.points[n], p) < SNAP:
                        return n
        self.points.append(p)
        self.near[(cx, cy)].append(len(self.points) - 1)
        return len(self.points) - 1


def _length(seg: Seg) -> float:
    pts = [_at(seg, i / 8) for i in range(9)] if len(seg) == 4 else seg
    return sum(math.dist(p, q) for p, q in zip(pts, pts[1:]))


def _leaves(piece: _Piece) -> float:
    """The direction in which a piece sets out, a little way along, so that curves that part slowly can be told apart."""
    size = _length(piece.seg)
    t = min(0.25, 1.0 / size) if size else 0.25
    a, b = piece.seg[0], _at(piece.seg, t)
    return math.atan2(b[1] - a[1], b[0] - a[0])


def weld(contours: Sequence[Contour]) -> list[Contour]:
    """The outlines around the ink of `contours`: filled ones run clockwise, white ones the other way round."""
    owners, segs = [], []
    for n, c in enumerate(contours):
        for seg in segments(c):
            owners.append(n)
            segs.append(seg)
    cuts, met = _cuts(segs, owners)
    corners = _Corners()
    pieces: list[_Piece] = []
    for i, seg in enumerate(segs):
        stops = [0.0]
        size = _length(seg)
        for t in sorted(cuts[i]):
            if (t - stops[-1]) * size > SNAP and (1.0 - t) * size > SNAP:
                stops.append(t)
        stops.append(1.0)
        if len(stops) > 2:
            met.add(owners[i])
        ends = [corners.number(_at(seg, t)) for t in stops]
        for t0, t1, p, q in zip(stops, stops[1:], ends, ends[1:]):
            if p != q or size * (t1 - t0) > 4 * SNAP:
                pieces.append(_Piece(i, t0, t1, _sub_piece(seg, t0, t1), p, q))

    ink = _Ink(segs)
    kept: list[_Piece] = []
    verdict: dict[int, int] = {}  # outlines nothing crosses: 1 stays as it is, -1 stays the other way round, 0 goes
    whole: list[Contour] = []
    for piece in pieces:
        n = owners[piece.src]
        if n in verdict:
            continue
        m, d = _at(piece.seg, 0.5), _slope(piece.seg, 0.5)
        size = math.hypot(*d) or 1.0
        e = min(ASIDE, 0.04 * _length(piece.seg)) / size
        left = ink.around((m[0] - d[1] * e, m[1] + d[0] * e)) != 0
        right = ink.around((m[0] + d[1] * e, m[1] - d[0] * e)) != 0
        side = 0 if left == right else (1 if right else -1)
        if n not in met:
            verdict[n] = side
            if side:
                whole.append(contours[n])
        elif side:
            kept.append(piece if side > 0 else piece.turned())

    unique: dict[tuple, _Piece] = {}  # strokes that share an edge give it twice
    for piece in kept:
        m = _at(piece.seg, 0.5)
        key = (piece.p, piece.q)
        same = next((k for k in unique if k[:2] == key and math.dist(k[2], m) < 2 * SNAP), None)
        if same is None:
            unique[(*key, m)] = piece
    out: dict[int, list[_Piece]] = defaultdict(list)
    for piece in unique.values():
        out[piece.p].append(piece)

    welded: list[Contour] = []
    while any(out.values()):
        first = next(ps for ps in out.values() if ps).pop()
        path = [first]
        while path[-1].q != first.p:
            here = path[-1]
            choices = out[here.q]
            if not choices:
                x, y = corners.points[here.q]
                raise ValueError(f"the border breaks off at ({x:.2f}, {y:.2f})")
            if len(choices) > 1:  # two shapes that touch in a corner: stay with the one we came along
                back = _leaves(here.turned())
                choices.sort(key=lambda c: (_leaves(c) - back) % (2 * math.pi), reverse=True)
            path.append(choices.pop())
        contour = _close(path, segs)
        if contour and abs(_contour_signed_area(contour)) >= SPECK:
            welded.append(contour)
    return whole + welded


def _close(path: list[_Piece], segs: Sequence[Seg]) -> Contour | None:
    """The pieces as one outline. What was one line or curve before is one again."""
    joined = True
    while joined and len(path) > 2:
        joined = False
        for i in range(len(path)):
            a, b = path[i - 1], path[i]
            if a.src == b.src and a.src >= 0 and abs(a.t1 - b.t0) < 1e-9 and (a.t1 - a.t0) * (b.t1 - b.t0) > 0:
                t0, t1 = a.t0, b.t1
                seg = _sub_piece(segs[a.src], min(t0, t1), max(t0, t1))
                one = _Piece(a.src, t0, t1, seg if t1 > t0 else tuple(reversed(seg)), a.p, b.q)
            elif len(a.seg) == 2 and len(b.seg) == 2 and _straight(a.seg[0], b.seg[0], b.seg[1]):
                one = _Piece(-1, 0.0, 1.0, (a.seg[0], b.seg[1]), a.p, b.q)
            else:
                continue
            path = [p for k, p in enumerate(path) if k not in (i, (i - 1) % len(path))]
            path.insert(i - 1 if i else len(path), one)
            joined = True
            break
    if len(path) < 2 or (len(path) == 2 and all(len(p.seg) == 2 for p in path)):
        return None
    start = path[0].seg[0]
    contour: Contour = [("M", start)]
    for k, piece in enumerate(path):
        end = path[k + 1].seg[0] if k + 1 < len(path) else start
        if len(piece.seg) == 2:
            if k + 1 < len(path):
                contour.append(("L", end))
        else:
            contour.append(("C", piece.seg[1], piece.seg[2], end))
    contour.append(("Z",))
    return contour


def _straight(p: Point, q: Point, r: Point) -> bool:
    """Whether the corner q on the way from p to r is none."""
    dx, dy = r[0] - p[0], r[1] - p[1]
    n = math.hypot(dx, dy)
    if n < 1e-9:
        return False
    along = ((q[0] - p[0]) * dx + (q[1] - p[1]) * dy) / n
    return abs((q[0] - p[0]) * dy - (q[1] - p[1]) * dx) / n < 0.02 and 0.0 < along < n
