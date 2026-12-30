"""Outlines drawn node by node, and ribbons that swell and thin along a curve.

`contour` closes a list of nodes into one outline, the way a letter is drawn in a
font editor. A node is

    (x, y)              a corner between two straight lines
    (x, y, a)           a smooth point, travelled in direction a (degrees, 0 = right, 90 = up)
    (x, y, (a, b))      a corner: the outline comes in along a and goes on along b;
                        None in place of either: a straight line on that side
    (..., k)            how the curve to the next node bends: a number is its squareness
                        (1.0 a quarter ellipse, more leans towards a square), a pair says how
                        far each handle reaches on the way to where the two tangents cross

`ribbon` draws a stroke from its middle line. Its nodes are (x, y, a, w): a may be None, then
the direction is the one that keeps the curve smooth (Hobby's rule, as in METAFONT), and w is
the thickness there. In between the thickness changes without a kink.

`beside` gives the other edge of a hairline, equally thick all the way even once the letter leans.
"""

from __future__ import annotations

import math
from functools import lru_cache
from typing import Sequence

from grandmono.clipping import _sub_piece
from grandmono.drawing import GlyphCanvas, Point
from grandmono.edges import add, cross_lines, lerp, outline, polar, reverse, sub
from grandmono.weld import crossings


def _angle(v: Point) -> float:
    return math.degrees(math.atan2(v[1], v[0]))


def _norm(a: float) -> float:
    """An angle between -180 and 180."""
    return (a + 180.0) % 360.0 - 180.0


def _velocity(theta: float, phi: float) -> float:
    """Hobby: how far a handle reaches, over the distance of its two points."""
    st, ct, sp, cp = math.sin(theta), math.cos(theta), math.sin(phi), math.cos(phi)
    top = 2 + math.sqrt(2) * (st - sp / 16) * (sp - st / 16) * (ct - cp)
    return top / (3 * (1 + (math.sqrt(5) - 1) / 2 * ct + (3 - math.sqrt(5)) / 2 * cp))


def curve(p: Point, q: Point, a: float | None, b: float | None, k=None) -> tuple:
    """The line or cubic from p, left in direction a, to q, reached in direction b."""
    if a is None or b is None:
        return ("L", q)
    d, e, chord = polar(a), polar(b), sub(q, p)
    length, turn = math.hypot(*chord), abs(_norm(b - a))
    if length < 1e-6:
        return ("L", q)
    if turn < 0.6 and abs(d[0] * chord[1] - d[1] * chord[0]) < 0.4 and d[0] * chord[0] + d[1] * chord[1] > 0:
        return ("L", q)
    x, t, u = cross_lines(p, d, q, e)
    if x is not None and t > 0 and u < 0 and turn < 172.0:
        th = math.radians(max(turn, 2.0))
        base = (4 / 3) * math.tan(th / 4) / math.tan(th / 2)
        if isinstance(k, tuple):
            ka, kb = k
        else:
            ka = kb = min(base * (1.0 if k is None else k), 0.98)
        return ("C", lerp(p, x, ka), lerp(q, x, kb), q)
    if isinstance(k, tuple):  # the tangents do not meet ahead: the pair counts in lengths of the chord
        return ("C", add(p, d, k[0] * length), add(q, e, -k[1] * length), q)
    c, scale = _angle(chord), 1.0 if k is None else k
    theta, phi = math.radians(_norm(a - c)), math.radians(_norm(c - b))
    ra, rb = min(_velocity(theta, phi), 1.6), min(_velocity(phi, theta), 1.6)
    return ("C", add(p, d, ra * length * scale), add(q, e, -rb * length * scale), q)


def _sides(n) -> tuple[float | None, float | None]:
    """(direction in, direction out) of a node."""
    if len(n) < 3 or n[2] is None:
        return None, None
    return n[2] if isinstance(n[2], tuple) else (n[2], n[2])


def commands(nodes: Sequence[tuple], closed: bool = True) -> list:
    out = []
    pairs = list(zip(nodes, nodes[1:])) + ([(nodes[-1], nodes[0])] if closed else [])
    for p, q in pairs:
        cmd = curve(p[:2], q[:2], _sides(p)[1], _sides(q)[0], p[3] if len(p) > 3 else None)
        if cmd[0] == "L" and math.dist(p[:2], q[:2]) < 1e-6:
            continue
        out.append(cmd)
    return out


def contour(g: GlyphCanvas, nodes: Sequence[tuple], hole: bool = False) -> None:
    """One closed outline."""
    outline(g, nodes[0][:2], commands(nodes), hole)


# ----------------------------------------------------------------------
# lists of nodes, moved, mirrored and walked backwards
# ----------------------------------------------------------------------


def _map(nodes, point, angle) -> list[tuple]:
    out = []
    for n in nodes:
        if len(n) > 2 and n[2] is not None:
            a = n[2]
            a = tuple(None if x is None else angle(x) for x in a) if isinstance(a, tuple) else angle(a)
            out.append((*point(n[:2]), a, *n[3:]))
        else:
            out.append((*point(n[:2]), *n[2:]))
    return out


def moved(nodes, dx: float = 0.0, dy: float = 0.0) -> list[tuple]:
    return _map(nodes, lambda p: (p[0] + dx, p[1] + dy), lambda a: a)


def mirrored(nodes, x: float) -> list[tuple]:
    """Left and right swapped about the upright line at x. The outline then runs the other way round."""
    return _map(nodes, lambda p: (2 * x - p[0], p[1]), lambda a: 180.0 - a)


def flipped(nodes, y: float) -> list[tuple]:
    """Top and bottom swapped about the level line at y."""
    return _map(nodes, lambda p: (p[0], 2 * y - p[1]), lambda a: -a)


def turned(nodes, x: float, y: float) -> list[tuple]:
    """Turned by 180 degrees about (x, y)."""
    return _map(nodes, lambda p: (2 * x - p[0], 2 * y - p[1]), lambda a: a + 180.0)


def backwards(nodes) -> list[tuple]:
    """The same nodes walked from the last to the first."""
    out, n = [], len(nodes)
    for i in range(n - 1, -1, -1):
        node = nodes[i]
        a, b = _sides(node)
        flip = lambda v: None if v is None else v + 180.0  # noqa: E731
        k = nodes[i - 1][3] if i > 0 and len(nodes[i - 1]) > 3 else None
        k = (k[1], k[0]) if isinstance(k, tuple) else k
        out.append((node[0], node[1], (flip(b), flip(a))) + ((k,) if k is not None else ()))
    return out


def _node(p: Point, seg: tuple) -> tuple[float | None, tuple | None]:
    """Direction and handles with which a line or curve leaves p, as a node says them."""
    if len(seg) == 2:
        return None, None
    a, b, chord = _angle(sub(seg[1], p)), _angle(sub(seg[3], seg[2])), math.dist(p, seg[3])
    x, t, u = cross_lines(p, polar(a), seg[3], polar(b))
    if x is not None and t > 0 and u < 0 and abs(_norm(b - a)) < 172.0:
        return a, (math.dist(p, seg[1]) / t, math.dist(seg[3], seg[2]) / -u)
    return a, (math.dist(p, seg[1]) / chord, math.dist(seg[3], seg[2]) / chord)


def joined(one: Sequence[tuple], two: Sequence[tuple]) -> list[tuple]:
    """Along the edge `one` until it meets the edge `two`, then along that one: a sharp corner where two strokes part."""
    runs = []
    for nodes in (one, two):
        run = []
        for p, q in zip(nodes, nodes[1:]):
            c = curve(p[:2], q[:2], _sides(p)[1], _sides(q)[0], p[3] if len(p) > 3 else None)
            run.append((tuple(p[:2]), *c[1:]))
        runs.append(run)
    for i, a in enumerate(runs[0]):
        met = [(t, j, u) for j, b in enumerate(runs[1]) for t, u in crossings(a, b)]
        if met:
            t, j, u = min(met)
            break
    else:
        raise ValueError(f"the edges from {one[0][:2]} and {two[0][:2]} do not meet")
    head, tail = _sub_piece(a, 0.0, t), _sub_piece(runs[1][j], u, 1.0)
    out, back = _node(head[0], head)
    into = _angle(sub(head[-1], head[-2])) if len(head) == 4 else None
    on, k = _node(tail[0], tail)
    start = one[i]
    first = (*start[:2], (_sides(start)[0], out)) + ((back,) if back else ())
    corner = (*head[-1], (into, on)) + ((k,) if k else ())
    return [*one[:i], first, corner, *two[j + 1:]]


def arc(cx: float, cy: float, r: float, start: float, end: float, ry: float | None = None, k=None) -> list[tuple]:
    """Nodes on a circle (or ellipse) from the angle start to the angle end; clockwise if end is smaller."""
    ry = r if ry is None else ry
    way = 1 if end > start else -1
    stops, a = [start], start
    while True:
        nxt = (math.floor(a / 90.0 + 1e-6) + 1) * 90.0 if way > 0 else (math.ceil(a / 90.0 - 1e-6) - 1) * 90.0
        if (end - nxt) * way <= 12.0:
            break
        if (nxt - start) * way >= 12.0:
            stops.append(nxt)
        a = nxt
    stops.append(end)
    out = []
    for t in stops:
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
        d = _angle((-s * r * way, c * ry * way))
        out.append((cx + c * r, cy + s * ry, d) + ((k,) if k is not None else ()))
    return out


@lru_cache(maxsize=4096)
def _beside(p: Point, q: Point, a: float, b: float, k, t0: float, t1: float, side: int, slant: float, stop: float | None):
    run = curve(p, q, a, b, k)
    n, pts = 24, []
    for i in range(n + 1):
        u = i / n
        o, d = (cubic_at(p, run[1:], u), _d1(p, run[1:], u)) if run[0] == "C" else (lerp(p, q, u), sub(q, p))
        d = (d[0] + slant * d[1], d[1])
        w, m = t0 + (t1 - t0) * u, math.hypot(*d) or 1.0
        x, y = o[0] + slant * o[1] - side * d[1] / m * w, o[1] + side * d[0] / m * w
        pts.append((x - slant * y, y))
    p0, q0, a0 = pts[0], pts[-1], a
    if stop is not None:  # its start lies on the upright line at stop
        cross = next((i for i in range(n) if (pts[i][0] - stop) * (pts[i + 1][0] - stop) <= 0 and pts[i] != pts[i + 1]), None)
        if cross is None:
            p0 = (stop, p0[1] + (stop - p0[0]) * math.tan(math.radians(a)))
        else:
            (x0, y0), (x1, y1) = pts[cross], pts[cross + 1]
            p0 = (stop, y0 + (y1 - y0) * (stop - x0) / ((x1 - x0) or 1e-9))
            a0, pts = _angle(sub((x1, y1), (x0, y0))), [p0, *pts[cross + 1:]]

    def off(ka: float, kb: float) -> float:
        c = curve(p0, q0, a0, b, (ka, kb))
        if c[0] == "L":
            return 0.0
        line, worst = [cubic_at(p0, c[1:], i / 48) for i in range(49)], 0.0
        for x, y in pts[1:-1]:
            best = 1e9
            for (x0, y0), (x1, y1) in zip(line, line[1:]):
                dx, dy = x1 - x0, y1 - y0
                s = min(max(((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy or 1e-9), 0.0), 1.0)
                best = min(best, (x0 + s * dx - x) ** 2 + (y0 + s * dy - y) ** 2)
            worst += best
        return worst

    ka, kb, step = 0.55, 0.55, 0.16
    best = off(ka, kb)
    while step > 0.004:
        for da, db in ((step, 0), (-step, 0), (0, step), (0, -step), (step, -step), (-step, step), (step, step), (-step, -step)):
            na, nb = ka + da, kb + db
            if 0.04 < na < 0.98 and 0.04 < nb < 0.98 and (e := off(na, nb)) < best:
                ka, kb, best = na, nb, e
                break
        else:
            step /= 2
    return p0, q0, a0, (ka, kb)


def beside(p: Point, q: Point, a: float, b: float, k, t0: float, t1: float, side: int, slant: float = 0.0, stop: float | None = None) -> list[tuple]:
    """The other edge of a hairline, one edge of which runs from p to q: two nodes.

    t0, t1: how thick the hairline is at both ends once the letter leans by slant (a tangent). side: 1, the other
    edge lies on the left, -1 on the right. stop: the x at which it starts, on the edge of a stem.
    """
    p0, q0, a0, pair = _beside(tuple(p), tuple(q), float(a), float(b), k, t0, t1, side, slant, stop)
    return [(*p0, a0, pair), (*q0, b)]


def part(p: Point, q: Point, a: float, b: float, k, u: float) -> list[tuple]:
    """The last part of a curve, from the parameter u on: two nodes."""
    c = curve(p, q, a, b, k)
    if c[0] == "L":
        return [(*lerp(p, q, u), a, k), (*q, b)]
    c1, c2, _ = c[1:]
    ab, bc, cd = lerp(p, c1, u), lerp(c1, c2, u), lerp(c2, q, u)
    x, y = lerp(ab, bc, u), lerp(bc, cd, u)
    m = lerp(x, y, u)
    d, e, chord = sub(y, m), sub(q, cd), math.dist(m, q)
    o, t, s = cross_lines(m, d, q, e)
    if o is not None and t > 0 and s < 0:
        pair = (math.dist(y, m) / math.dist(o, m), math.dist(cd, q) / math.dist(o, q))
    else:
        pair = (math.dist(y, m) / chord, math.dist(cd, q) / chord)
    return [(*m, _angle(d), pair), (*q, b)]


def ball(where: str, x: float, y: float, r: float, touch: float, at: float, out: float) -> list[tuple]:
    """The ball at the end of a stroke, from the stroke's outer edge around to its inner one.

    where: "tr", "tl", "bl" or "br", the end of the stroke it hangs on. The angles are meant for "tr":
    touch, where on the ball the outer edge arrives; at, where the inner edge leaves it, in direction out.
    """
    nodes = arc(0.0, 0.0, r, touch, at - 360.0)
    last = nodes[-1]
    nodes[-1] = (last[0], last[1], (last[2], out))
    if where == "tl":
        nodes = mirrored(nodes, 0.0)
    elif where == "bl":
        nodes = turned(nodes, 0.0, 0.0)
    elif where == "br":
        nodes = flipped(nodes, 0.0)
    return [(n[0] + x, n[1] + y, *n[2:]) for n in nodes]


def slanting_bar(g: GlyphCanvas, x: float, y: float, half: float, t: float, slope: float = 0.42) -> None:
    """A short bar about (x, y), t thick, that rises to the right and is cut upright at both ends: the one through ð."""
    a, b, d = x - half, x + half, t * math.hypot(1.0, slope) / 2
    g.polygon([(a, y - half * slope - d), (a, y - half * slope + d), (b, y + half * slope + d), (b, y + half * slope - d)])


def oval(g: GlyphCanvas, x0: float, x1: float, y0: float, y1: float, k=1.0, hole: bool = False) -> None:
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    contour(g, [(cx, y1, 0, k), (x1, cy, -90, k), (cx, y0, 180, k), (x0, cy, 90, k)], hole)


# ----------------------------------------------------------------------
# straight strokes
# ----------------------------------------------------------------------


class Bar:
    """A straight stroke, upright or slanted: where its two edges are at every height."""

    def __init__(self, xl: float, xr: float, slope: float = 0.0, y0: float = 0.0):
        self.xl, self.xr, self.slope, self.y0 = xl, xr, slope, y0
        self.up = math.degrees(math.atan2(1.0, slope))
        self.down = self.up - 180.0

    def left(self, y: float) -> float:
        return self.xl + self.slope * (y - self.y0)

    def right(self, y: float) -> float:
        return self.xr + self.slope * (y - self.y0)

    @classmethod
    def between(cls, p, q, t: float) -> "Bar":
        """A stroke of thickness t whose middle runs from p to q."""
        k = (q[0] - p[0]) / (q[1] - p[1])
        w = t * math.hypot(1.0, k)
        return cls(p[0] - w / 2, p[0] + w / 2, k, p[1])

    @classmethod
    def from_ends(cls, p, q, w: float) -> "Bar":
        """A stroke that is w wide, measured level, and whose middle runs from p to q."""
        return cls(p[0] - w / 2, p[0] + w / 2, (q[0] - p[0]) / (q[1] - p[1]), p[1])


def meet(a: Bar, side_a: str, b: Bar, side_b: str) -> tuple[float, float]:
    """Where an edge of one stroke crosses an edge of another."""
    xa, xb = getattr(a, side_a), getattr(b, side_b)
    y = (xb(0.0) - xa(0.0)) / (a.slope - b.slope)
    return xa(y), y


# ----------------------------------------------------------------------
# ribbons
# ----------------------------------------------------------------------


def _solve(m: list[list[float]], r: list[float]) -> list[float]:
    n = len(r)
    m = [row[:] + [r[i]] for i, row in enumerate(m)]
    for i in range(n):
        p = max(range(i, n), key=lambda j: abs(m[j][i]))
        m[i], m[p] = m[p], m[i]
        for j in range(i + 1, n):
            f = m[j][i] / m[i][i]
            for c in range(i, n + 1):
                m[j][c] -= f * m[i][c]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (m[i][n] - sum(m[i][c] * x[c] for c in range(i + 1, n))) / m[i][i]
    return x


def directions(pts: Sequence[Point], given: Sequence[float | None]) -> list[float]:
    """Hobby's rule: the directions that make the curve through pts bend as evenly as it can."""
    out = list(given)
    n = len(pts)
    fixed = [i for i in range(n) if given[i] is not None]
    for lo, hi in zip([0] + fixed, fixed + [n - 1]):
        if hi - lo < 1 or (hi - lo == 1 and given[lo] is not None and given[hi] is not None):
            continue
        idx = list(range(lo, hi + 1))
        chords = [sub(pts[i + 1], pts[i]) for i in idx[:-1]]
        ang, dist = [_angle(c) for c in chords], [math.hypot(*c) for c in chords]
        m, r = [], []
        k = len(idx)
        for j in range(k):
            row, rhs = [0.0] * k, 0.0
            psi = lambda i: math.radians(_norm(ang[i] - ang[i - 1])) if 0 < i < k - 1 else 0.0  # noqa: E731
            if j == 0:
                if given[lo] is not None:
                    row[0], rhs = 1.0, math.radians(_norm(given[lo] - ang[0]))
                else:  # the end bends like the rest
                    row[0], row[1], rhs = 1.0, 1.0, -psi(1)
            elif j == k - 1:
                if given[hi] is not None:
                    row[j], rhs = 1.0, math.radians(_norm(given[hi] - ang[-1]))
                else:
                    row[j - 1], row[j], rhs = 1.0, 1.0, 0.0
            else:
                row[j - 1], row[j], row[j + 1] = 1 / dist[j - 1], 2 / dist[j - 1] + 2 / dist[j], 1 / dist[j]
                rhs = -2 * psi(j) / dist[j - 1] - psi(j + 1) / dist[j]
            m.append(row)
            r.append(rhs)
        for j, th in enumerate(_solve(m, r)):
            if out[idx[j]] is None:
                out[idx[j]] = (ang[j] if j < k - 1 else ang[-1]) + math.degrees(th)
    return out


def cubic_at(p, c, t):
    u = 1 - t
    return tuple(u**3 * p[j] + 3 * u * u * t * c[0][j] + 3 * u * t * t * c[1][j] + t**3 * c[2][j] for j in (0, 1))


def _d1(p, c, t):
    u = 1 - t
    return tuple(3 * u * u * (c[0][j] - p[j]) + 6 * u * t * (c[1][j] - c[0][j]) + 3 * t * t * (c[2][j] - c[1][j]) for j in (0, 1))


def _d2(p, c, t):
    return tuple(6 * (1 - t) * (c[1][j] - 2 * c[0][j] + p[j]) + 6 * t * (c[2][j] - 2 * c[1][j] + c[0][j]) for j in (0, 1))


def _slopes(s: list[float], w: list[float]) -> list[float]:
    """Slopes of the thickness at the nodes: it never swells beyond what the nodes say."""
    n = len(s)
    if n == 1:
        return [0.0]
    d = [(w[i + 1] - w[i]) / max(s[i + 1] - s[i], 1e-6) for i in range(n - 1)]
    m = [0.0] * n
    for i in range(1, n - 1):
        if d[i - 1] * d[i] > 0:
            h0, h1 = s[i] - s[i - 1], s[i + 1] - s[i]
            w1, w2 = 2 * h1 + h0, h1 + 2 * h0
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    m[0] = 0.0 if n > 2 and d[0] * d[1] <= 0 else d[0]
    m[-1] = 0.0 if n > 2 and d[-1] * d[-2] <= 0 else d[-1]
    return m


class Ribbon:
    """The two edges of a stroke given by its middle line; `one` lies on its left, `two` on its right."""

    def __init__(self, nodes: Sequence[tuple], split: int = 2):
        pts, given = [tuple(n[:2]) for n in nodes], [n[2] for n in nodes]
        ws = [n[3] for n in nodes]
        ks = [n[4] if len(n) > 4 else None for n in nodes]
        dirs = directions(pts, given)
        segs, length = [], [0.0]
        for i in range(len(pts) - 1):
            c = curve(pts[i], pts[i + 1], dirs[i], dirs[i + 1], ks[i])
            if c[0] == "L":
                c = ("C", lerp(pts[i], pts[i + 1], 1 / 3), lerp(pts[i], pts[i + 1], 2 / 3), pts[i + 1])
            segs.append((pts[i], c[1:]))
            sample = [cubic_at(pts[i], c[1:], j / 24) for j in range(25)]
            length.append(length[-1] + sum(math.dist(a, b) for a, b in zip(sample, sample[1:])))
        m = _slopes(length, ws)
        self.pts, self.ws = pts, ws
        edges = ([], [])  # per side: (point, derivative by t) at both ends of every piece
        for i, (p, c) in enumerate(segs):
            total = max(length[i + 1] - length[i], 1e-6)

            def at(t):
                n = 16
                sample = [cubic_at(p, c, t * j / n) for j in range(n + 1)] if t > 0 else [p]
                s = sum(math.dist(a, b) for a, b in zip(sample, sample[1:]))
                x = min(s / total, 1.0)
                w0, w1, m0, m1 = ws[i], ws[i + 1], m[i] * total, m[i + 1] * total
                w = (2 * x**3 - 3 * x**2 + 1) * w0 + (x**3 - 2 * x**2 + x) * m0 + (3 * x**2 - 2 * x**3) * w1 + (x**3 - x**2) * m1
                dwx = (6 * x**2 - 6 * x) * w0 + (3 * x**2 - 4 * x + 1) * m0 + (6 * x - 6 * x**2) * w1 + (3 * x**2 - 2 * x) * m1
                d, dd = _d1(p, c, t), _d2(p, c, t)
                speed = math.hypot(*d) or 1e-6
                normal = (-d[1] / speed, d[0] / speed)
                bend = (d[0] * dd[1] - d[1] * dd[0]) / speed**3
                dw = dwx / total * speed
                q, res = cubic_at(p, c, t), []
                for side in (1, -1):
                    keep = 1 - side * bend * w / 2
                    res.append((
                        (q[0] + side * normal[0] * w / 2, q[1] + side * normal[1] * w / 2),
                        (d[0] * keep + side * normal[0] * dw / 2, d[1] * keep + side * normal[1] * dw / 2),
                    ))
                return res

            stops = [at(j / split) for j in range(split + 1)]
            for j in range(split):
                for side in (0, 1):
                    edges[side].append((stops[j][side], stops[j + 1][side], 1 / split))
        self.one, self.two = (self._path(e) for e in edges)

    @staticmethod
    def _path(pieces):
        cmds = []
        for (p, d), (q, e), h in pieces:
            cmds.append(("C", add(p, d, h / 3), add(q, e, -h / 3), q))
        return pieces[0][0][0], cmds


def _cut(path, at_end: bool, line: tuple[Point, float], thickness: float):
    """Move the end of an edge along its own direction onto a line (a point and its angle)."""
    start, cmds = path
    cmds = list(cmds)
    if at_end:
        c = cmds[-1]
        p, h = c[3], c[2]
        d = sub(p, h)
    else:
        c = cmds[0]
        p, h = start, c[1]
        d = sub(p, h)
    x, t, _ = cross_lines(p, d, line[0], polar(line[1]))
    if x is None or math.dist(x, p) > thickness * 1.6:
        return path
    if at_end:
        cmds[-1] = ("C", c[1], c[2], x) if t < 0 else ("C", c[1], c[2], p)
        if t >= 0 and math.dist(x, p) > 1e-6:
            cmds.append(("L", x))
        return start, cmds
    if t < 0:
        return x, cmds
    return x, ([("L", p)] if math.dist(x, p) > 1e-6 else []) + cmds


def ribbon(g: GlyphCanvas, nodes: Sequence[tuple], start=None, end=None, split: int = 2) -> None:
    """Draw a stroke along its middle line.

    start, end: None cuts it square; a number is the direction of the cut (0 level, 90 upright);
    a list of nodes is walked from the edge the outline arrives on to the edge it leaves on.
    """
    r = Ribbon(nodes, split)
    one, two = r.one, r.two
    if isinstance(end, (int, float)):
        line = (r.pts[-1], float(end))
        one, two = _cut(one, True, line, r.ws[-1]), _cut(two, True, line, r.ws[-1])
    if isinstance(start, (int, float)):
        line = (r.pts[0], float(start))
        one, two = _cut(one, False, line, r.ws[0]), _cut(two, False, line, r.ws[0])
    back0, back = reverse(two)

    def close(shape, a: Point, b: Point) -> list:
        if isinstance(shape, (list, tuple)):
            return commands([(*a, None), *shape, (*b, None)], closed=False)
        return [("L", b)] if math.dist(a, b) > 1e-6 else []

    outline(g, one[0], [*one[1], *close(end, one[1][-1][-1], back0), *back, *close(start, back[-1][-1], one[0])])
