"""Engraving kit of Budapest Mono Plaque: edges, spurs, and the numbers of each style.

A stroke is drawn from its two edges. An edge is a list of nodes (x, y,
direction in degrees); between two nodes runs one cubic whose handles point to
where the two tangents cross. How far they reach is the squareness: 1.0 gives
an ellipse, SQUARE leans the round letters towards a square. Outlines are
never offset or sampled, so curves keep few points and no facets.

Strokes do not end blunt. Every corner runs out into a fine spur, the way a
copperplate engraver closes a stroke.
"""

from __future__ import annotations

import math
from typing import Sequence

from budapest.beitie.kit import clip_contour
from budapest.drawing import GlyphCanvas
from budapest.metrics import StyleConfig

Point = tuple[float, float]
Node = tuple  # x, y, direction of travel in degrees (None: a plain corner)[, squareness up to the next node]
Path = tuple[Point, list]  # start point, commands ("L", p) / ("C", c1, c2, p)

SQUARE = 1.19  # squareness of the round letters
SPUR = 16.0  # how far the spur at a stroke's corner reaches out
CURVE_SPUR = 13.0  # the same at the end of a curved stroke


# ----------------------------------------------------------------------
# vectors
# ----------------------------------------------------------------------


def add(a: Point, b: Point, k: float = 1.0) -> Point:
    return (a[0] + b[0] * k, a[1] + b[1] * k)


def sub(a: Point, b: Point) -> Point:
    return (a[0] - b[0], a[1] - b[1])


def dot(a: Point, b: Point) -> float:
    return a[0] * b[0] + a[1] * b[1]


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


def _turned(n: Node) -> Node:
    """The node, walked through the other way."""
    return (n[0], n[1], None if n[2] is None else n[2] + 180)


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


def outline(g: GlyphCanvas, start: Point, cmds: list, hole: bool = False, clip: Sequence = ()) -> None:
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


def inner_square(oa: Node, ob: Node, ia: Node, ib: Node, square: float, thickness: float) -> float:
    """Squareness of the inner quarter ia-ib that leaves `thickness` half way round the outer quarter oa-ob."""
    middle = _curve_points(oa[:2], segment(oa, ob, square), 2)[1]
    lo, hi = 0.45, 1.60
    for _ in range(30):
        k = (lo + hi) / 2
        inner = _curve_points(ia[:2], segment(ia[:3], ib[:3], k), 48)
        if min(math.dist(middle, q) for q in inner) > thickness:
            lo = k
        else:
            hi = k
    return (lo + hi) / 2


# ----------------------------------------------------------------------
# finishes of a stroke's corner
# ----------------------------------------------------------------------

Finish = tuple[str, float] | None


class Corners(tuple):
    """The finishes of the two corners of a stroke's end."""


class Cap:
    """A path from one edge of a stem to the other that closes its end in place of a straight cut."""

    def __init__(self, start: Point, cmds: list):
        self.start, self.cmds, self.end = start, cmds, cmds[-1][-1]

    def between(self, a: Node, b: Node) -> "Cap":
        """The cap walked from the edge that node a is on to the edge that node b is on."""
        if abs(self.start[0] - a[0]) + abs(self.end[0] - b[0]) <= abs(self.start[0] - b[0]) + abs(self.end[0] - a[0]):
            return self
        return Cap(*reverse((self.start, self.cmds)))


def spur(reach: float = SPUR) -> Finish:
    """A fine point that swells out of the stroke's edge."""
    return ("spur", reach)


def slab(reach: float) -> Finish:
    """A flat foot as thick as a level stroke, with a spur on its tip (i, j, l, r, 1, I)."""
    return ("slab", reach)


SPURS = Corners((spur(), spur()))  # both corners of a stroke end: (left or lower, right or upper)
FINE = Corners((spur(11.0), spur(11.0)))  # for letters with many strokes: m, w, M, W


# ----------------------------------------------------------------------
# the graver
# ----------------------------------------------------------------------


class Graver:
    """The numbers of one Plaque style, and the strokes they make."""

    def __init__(self, s: StyleConfig):
        self.s = s
        self.bold = b = s.is_bold
        self.W, self.c = float(s.advance), s.cx
        self.v, self.h = s.v_stem, s.h_stem
        self.xh, self.cap = float(s.x_height), float(s.cap_height)
        self.asc, self.desc, self.ov = float(s.asc_height), float(s.desc_depth), float(s.overshoot)
        # Left edges inside the cell; the right ones mirror them.
        self.stem_x = 60.0 if not b else 50.0  # outer edge of a stem; its spurs reach SPUR further
        self.round_x = 46.0 if not b else 38.0
        self.m_x = 44.0 if not b else 36.0
        self.v_x = 48.0 if not b else 42.0  # tops of v, y, A, V, X, Y
        self.w_x = 42.0 if not b else 36.0
        self.z_x = 62.0 if not b else 55.0
        # Diagonals: the main and the secondary stroke, and the flat where two of them meet.
        self.thick, self.thin = self.v * 0.97, self.v * 0.93
        self.flat = 88.0 if not b else 114.0
        # Mean thickness of a round where it runs neither level nor upright.
        self.mean = (self.v + self.h) / 2

    def pick(self, regular: float, bold: float) -> float:
        return bold if self.bold else regular

    def canvas(self) -> GlyphCanvas:
        return GlyphCanvas(self.s.advance)

    # ---- straight strokes ----------------------------------------------

    def _corner(self, p: Point, out: Point, into: Point, finish: Finish) -> Path:
        """Path from the end line to the stroke's edge at the corner p.

        out: along the end line, away from the stroke. into: along the edge, into the stroke.
        """
        if finish is None:
            return p, []
        kind, r = finish
        if kind == "spur":
            high = 3.0 * r
            start, cmds, span = (r, 0.0), [("C", (r * 0.40, high * 0.10), (0.0, high * 0.42), (0.0, high))], r
        else:
            t = self.h * 0.98
            start, span = (r, 0.0), 0.0
            cmds = [("L", (r, t + 15.0)), ("C", (r - 4, t + 5), (r - 18, t), (r - 44, t)), ("L", (0.0, t))]
        up = (-out[1], out[0])
        if dot(up, into) < 0:
            up = (-up[0], -up[1])
        lean = sub((into[0] / dot(into, up), into[1] / dot(into, up)), up)

        def place(q: Point) -> Point:
            share = 1.0 - min(max(q[0] / span, 0.0), 1.0) if span > 0 else 1.0
            return add(add(add(p, out, q[0]), up, q[1]), lean, q[1] * share)

        return place(start), [(c[0], *(place(q) for q in c[1:])) for c in cmds]

    def quad(self, g, a, b, c, d, fa: Finish = None, fb: Finish = None, fc: Finish = None, fd: Finish = None, clip=()) -> None:
        """A straight stroke. a, b: corners of one end; c (next to b), d (next to a): of the other. f*: their finishes."""
        n1, n2 = unit(sub(a, b)), unit(sub(d, c))
        ad, bc = unit(sub(d, a)), unit(sub(c, b))
        back = lambda p: (-p[0], -p[1])  # noqa: E731
        pa = self._corner(a, n1, ad, fa)
        pb = self._corner(b, back(n1), bc, fb)
        pc = self._corner(c, back(n2), back(bc), fc)
        pd = self._corner(d, n2, back(ad), fd)
        d0, d_cmds = reverse(pd)
        b0, b_cmds = reverse(pb)
        outline(g, pa[0], pa[1] + [("L", d0)] + d_cmds + [("L", pc[0])] + pc[1] + [("L", b0)] + b_cmds, clip=clip)

    def stem(self, g, xl, xr, y0, y1, foot=None, head=None) -> None:
        """Upright stroke; foot, head: finishes of the (left, right) corner."""
        f, h = foot or (None, None), head or (None, None)
        self.quad(g, (xl, y0), (xr, y0), (xr, y1), (xl, y1), f[0], f[1], h[1], h[0])

    def bar(self, g, x0, x1, y0, y1, left=None, right=None) -> None:
        """Level stroke; left, right: finishes of the (lower, upper) corner."""
        l, r = left or (None, None), right or (None, None)
        self.quad(g, (x0, y0), (x0, y1), (x1, y1), (x1, y0), l[0], l[1], r[1], r[0])

    def diagonal(self, g, p, q, t, at_p=None, at_q=None, clip=()) -> None:
        """Slanted stroke with level ends whose middles are p and q; at_*: finishes (left, right)."""
        w = level_width(p, q, t) / 2
        fp, fq = at_p or (None, None), at_q or (None, None)
        self.quad(g, (p[0] - w, p[1]), (p[0] + w, p[1]), (q[0] + w, q[1]), (q[0] - w, q[1]), fp[0], fp[1], fq[1], fq[0], clip)

    def zigzag(self, g, xs, ys, ts, flat, ends=(None, None), flip: float | None = None, foot=None, cap: Cap | None = None) -> None:
        """One outline of straight strokes: v, w, A, M...

        xs: outer left corner, the middles of the flat vertices, outer right corner. ys: their heights.
        ts: thickness of each stroke. ends: finishes (left, right) of the first and the last stroke.
        flip: turn the shape upside down inside [0, flip]. foot: Y, a stem under the only vertex, with
        these finishes. cap: closes the start of the first stroke.
        """
        n = len(xs) - 1
        legs = []  # middle of the start, middle of the end, level width
        for i in range(n):
            w = ts[i]
            for _ in range(14):  # the level width depends on the slope, and the slope on the width
                a = xs[0] + w / 2 if i == 0 else xs[i] + flat / 2 - w / 2
                e = xs[n] - w / 2 if i == n - 1 else xs[i + 1] - flat / 2 + w / 2
                w = level_width((a, ys[i]), (e, ys[i + 1]), ts[i])
            legs.append(((a, ys[i]), (e, ys[i + 1]), w))

        def side(i, k):
            p, q, w = legs[i]
            return (p[0] + k * w / 2, p[1]), sub(q, p)

        turn = (lambda p: (p[0], flip - p[1])) if flip is not None else (lambda p: p)
        turn_dir = (lambda d: (d[0], -d[1])) if flip is not None else (lambda d: d)
        upper, lower = [], []
        for i in range(1, n):
            low = ys[i] < ys[i - 1]
            tip = [(xs[i] - flat / 2, ys[i]), (xs[i] + flat / 2, ys[i])]
            notch = [cross_lines(*side(i - 1, 1), *side(i, -1))[0]]
            (lower if low else upper).extend(tip)
            (upper if low else lower).extend(notch)
        first, last = legs[0], legs[-1]
        d0, d1 = unit(sub(first[1], first[0])), unit(sub(last[0], last[1]))
        f0, f1 = ends[0] or (None, None), ends[1] or (None, None)
        corner = lambda p, nx, d, f: self._corner(turn(p), (nx, 0.0), turn_dir(d), f)  # noqa: E731
        a = corner((xs[0], ys[0]), -1.0, d0, f0[0])
        b = corner((xs[0] + first[2], ys[0]), 1.0, d0, f0[1])
        c = corner((xs[n] - last[2], ys[n]), -1.0, d1, f1[0])
        d = corner((xs[n], ys[n]), 1.0, d1, f1[1])
        if (ys[n] > ys[n - 1]) != (ys[0] > ys[1]):  # the last stroke ends on the other side: its right corner comes first
            c, d = d, c
        c0, c_cmds = reverse(c)
        a0, a_cmds = reverse(a)
        start, over = a[0], [("L", b[0])] + b[1]
        if cap:
            cap = cap.between((xs[0], 0), (xs[0] + first[2], 0))
            start, over, a0, a_cmds = cap.start, cap.cmds, cap.start, []
        under = [("L", turn(p)) for p in reversed(lower)]
        if foot:
            r0, r_cmds = reverse(self._corner((xs[1] + flat / 2, 0.0), (1.0, 0.0), (0.0, 1.0), foot[1]))
            l0, l_cmds = self._corner((xs[1] - flat / 2, 0.0), (-1.0, 0.0), (0.0, 1.0), foot[0])
            under[1:1] = [("L", r0), *r_cmds, ("L", l0), *l_cmds]
        outline(
            g, start,
            over + [("L", turn(p)) for p in upper] + [("L", c0)] + c_cmds + [("L", d[0])] + d[1] + under + [("L", a0)] + a_cmds,
        )

    # ---- curved strokes ------------------------------------------------

    def band(self, g, one, two, fit=(), fit_one=(), spur_start=0, spur_end=0, square=SQUARE, head=None, foot=None, clip=()) -> None:
        """A stroke between two edges, both walked from its start to its end.

        fit: (node of `one`, node of `two`, thickness) of the quarters whose edge in `two` is
        fitted to that thickness; fit_one: the same where the edge in `one` is the inner one.
        spur_start, spur_end: 1 or 2, the edge that runs out into a spur at that end.
        head, foot: the stroke starts or ends as a stem. Either the finishes of its corners on
        (`one`, `two`), or a cap, which also says where the two edges start or end.

        A stem and the curve it turns into are always one outline. Two outlines that only just
        meet come apart on screen, because a hinter moves each edge by itself.
        """
        one, two = [tuple(n) for n in one], [tuple(n) for n in two]
        for quarters, outer, inner in ((fit, one, two), (fit_one, two, one)):
            for i, j, thickness in quarters:
                if outer is two:
                    i, j = j, i
                sq = outer[i][3] if len(outer[i]) > 3 and outer[i][3] else square
                inner[j] = inner[j][:3] + (inner_square(outer[i], outer[i + 1], inner[j], inner[j + 1], sq, thickness),)
        if isinstance(head, Cap):
            head = head.between(two[0], one[0])
            two[0], one[0] = (*head.start, *two[0][2:]), (*head.end, *one[0][2:])
        if isinstance(foot, Cap):
            foot = foot.between(one[-1], two[-1])
            one[-1], two[-1] = (*foot.start, *one[-1][2:]), (*foot.end, *two[-1][2:])
        ends = ((one, two), (two, one))
        paths: list[Path] = [(nodes[0][:2], edge(nodes, square)) for nodes in (one, two)]
        for k, (nodes, other) in enumerate(ends):
            if spur_end == k + 1:
                paths[k] = self._end_spur(paths[k], nodes[-1], other[-1])
            if spur_start == k + 1:
                paths[k] = reverse(self._end_spur(reverse(paths[k]), _turned(nodes[0]), other[0]))
            if isinstance(head, Corners):
                paths[k] = self._stem_end(paths[k], nodes[0], other[0], head[k])
            if isinstance(foot, Corners):
                paths[k] = reverse(self._stem_end(reverse(paths[k]), _turned(nodes[-1]), other[-1], foot[k]))
        (a0, a_cmds), (b0, b_cmds) = paths[0], reverse(paths[1])
        over = foot.cmds if isinstance(foot, Cap) else [("L", b0)]
        back = head.cmds if isinstance(head, Cap) else []
        outline(g, a0, a_cmds + over + b_cmds + back, clip=clip)

    def _stem_end(self, path: Path, node: Node, other: Node, finish: Finish) -> Path:
        """Finish the straight start of an edge the way `stem` finishes its corners."""
        start, cmds = self._corner(node[:2], unit(sub(node[:2], other[:2])), polar(node[2]), finish)
        return start, cmds + path[1]

    def trace(self, g, nodes, square=SQUARE, cut_start=False, cut_end=False, head=None, clip=()) -> None:
        """A stroke from its middle line. nodes: (x, y, direction, thickness); cut_*: end it upright instead of square."""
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
        self.band(g, sides[0], sides[1], square=square, head=head, clip=clip)

    @staticmethod
    def _end_spur(path: Path, end: Node, other: Node) -> Path:
        """Let the edge `path` run out into a small spur along the end face, away from `other`."""
        start, cmds = path
        away, along = unit(sub(end[:2], other[:2])), polar(end[2])
        tip = add(end[:2], away, CURVE_SPUR)
        last, p = cmds[-1], cmds[-2][-1] if len(cmds) > 1 else start
        pts, length, i = _curve_points(p, last, 80), 0.0, 80
        while i > 1 and length < 3.4 * CURVE_SPUR:
            length += math.dist(pts[i], pts[i - 1])
            i -= 1
        # split the last cubic there and swing the rest out to the tip
        k, q = i / 80, (p, last[1], last[2], last[3])
        a, b, e = (lerp(q[m], q[m + 1], k) for m in range(3))
        f = lerp(a, b, k)
        joint = lerp(f, lerp(b, e, k), k)
        z, reach = unit(sub(joint, f)), math.dist(tip, joint)
        swing = unit((along[0] * 0.5 + away[0] * 0.85, along[1] * 0.5 + away[1] * 0.85))
        return start, cmds[:-1] + [("C", a, f, joint), ("C", add(joint, z, reach * 0.44), add(tip, swing, -reach * 0.36), tip)]

    def end(self, where: str, x: float, y: float, start: bool, scale: float = 1.0) -> tuple[Node, Node]:
        """(outer, inner) node of a curved stroke's end, cut upright at x with its middle at y.

        where: "tr", "tl", "br" or "bl", the corner of the letter the end sits in. start: the
        stroke begins here rather than ends.
        """
        half = self.h * 0.526 * scale  # half the height of the cut
        if where[0] == "t":
            nodes = ((half, -26.0), (-half, -36.0))
        else:
            nodes = ((-half, 26.0), (half, 36.0))
        out = []
        for dy, a in nodes:
            a = a if where[1] == "r" else 180 - a
            out.append((x, y + dy, a + 180 if start else a))
        return out[0], out[1]

    def oval(self, g, xl, xr, y0, y1, square=SQUARE, hole=False) -> None:
        cx, cy = (xl + xr) / 2, (y0 + y1) / 2
        nodes = [(cx, y1, 0), (xr, cy, -90), (cx, y0, 180), (xl, cy, 90), (cx, y1, 0)]
        outline(g, nodes[0][:2], edge(nodes, square), hole)

    def ring(self, g, xl, xr, y0, y1, v=None, h=None) -> None:
        v, h = self.v if v is None else v, self.h if h is None else h
        cx, cy = (xl + xr) / 2, (y0 + y1) / 2
        self.oval(g, xl, xr, y0, y1)
        inner = inner_square((cx, y1, 0), (xr, cy, -90), (cx, y1 - h, 0), (xr - v, cy, -90), SQUARE, (v + h) / 2)
        self.oval(g, xl + v, xr - v, y0 + h, y1 - h, inner, True)

    def half_ring(self, g, xs, xm, xr, y0, y1, v, h) -> None:
        """Closed bowl of B D P R: level from xs to xm, then half a round out to xr."""
        m = (y0 + y1) / 2
        k = inner_square((xm, y1, 0), (xr, m, -90), (xm, y1 - h, 0), (xr - v, m, -90), SQUARE, (v + h) / 2 * 1.02)
        outer = edge([(xs, y1, 0), (xm, y1, 0), (xr, m, -90), (xm, y0, 180), (xs, y0, 180)], SQUARE)
        nodes = [(xs, y1 - h, 0), (xm, y1 - h, 0), (xr - v, m, -90), (xm, y0 + h, 180), (xs, y0 + h, 180)]
        i0, inner = reverse((nodes[0][:2], edge(nodes, k)))
        outline(g, (xs, y1), outer + [("L", i0)] + inner)

    # ---- parts of letters ----------------------------------------------

    def arch(self, g, xs, xr, foot, v=None, h=None, spring=196.0, joint=44.0, turned=False) -> None:
        """Arch from the edge xs of a stem to an upright that ends at xr, with that upright.

        foot: finishes of the upright's (right, left) corner. joint: how far below the x-height
        the arch leaves the stem. turned: rotated by 180 degrees, for u.
        """
        v, h = self.v if v is None else v, self.h if h is None else h
        top, xi, xh = self.xh + self.ov * 0.6, xr - v, self.xh
        low = joint + h * 1.005  # the arch is thin where it leaves the stem
        y = top - spring
        one = [root((xs, xh - joint, 47)), (xs, xh - joint, 47), (xs + (xr - xs) * 0.57, top, 0), (xr, y, -90), (xr, 0, -90)]
        two = [root((xs, xh - low, 60)), (xs, xh - low, 60), (xs + (xi - xs) * 0.53, top - h, 0), (xi, y - 8, -90), (xi, 0, -90)]
        if turned:
            one, two = ([(self.W - px, xh - py, a + 180) for px, py, a in nodes] for nodes in (one, two))
        self.band(g, one, two, fit=[(2, 2, (v + h) / 2 * 1.03)], foot=foot)

    def bowl(self, g, xs, xr, y0=0.0, y1=None) -> None:
        """Bowl of b d p q from the stem edge xs out to xr, on either side."""
        y1 = self.xh if y1 is None else y1
        v, h, ov = self.v * 0.99, self.h, self.ov
        m, side = (y0 + y1) / 2, 1 if xr > xs else -1
        jo, ji = 42.0, 42.0 + h * 0.985
        face = lambda a: a if side > 0 else 180 - a  # noqa: E731
        xi = xr - side * v
        xo, xn = xs + (xr - xs) * 0.54, xs + (xi - xs) * 0.51
        one = [
            root((xs, y1 - jo, face(46))), (xs, y1 - jo, face(46)), (xo, y1 + ov, face(0)), (xr, m, -90),
            (xo, y0 - ov, face(180)), (xs, y0 + jo, face(134)), root((xs, y0 + jo, face(134)), 1),
        ]
        two = [
            root((xs, y1 - ji, face(59))), (xs, y1 - ji, face(59)), (xn, y1 + ov - h, face(0)), (xi, m, -90),
            (xn, y0 - ov + h, face(180)), (xs, y0 + ji, face(121)), root((xs, y0 + ji, face(121)), 1),
        ]
        t = (v + h) / 2 * 1.02
        self.band(g, one, two, fit=[(2, 2, t), (3, 3, t)])
