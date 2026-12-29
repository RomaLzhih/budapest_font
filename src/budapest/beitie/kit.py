"""Kit of Budapest Mono Beitie: a chisel, and the numbers of each style.

Letters stand on wedges cut with one flat facet. Rounds lean to the left, as a
brush or a broad pen held at an angle writes them: thin at eleven and five
o'clock, heavy at two and eight. Where a level stroke turns down, the outside
stays square and the inside round, the way a chisel turns a corner on a stele.
Every dot is a lozenge.
"""

from __future__ import annotations

import math

from budapest.drawing import GlyphCanvas, Point
from budapest.edges import Tool, cross_lines, edge, outline, root
from budapest.metrics import StyleConfig

OVAL = 1.04  # squareness of the rounds
SHOULDER = 1.20  # squareness of the outside of a turn


class Chisel(Tool):
    """The numbers of one Beitie style, and the strokes they make."""

    square = OVAL

    def __init__(self, s: StyleConfig):
        super().__init__(s)
        pick = self.pick
        self.S, self.O = pick(86.0, 72.0), pick(50.0, 40.0)  # outer edge of a stem, whose wedges reach further out, and of a round
        self.SR, self.OR = self.W - self.S, self.W - self.O
        self.bar_h = self.h * 0.98  # a level bar
        # wedge: reach, height at the stem, thickness of its tip
        self.e, self.H, self.T = pick(52.0, 40.0), pick(74.0, 84.0), pick(27.0, 32.0)
        self.blade = self.T * 1.25  # tip of the long arms that fill the cell of a narrow letter
        self.f = pick(54.0, 42.0)  # reach of the flag at a stem's head
        self.fall = 0.17  # slope of the cut at a stem's head
        self.join = self.h * 0.84  # thickness of a curve where it leaves a stem
        self.lean = pick(30.0, 24.0), pick(26.0, 22.0)  # how far the inside of a round is turned: across, up
        self.tl, self.tr = self.v * 1.02, self.v * pick(0.76, 0.66)  # falling and rising diagonals
        self.dot = pick(66.0, 80.0), pick(74.0, 88.0)  # lozenge of i and j: half its width and height

    # ---- stems and wedges ----------------------------------------------

    def foot(self, xl, xr, y=0.0, left=None, right=None, H=None, T=None) -> list:
        """Points of a wedge foot under a stem xl..xr, from its left edge around to its right edge. 0: no wedge on that side."""
        left, right = self.e if left is None else left, self.e if right is None else right
        H, T = self.H if H is None else H, self.T if T is None else T
        a = [(xl, y + H), (xl - left, y + T), (xl - left, y)] if left else [(xl, y)]
        b = [(xr + right, y), (xr + right, y + T), (xr, y + H)] if right else [(xr, y)]
        return a + b

    def flag(self, xl, xr, y, reach=None, H=None, T=None) -> list:
        """Points of a stem's head, from the right edge to the left: a slanting cut that runs out into a flag."""
        reach, T = self.f if reach is None else reach, self.T * 0.95 if T is None else T
        H, k = self.H * 0.80 if H is None else H, self.fall
        top = y + 4.0
        if not reach:
            return [(xr, top), (xl, top - k * (xr - xl))]
        tip = (xl - reach, top - k * (xr - xl + reach))
        return [(xr, top), tip, (tip[0], tip[1] - T), (xl, tip[1] - T - H * 0.62)]

    def crown(self, xl, xr, y, left=None, right=None, H=None, T=None) -> list:
        """Points of a wedge head, from the right edge to the left: a foot turned upside down."""
        return [(x, 2 * y - yy) for x, yy in reversed(self.foot(xl, xr, y, left, right, H, T))]

    def post(self, g, xl, xr, foot: list, head: list) -> None:
        """A stem with its wedges, one outline."""
        g.polygon(foot + head)

    # ---- leaning rounds ------------------------------------------------

    def leaning(self, g, xl, xr, y0, y1, v=None, h=None, k=1.0, square=OVAL) -> None:
        """A closed round whose inside is turned to the left. k: how much of that turn it takes."""
        v, h = self.v if v is None else v, self.h if h is None else h
        cx, m, (d, e) = (xl + xr) / 2, (y0 + y1) / 2, (z * k for z in self.lean)
        a = [(cx - d * 0.2, y1, 0), (xr, m + e * 0.15, -90), (cx + d * 0.2, y0, 180), (xl, m - e * 0.15, 90)]
        i = [(cx - d, y1 - h, 0), (xr - v, m - e, -90), (cx + d, y0 + h, 180), (xl + v, m + e, 90)]
        outline(g, a[0][:2], edge(a + a[:1], square))
        outline(g, i[0][:2], edge(i + i[:1], square * 0.99), True)

    def shoulder(self, xs, xr, top, spring, v=None, h=None, joint=None, reach=0.58, crest=0.64, low=1.64, rise=54.0) -> tuple[list, list]:
        """(outside, inside) of an arch that leaves the stem edge xs and turns down at xr. The caller adds what follows below."""
        v, h = self.v if v is None else v, self.h if h is None else h
        joint = self.xh * 0.112 if joint is None else joint
        w, y = xr - xs, top - spring
        a, b = self.xh - joint, self.xh - joint - self.join * low
        one = [root((xs, a, 44)), (xs, a, 44), (xs + w * reach, top, 0, SHOULDER), (xr, y, -90)]
        two = [root((xs, b, rise)), (xs, b, rise), (xs + (w - v) * crest, top - h, 0, 0.98), (xr - v, y - 34, -90)]
        return one, two

    def bowl(self, g, xs, xr, y0=0.0, y1=None, v=None, h=None) -> None:
        """The bowl of b d p q between the stem edge xs and xr, on either side."""
        y1 = self.xh if y1 is None else y1
        v, h, ov = self.v if v is None else v, self.h if h is None else h, self.ov
        m, side, t = (y0 + y1) / 2, 1 if xr > xs else -1, self.join * 1.34
        face = lambda a: a if side > 0 else 180 - a  # noqa: E731
        w, xi = abs(xr - xs), xr - side * v
        at = lambda k: xs + side * w * k  # noqa: E731
        d, e = self.lean
        # seen from the stem, the thin end is above on the right side of a stem and below on its left side
        up, down = (52.0, 40.0) if side > 0 else (40.0, 52.0)
        one = [
            root((xs, y1 - up, face(42))), (xs, y1 - up, face(42)), (at(0.485), y1 + ov, face(0)), (xr, m + side * e * 0.2, -90),
            (at(0.455), y0 - ov, face(180)), (xs, y0 + down, face(136)), root((xs, y0 + down, face(136)), 1),
        ]
        two = [
            root((xs, y1 - up - t, face(54))), (xs, y1 - up - t, face(54)), (at(0.435) - d * 0.35, y1 + ov - h, face(0)),
            (xi, m - side * e * 0.55, -90), (at(0.405) + d * 0.35, y0 - ov + h, face(180)), (xs, y0 + down + t, face(124)), root((xs, y0 + down + t, face(124)), 1),
        ]
        self.band(g, one, two)

    # ---- ends of curved strokes ----------------------------------------

    def beak(self, where: str, x: float, y: float, start=False, size=1.62, drop=30.0, slant=8.0, a=(30.0, 66.0), h=None):
        """(outer, inner) node of an arm that swells into a beak and is cut almost upright at x.

        where: "tr", "tl", "br" or "bl", the corner of the letter the beak sits in. y: the extreme of
        its round. start: the stroke begins here rather than ends. size: height of the cut over that of
        a level stroke; drop: how far it stays inside of y.
        """
        h = self.h if h is None else h
        up, right = where[0] == "t", where[1] == "r"
        out = []
        for yy, dx, ang in ((drop, 0.0, a[0]), (drop + h * size, slant, a[1])):
            d = -ang if up else ang
            d = d if right else 180 - d
            out.append((x - dx if right else x + dx, y - yy if up else y + yy, d + 180 if start else d))
        return out[0], out[1]

    def point(self, where: str, x: float, y: float, rise: float, t: float, a=(36.0, 44.0), slant=0.35):
        """(outer, inner) node of an arm that thins out to t and ends in a cut across it: the last stroke of c e l t."""
        right = where[1] == "r"
        out = []
        for k, ang in ((0.0, a[0]), (1.0, a[1])):
            up = where[0] == "b"
            dx = -t * slant * k
            d = ang if up else -ang
            d = d if right else 180 - d
            out.append((x + dx if right else x - dx, y + (rise + t * k) * (1 if up else -1), d))
        return out[0], out[1]

    # ---- diagonals -----------------------------------------------------

    def slope(self, p, q, w):
        """Corners of a slanted stroke of level width w from the middle p of its top to q: left top, right top, right bottom, left bottom."""
        return [(p[0] - w / 2, p[1]), (p[0] + w / 2, p[1]), (q[0] + w / 2, q[1]), (q[0] - w / 2, q[1])]

    def head_on(self, g, p, q, w, left, right, H=None, T=None) -> None:
        """A wedge head on a slanted stroke that starts at the top middle p and runs to q."""
        H, T = self.H * 0.86 if H is None else H, self.T if T is None else T
        k = (q[0] - p[0]) / (q[1] - p[1])
        x0, x1, y = p[0] - w / 2, p[0] + w / 2, p[1]
        pts = [(x0 - left, y), (x1 + right, y)] + ([(x1 + right, y - T)] if right else [])
        pts += [(x1 - k * H, y - H), (x0 - k * H, y - H)] + ([(x0 - left, y - T)] if left else [])
        g.polygon(pts)

    def foot_on(self, g, p, q, w, left, right, H=None, T=None) -> None:
        """A wedge foot on a slanted stroke that starts at the bottom middle p and runs up to q."""
        H, T = self.H * 0.86 if H is None else H, self.T if T is None else T
        k = (q[0] - p[0]) / (q[1] - p[1])
        x0, x1, y = p[0] - w / 2, p[0] + w / 2, p[1]
        pts = [(x0 - left, y), (x1 + right, y)] + ([(x1 + right, y + T)] if right else [])
        pts += [(x1 + k * H, y + H), (x0 + k * H, y + H)] + ([(x0 - left, y + T)] if left else [])
        g.polygon(pts)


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
