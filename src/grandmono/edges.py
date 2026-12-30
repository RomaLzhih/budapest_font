"""Strokes drawn from their two edges: what the letters of Budapest and Prague are made of.

London, Paris, Milan and Copenhagen go one step further and draw whole letters as one outline: see nodes.py.

An edge is a list of nodes (x, y, direction in degrees). Between two nodes runs
one cubic whose handles point to where the two tangents cross. How far they
reach is the squareness: 1.0 gives an ellipse, more leans towards a square.
Outlines are never offset, sampled or fitted, so curves keep few points and no
facets.
"""

from __future__ import annotations

import math
from typing import Sequence

from grandmono.clipping import Plane, clip_contour
from grandmono.drawing import GlyphCanvas, Point
from grandmono.metrics import StyleConfig

Node = tuple  # x, y, direction of travel in degrees (None: a plain corner)[, squareness up to the next node]
Path = tuple[Point, list]  # start point, commands ("L", p) / ("C", c1, c2, p)


# ----------------------------------------------------------------------
# vectors
# ----------------------------------------------------------------------


def add(a: Point, b: Point, k: float = 1.0) -> Point:
    return (a[0] + b[0] * k, a[1] + b[1] * k)


def sub(a: Point, b: Point) -> Point:
    return (a[0] - b[0], a[1] - b[1])


def unit(a: Point) -> Point:
    d = math.hypot(*a) or 1.0
    return (a[0] / d, a[1] / d)


def polar(deg: float, r: float = 1.0) -> Point:
    return (math.cos(math.radians(deg)) * r, math.sin(math.radians(deg)) * r)


def lerp(a: Point, b: Point, t: float) -> Point:
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def cross_lines(p: Point, d: Point, q: Point, e: Point) -> tuple[Point | None, float, float]:
    """Where the lines p + t*d and q + u*e meet, with t and u; (None, 0, 0) if they are parallel."""
    den = d[0] * e[1] - d[1] * e[0]
    if abs(den) < 1e-9:
        return None, 0.0, 0.0
    t = ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / den
    u = ((q[0] - p[0]) * d[1] - (q[1] - p[1]) * d[0]) / den
    return (p[0] + d[0] * t, p[1] + d[1] * t), t, u


def level_width(p: Point, q: Point, t: float) -> float:
    """Width, measured level, of a straight stroke of thickness t running from p to q."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    return t * math.hypot(dx, dy) / abs(dy)


# ----------------------------------------------------------------------
# edges
# ----------------------------------------------------------------------


def segment(a: Node, b: Node, square: float = 1.0) -> tuple:
    """One cubic, or a line, from node a to node b."""
    p, q = a[:2], b[:2]
    if a[2] is None or b[2] is None:
        return ("L", q)
    if len(a) > 3 and a[3]:
        square = a[3]
    d, e = polar(a[2]), polar(b[2])
    turn = abs((b[2] - a[2] + 180) % 360 - 180)
    chord = sub(q, p)
    if turn < 1.0 and abs(d[0] * chord[1] - d[1] * chord[0]) < 0.5:
        return ("L", q)
    x, t, u = cross_lines(p, d, q, e)
    if x is None or t <= 0 or u >= 0:  # an S-bend: the tangents do not meet ahead
        reach = math.hypot(*chord) * 0.36 * square
        return ("C", add(p, d, reach), add(q, e, -reach), q)
    # the share of the way to the crossing that would draw a circular arc for this turn
    th = math.radians(max(turn, 2.0))
    k = min((4 / 3) * math.tan(th / 4) / math.tan(th / 2) * square, 0.97)
    return ("C", lerp(p, x, k), lerp(q, x, k), q)


def edge(nodes: Sequence[Node], square: float = 1.0) -> list:
    return [segment(a, b, square) for a, b in zip(nodes, nodes[1:])]


def root(n: Node, way: int = -1, depth: float = 44.0) -> Node:
    """Where a stroke that touches a stem's edge at node n starts (way -1) or ends (way 1) inside the stem."""
    d = polar(n[2])
    k = way * depth / abs(d[0])
    return (n[0] + d[0] * k, n[1] + d[1] * k, n[2])


def reverse(path: Path) -> Path:
    """The same open path walked backwards."""
    start, cmds = path
    pts = [start] + [c[-1] for c in cmds]
    out = []
    for i in range(len(cmds) - 1, -1, -1):
        c = cmds[i]
        out.append(("L", pts[i]) if c[0] == "L" else ("C", c[2], c[1], pts[i]))
    return pts[-1], out


def outline(g: GlyphCanvas, start: Point, cmds: list, hole: bool = False, clip: Sequence[Plane] = ()) -> None:
    """Close a path and add it to the glyph, after cutting it with the half planes in `clip`."""
    contour = [("M", start), *cmds, ("Z",)]
    for plane in clip:
        contour = clip_contour(contour, *plane)
        if contour is None:
            return
    g.add_contour(contour, hole=hole)


def _curve_points(p: Point, c: tuple, n: int) -> list[Point]:
    out = [p]
    for i in range(1, n + 1):
        t = i / n
        u = 1 - t
        out.append(tuple(
            u**3 * p[j] + 3 * u * u * t * c[1][j] + 3 * u * t * t * c[2][j] + t**3 * c[3][j] for j in (0, 1)
        ))
    return out


def inner_square(oa: Node, ob: Node, ia: Node, ib: Node, square: float, thickness: float, around=(4,)) -> float:
    """Squareness of the inner quarter ia-ib that leaves `thickness` half way round the outer quarter oa-ob.

    around: the eighths of the outer quarter to look at; the thinnest place among them gets the thickness.
    """
    outer = _curve_points(oa[:2], segment(oa, ob, square), 8)
    outer = [outer[i] for i in around]
    lo, hi = 0.45, 1.60
    for _ in range(30):
        k = (lo + hi) / 2
        inner = _curve_points(ia[:2], segment(ia[:3], ib[:3], k), 48)
        if min(math.dist(p, q) for p in outer for q in inner) > thickness:
            lo = k
        else:
            hi = k
    return (lo + hi) / 2


def chevron(g: GlyphCanvas, tip: Point, a: Point, b: Point, t: float, upright: bool) -> None:
    """Two strokes of thickness t that meet at `tip` in a sharp mitre and end at a and b: < > ^.

    `tip` is where their middle lines meet; the point of the outline lies beyond it. upright: the free
    ends are cut upright, otherwise level.
    """
    def sides(end, other):
        """(outer, inner) edge of the stroke to `end`: a point and the direction."""
        d = (end[0] - tip[0], end[1] - tip[1])
        k = t / 2 / math.hypot(*d)
        n = (-d[1] * k, d[0] * k)
        if n[0] * (other[0] - tip[0]) + n[1] * (other[1] - tip[1]) > 0:
            n = (-n[0], -n[1])
        return ((tip[0] + n[0], tip[1] + n[1]), d), ((tip[0] - n[0], tip[1] - n[1]), d)

    cross = (0.0, 1.0) if upright else (1.0, 0.0)
    (ao, ai), (bo, bi) = sides(a, b), sides(b, a)
    corners = [(ao, bo), (ao, (a, cross)), (ai, (a, cross)), (ai, bi), (bi, (b, cross)), (bo, (b, cross))]
    g.polygon([cross_lines(*one, *two)[0] for one, two in corners])


class Cap:
    """A path from one edge of a stroke to the other that closes its end in place of a straight cut."""

    def __init__(self, start: Point, cmds: list):
        self.start, self.cmds, self.end = start, cmds, cmds[-1][-1]

    @classmethod
    def around(cls, points: Sequence[Point]) -> "Cap":
        """A cap that runs straight from point to point."""
        return cls(points[0], [("L", q) for q in points[1:]])

    def between(self, a: Node, b: Node) -> "Cap":
        """The cap walked from the edge that node a is on to the edge that node b is on."""
        if abs(self.start[0] - a[0]) + abs(self.end[0] - b[0]) <= abs(self.start[0] - b[0]) + abs(self.end[0] - a[0]):
            return self
        return Cap(*reverse((self.start, self.cmds)))


# ----------------------------------------------------------------------
# strokes
# ----------------------------------------------------------------------


class Tool:
    """The numbers of one style, and the strokes that every cutting tool and pen can make."""

    square = 1.0  # squareness of its curves where a stroke names none

    def __init__(self, s: StyleConfig):
        self.s = s
        self.bold = s.is_bold
        self.W, self.c = float(s.advance), s.cx
        self.v, self.h = s.v_stem, s.h_stem
        self.mean = (self.v + self.h) / 2  # thickness of a round where it runs neither level nor upright
        self.xh, self.cap = float(s.x_height), float(s.cap_height)
        self.asc, self.desc, self.ov = float(s.asc_height), float(s.desc_depth), float(s.overshoot)

    def pick(self, regular: float, bold: float) -> float:
        return bold if self.bold else regular

    def canvas(self) -> GlyphCanvas:
        return GlyphCanvas(self.s.advance)

    # ---- straight strokes ----------------------------------------------

    def quad(self, g, a, b, c, d, clip=()) -> None:
        """A straight stroke. a, b: corners of one end; c (next to b), d (next to a): of the other."""
        outline(g, a, [("L", d), ("L", c), ("L", b)], clip=clip)

    def diagonal(self, g, p, q, t, clip=()) -> None:
        """Slanted stroke of thickness t with level ends whose middles are p and q."""
        w = level_width(p, q, t) / 2
        self.quad(g, (p[0] - w, p[1]), (p[0] + w, p[1]), (q[0] + w, q[1]), (q[0] - w, q[1]), clip)

    def legs(self, xs, ys, ts, flat) -> list[tuple[Point, Point, float]]:
        """(middle of the start, middle of the end, level width) of every stroke that `zigzag` draws."""
        n, out = len(xs) - 1, []
        for i in range(n):
            w = ts[i]
            for _ in range(14):  # the level width depends on the slope, and the slope on the width
                a = xs[0] + w / 2 if i == 0 else xs[i] + flat / 2 - w / 2
                e = xs[n] - w / 2 if i == n - 1 else xs[i + 1] - flat / 2 + w / 2
                w = level_width((a, ys[i]), (e, ys[i + 1]), ts[i])
            out.append(((a, ys[i]), (e, ys[i + 1]), w))
        return out

    def zigzag(self, g, xs, ys, ts, flat, flip: float | None = None, foot: bool = False, head: Cap | None = None, tail: Cap | None = None) -> None:
        """One outline of straight strokes: v, w, A, M...

        xs: outer left corner, the middles of the flat vertices, outer right corner. ys: their heights.
        ts: thickness of each stroke. flip: turn the shape upside down inside [0, flip]. foot: Y, a stem
        under the only vertex, as wide as its flat. head, tail: close the start of the first stroke and
        the end of the last one in place of a level cut.
        """
        n = len(xs) - 1
        legs = self.legs(xs, ys, ts, flat)

        def side(i, k):
            p, q, w = legs[i]
            return (p[0] + k * w / 2, p[1]), sub(q, p)

        turn = (lambda p: (p[0], flip - p[1])) if flip is not None else (lambda p: p)
        upper, lower = [], []
        for i in range(1, n):
            low = ys[i] < ys[i - 1]
            tip = [(xs[i] - flat / 2, ys[i]), (xs[i] + flat / 2, ys[i])]
            notch = [cross_lines(*side(i - 1, 1), *side(i, -1))[0]]
            (lower if low else upper).extend(tip)
            (upper if low else lower).extend(notch)
        a, b = (xs[0], ys[0]), (xs[0] + legs[0][2], ys[0])
        c, d = (xs[n] - legs[-1][2], ys[n]), (xs[n], ys[n])
        if (ys[n] > ys[n - 1]) != (ys[0] > ys[1]):  # the last stroke ends on the other side: its right corner comes first
            c, d = d, c
        start, over = turn(a), [("L", turn(b))]
        if head:
            head = head.between(a, b)
            start, over = head.start, head.cmds
        last = [("L", turn(c)), ("L", turn(d))]
        if tail:
            tail = tail.between(c, d)
            last = [("L", tail.start), *tail.cmds]
        under = [("L", turn(p)) for p in reversed(lower)]
        if foot:
            under[1:1] = [("L", (xs[1] + flat / 2, 0.0)), ("L", (xs[1] - flat / 2, 0.0))]
        outline(g, start, over + [("L", turn(p)) for p in upper] + last + under)

    # ---- curved strokes ------------------------------------------------

    def band(self, g, one, two, fit=(), fit_one=(), square=None, head: Cap | None = None, foot: Cap | None = None, clip=()) -> None:
        """A stroke between two edges, both walked from its start to its end.

        fit: (node of `one`, node of `two`, thickness) of the quarters whose edge in `two` is
        fitted to that thickness, and where to measure it (see `inner_square`) if not half way
        round; fit_one: the same where the edge in `one` is the inner one.
        head, foot: caps in place of the straight cut at the start or the end. They also say
        where the two edges start or end.

        A stem and the curve it turns into are always one outline. Two outlines that only just
        meet come apart on screen, because a hinter moves each edge by itself.
        """
        square = self.square if square is None else square
        one, two = [tuple(n) for n in one], [tuple(n) for n in two]
        for quarters, outer, inner in ((fit, one, two), (fit_one, two, one)):
            for i, j, *thickness in quarters:
                if outer is two:
                    i, j = j, i
                sq = outer[i][3] if len(outer[i]) > 3 and outer[i][3] else square
                inner[j] = inner[j][:3] + (inner_square(outer[i], outer[i + 1], inner[j], inner[j + 1], sq, *thickness),)
        if head:
            head = head.between(two[0], one[0])
            two[0], one[0] = (*head.start, *two[0][2:]), (*head.end, *one[0][2:])
        if foot:
            foot = foot.between(one[-1], two[-1])
            one[-1], two[-1] = (*foot.start, *one[-1][2:]), (*foot.end, *two[-1][2:])
        b0, back = reverse((two[0][:2], edge(two, square)))
        over = foot.cmds if foot else [("L", b0)]
        outline(g, one[0][:2], edge(one, square) + over + back + (head.cmds if head else []), clip=clip)

    def trace(self, g, nodes, square=None, cut_start=False, cut_end=False, clip=()) -> None:
        """A stroke from its middle line. nodes: (x, y, direction, thickness); cut_*: end it upright instead of square."""
        square = self.square if square is None else square
        sides: list[list[Node]] = [[], []]
        for i, (x, y, a, w) in enumerate(nodes):
            upright = (i == 0 and cut_start) or (i == len(nodes) - 1 and cut_end)
            n = (0.0, w / 2 / math.cos(math.radians(a))) if upright else polar(a + 90, w / 2)
            sides[0].append((x + n[0], y + n[1], a))
            sides[1].append((x - n[0], y - n[1], a))
        for i, (p, q) in enumerate(zip(nodes, nodes[1:])):  # the inner edge of a turn follows the outer one
            turn = (q[2] - p[2] + 180) % 360 - 180
            if abs(turn) > 25:
                outer, inner = (sides[1], sides[0]) if turn > 0 else (sides[0], sides[1])
                k = inner_square(outer[i], outer[i + 1], inner[i], inner[i + 1], square, (p[3] + q[3]) / 2)
                inner[i] = (*inner[i][:3], k)
        self.band(g, sides[0], sides[1], square=square, clip=clip)
