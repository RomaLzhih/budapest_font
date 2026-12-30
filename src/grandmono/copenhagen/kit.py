"""Kit of Grand Mono Copenhagen: papercut stems, Half-Uncial arches and bowls, legs and North Stars (Nordic fairy tale)."""

from __future__ import annotations

import math

from grandmono.drawing import GlyphCanvas, Point
from grandmono.edges import Tool, cross_lines, edge, level_width, outline, polar
from grandmono.metrics import StyleConfig
from grandmono.nodes import Bar, backwards, contour, cubic_at, curve, moved, turned


def nordic_star(g: GlyphCanvas, x: float, y: float, rx: float, ry: float, pinch: float = 0.38) -> None:
    """Crisp 4-point Nordic North Star / fairy-tale sparkle."""
    px, py = rx * pinch, ry * pinch
    g.polygon([
        (x, y + ry), (x + px, y + py),
        (x + rx, y), (x + px, y - py),
        (x, y - ry), (x - px, y - py),
        (x - rx, y), (x - px, y + py),
    ])


def crescent(g: GlyphCanvas, cx: float, cy: float, r: float) -> None:
    """Sculpted fairy-tale crescent moon (used for ss02 alternate zero)."""
    top = (cx + r * 0.46, cy + r * 0.88)
    bot = (cx + r * 0.46, cy - r * 0.88)
    left_o = (cx - r * 0.88, cy)
    left_i = (cx - r * 0.02, cy)
    segs = [
        *edge([(*top, 148), (*left_o, -90), (*bot, 32)], 1.04),
        *edge([(*bot, 140), (*left_i, 90), (*top, 40)], 1.02),
    ]
    outline(g, top, segs, hole=False)


def onward(a: float, p: Point, q: Point) -> float:
    """The direction in which a curve reaches q that leaves p in direction a and turns evenly all the way."""
    chord = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
    return a + 2.0 * ((chord - a + 180.0) % 360.0 - 180.0)


def onto(p: Point, a: float, q: Point, b: float) -> Point:
    """Where a curve that leaves p in direction a and turns evenly runs into the straight line that reaches q in direction b."""
    return cross_lines(p, polar((a + b) / 2.0), q, polar(b))[0]


def crossing(p: Point, q: Point, a: float, b: float, x: float, k: float | None = None) -> float:
    """The height at which the curve from p, left in direction a, to q, reached in direction b, passes the upright line at x."""
    c = curve(p, q, a, b, k)
    at = (lambda t: cubic_at(p, c[1:], t)) if c[0] == "C" else (lambda t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    lo, hi = 0.0, 1.0
    for _ in range(40):
        t = (lo + hi) / 2
        lo, hi = (t, hi) if (at(t)[0] - x) * (p[0] - x) > 0 else (lo, t)
    return at(lo)[1]


class UncialKit(Tool):
    """Broad-nib Nordic Half-Uncial and Andersen papercut geometry kit.

    Rounds end `ov` above x-height and capitals, at 538 and 731, and ascenders at 846: that is 14, 19 and 22 px
    at 13 pt on a Retina screen, so a level stroke fills its row of pixels. All feet stand flat on the line.
    """

    square = 1.01

    def __init__(self, s: StyleConfig):
        super().__init__(s)
        pick = self.pick
        self.S, self.SR = pick(98.0, 84.0), self.W - pick(98.0, 84.0)
        self.O, self.OR = pick(48.0, 38.0), self.W - pick(48.0, 38.0)
        self.r = self.v * pick(1.03, 1.00)
        self.tl = self.v * 0.95
        self.tr = self.v * pick(0.70, 0.64)
        self.flare = pick(56.0, 46.0)
        self.cut = self.h * 0.88  # how far a beak or a foot runs along its stem

    # ---- stars -----------------------------------------------------------

    def dot(self, g: GlyphCanvas, x: float, y: float, r: float | None = None) -> None:
        if r is None:
            nordic_star(g, x, y, self.pick(68.0, 80.0), self.pick(80.0, 92.0), pinch=0.43)
        else:
            nordic_star(g, x, y, r * 1.10, r * 1.24, pinch=0.44)

    def period_dot(self, g: GlyphCanvas, x: float, y: float, scale: float = 1.0) -> None:
        nordic_star(g, x, y, self.pick(71.0, 84.0) * scale, self.pick(82.0, 94.0) * scale, pinch=0.45)

    # ---- papercut stems --------------------------------------------------
    # A head runs from the left edge of its stem around to the right one, a foot from the right edge around to the left one.

    def beak(self, xl: float, xr: float, y1: float, reach: float = 1.0) -> list[tuple]:
        """A head cut aslant, down to the right, with a beak that looks to the left."""
        f, d = self.flare * reach, y1 - 6.0
        return [(xl, d - self.cut * 1.02), (xl - f * 0.72, d - self.cut * 0.54), (xl - f * 1.16, d + 22.0), (xr, d)]

    def eaves(self, xl: float, xr: float, y1: float, left: float = 1.0, right: float = 1.0) -> list[tuple]:
        """A level head that spreads to both sides."""
        f = self.flare * 0.96
        return [(xl, y1 - self.cut * left), (xl - f * left, y1), (xr + f * right, y1), (xr, y1 - self.cut * right)]

    def toe(self, xl: float, xr: float, y0: float, reach: float = 1.0, heel: float = 1.0) -> list[tuple]:
        """A foot that sweeps out to the right, its tip cut aslant; on the left a small heel."""
        f, t = self.flare * reach, self.cut
        back = [(xl - self.flare * 0.24 * heel, y0), (xl - self.flare * 0.36 * heel, y0 + 20.0), (xl, y0 + t * 0.80)] if heel else [(xl, y0)]
        return [(xr, y0 + t * 0.90), (xr + f * 1.24, y0 + t * 0.52), (xr + f * 1.24 - 17.0, y0), *back]

    def wedge(self, xl: float, xr: float, y0: float, reach: float = 1.0) -> list[tuple]:
        """A foot that spreads to both sides. A narrow one is lower too, or it would only look like a thicker stem."""
        f, t = self.flare * 0.96 * reach, self.cut * min(1.0, 0.45 + 0.55 * reach)
        return [(xr, y0 + t), (xr + f, y0), (xl - f, y0), (xl, y0 + t)]

    def stem(self, g: GlyphCanvas, head: list[tuple], foot: list[tuple], waist: bool = True) -> None:
        """A stem in one outline with its head and its foot. waist: a touch narrower half way, as scissors cut it."""
        contour(g, [*head[:-1], *self.side(head[-1], foot[0], waist), *foot[1:-1], *self.side(foot[-1], head[0], waist)])

    def side(self, a: tuple, b: tuple, waist: bool = True) -> list[tuple]:
        """One edge of a stem, from a to b, both on the same upright line; the ink lies on its right."""
        if not waist:
            return [a, b]
        x, ym, down = a[0], (a[1] + b[1]) / 2, -1.0 if b[1] < a[1] else 1.0
        dent = down * self.v * 0.06
        turn = 2.0 * math.degrees(math.atan2(abs(dent), abs(a[1] - ym)))
        return [(*a, (None, down * 90.0 - turn)), (x + dent, ym, down * 90.0), (*b, (down * 90.0 + turn, None))]

    # ---- rounds ----------------------------------------------------------

    def ring(self, g: GlyphCanvas, xl: float, xr: float, y0: float, y1: float, v: float | None = None, h: float | None = None) -> None:
        """Warm Nordic broad-nib oval (24° calligraphic axis, bright open counter)."""
        cx, cy = (xl + xr) * 0.5, (y0 + y1) * 0.5
        contour(g, [(cx, y1, 0, 1.01), (xr, cy, -90, 1.01), (cx, y0, 180, 1.01), (xl, cy, 90, 1.01)])
        self.eye(g, xl, xr, y0, y1, v, h)

    def eye(self, g: GlyphCanvas, xl: float, xr: float, y0: float, y1: float, v: float | None = None, h: float | None = None) -> None:
        """The white inside that oval: its long axis leans to the left."""
        v = self.r if v is None else v
        h = self.h if h is None else h
        cx, cy, dx, dy = (xl + xr) * 0.5, (y0 + y1) * 0.5, 22.0, 18.0
        contour(g, [(cx - dx, y1 - h, 0), (xr - v, cy + dy, -90), (cx + dx, y0 + h, 180), (xl + v, cy - dy, 90)], hole=True)

    def bowl(self, g: GlyphCanvas, xs: float, xr: float, y0: float = 0.0, y1: float | None = None) -> None:
        """The bowl beside a stem whose edge is xs. It leaves the stem thin and comes back to it thin."""
        y1 = self.xh if y1 is None else y1
        v, h, ov = self.r, self.h, self.ov
        cy, side = (y0 + y1) * 0.5, 1 if xr > xs else -1
        face = lambda a: a if side > 0 else 180 - a  # noqa: E731
        xi, rx = xr - side * v, xs - side * v * 0.50
        xo, xn = xs + (xr - xs) * 0.54, xs + (xi - xs) * 0.50
        self.band(
            g,
            [(rx, y1 - 88, face(48)), (xo, y1 + ov, face(0)), (xr, cy, -90), (xo, y0 - ov, face(180)), (rx, y0 + 88, face(132))],
            [(rx, y1 - 88 - h * 1.08, face(56)), (xn, y1 + ov - h, face(0)), (xi, cy, -90), (xn, y0 - ov + h, face(180)), (rx, y0 + 88 + h * 1.08, face(124))],
        )

    def arch(self, xs: float, xr: float, v: float | None = None) -> tuple[list[tuple], list[tuple]]:
        """The arch of n beside a stem whose right edge is xs: its upper edge as far as the right leg, and its lower edge back from there."""
        v, h = self.v if v is None else v, self.h
        top, xm, rx = self.xh + self.ov, xs + (xr - xs) * 0.54, xs - v * 0.50
        root = (rx, top - (xm - rx) * 0.72)
        a = -onward(0.0, (0.0, 0.0), (xm - rx, root[1] - top))
        joint = (xs - 10.0, crossing(root, (xm, top), a, 0.0, xs - 10.0, 1.01) - h * (1.16 if self.s.is_italic else 1.06))
        xi = xs + (xr - v - xs) * 0.62
        b = onward(180.0, (xi, top - h), joint)
        return (
            [(*root, (None, a), 1.01), (xm, top, 0, 1.01), (xr, self.xh - 146.0, -90)],
            [(xr - v, self.xh - 156.0, 90), (xi, top - h, 180), (*joint, (b, None)), (rx, joint[1] - 40.0)],
        )

    def climb(self, xs: float, apex: Point, white: Point, tilt: float, bow: float, thin: float) -> tuple[list[tuple], list[tuple]]:
        """The low arch of m, turned round the bowl of u and U: its outer edge up to the apex, and its lower edge from the top of the white back.

        It leaves the stem whose right edge is xs low down, `thin` thick, climbs straight at `tilt` and turns only near its top, with the radius `bow`."""
        sin, cos = math.sin(math.radians(tilt)), math.cos(math.radians(tilt))
        tight = bow - (thin - (apex[1] - white[1]) * cos + (apex[0] - white[0]) * sin) / (1.0 - cos)
        (ox, oy), (ix, iy) = ((x - r * sin, y - r * (1.0 - cos)) for (x, y), r in ((apex, bow), (white, tight)))
        foot = lambda x, y, inside: (xs - inside, y - (x - xs + inside) * sin / cos)  # noqa: E731
        return (
            [foot(ox, oy, 24.0), (ox, oy, (None, tilt)), (*apex, 0)],
            [(*white, 180), (ix, iy, (tilt + 180.0, None)), foot(ix, iy, 10.0)],
        )

    def half(self, xs: float, xr: float, y0: float, y1: float) -> tuple[list[tuple], list[tuple]]:
        """The bowl of B D P R beside a stem whose right edge is xs: its outer edge from the top down, and its counter."""
        v, h, cy = self.r, self.h, (y0 + y1) * 0.5
        xm = xs + (xr - xs) * 0.36
        return (
            [(xm, y1, 0, 1.01), (xr, cy, -90, 1.01), (xm, y0, 180)],
            [(xs, y1 - h), (xm, y1 - h, 0), (xr - v, cy, -90), (xm, y0 + h, 180), (xs, y0 + h)],
        )

    # ---- diagonals and legs ----------------------------------------------

    def zed(self, g: GlyphCanvas, xl: float, xr: float, y1: float) -> None:
        """z, Z: two level bars and the diagonal from corner to corner, in one outline."""
        h, w = self.h, level_width((xr, y1), (xl, 0.0), self.tl)
        d = Bar.from_ends((xl + w / 2, 0.0), (xr - w / 2, y1), w)
        g.polygon([
            (xl, y1), (xr, y1), (xr, y1 - h), (d.right(y1 - h), y1 - h), (d.right(h), h), (xr, h),
            (xr, 0.0), (xl, 0.0), (xl, h), (d.left(h), h), (d.left(y1 - h), y1 - h), (xl, y1 - h),
        ])

    def leg(self, g: GlyphCanvas, x: float, y: float, xe: float, t: float, start: float, high: float = 1.50) -> None:
        """The leg of k K R. Its upper edge parts at (x, y); it swings out to the right, touches the line and lifts a cut tip at xe.

        t: how thick it is. start: how high its lower edge begins, inside the stem or the bowl. high: where its upper edge turns, in level strokes.
        """
        h, rad = self.h, math.radians
        knee, tip = (xe - self.pick(74.0, 62.0), h * high), (xe, h * self.pick(1.42, 1.34))
        chord = math.degrees(math.atan2(knee[1] - y, knee[0] - x))
        into, a = chord - 4.0, chord + 4.0  # it gets flatter on its way
        nx, ny = -math.sin(rad(chord)) * t, math.cos(rad(chord)) * t
        flat, under = (xe - self.pick(38.0, 34.0), 0.0), (xe - 3.0, h * 0.18)
        turn = onto(flat, 180.0, (knee[0] - nx, knee[1] - ny), a + 180.0)  # where the lower edge begins to turn
        back = lambda x, y, up: (x + (up - y) / math.tan(rad(into)), up)  # noqa: E731
        contour(g, [
            back(x, y, y + 32.0), (x, y, (None, into)), (*knee, a), (*tip, (onward(a, knee, tip), None)),
            (*under, (None, onward(0.0, flat, under) + 180.0)), (*flat, 180), (*turn, a + 180.0), (*back(x - nx, y - ny, start), (into + 180.0, None)),
        ])

    def bend(self, T: float, far: float, w: float, h: float, k: float, phi: float) -> tuple[list[tuple], list[tuple]]:
        """The upper left turn of S, seen from the middle of its spine: the outer edge from the top round into the spine, and the inner one.

        T: how high it rises, far: how far it reaches to the left, w: its thickness there, k: half the thickness of the
        spine, measured upright. The white ends in a round nose that touches the top stroke and the spine.
        """
        lean = math.tan(math.radians(phi + 3.0))
        steep, near = phi + 6.0, far - w
        c, s, d = math.cos(math.radians(steep)), math.sin(math.radians(steep)), 6.0
        r = (T - h - 3.0 - k - near * lean) / (math.cos(math.radians(d)) + c - lean * (1.0 - s))
        cx, cy = r - near, T - h - 3.0 - r * math.cos(math.radians(d))
        inner = [(4.0, T - h, 180), (cx - r * math.sin(math.radians(d)), T - h - 3.0, 180.0 + d), (-near, cy, 270), (cx - r * s, cy - r * c, 360.0 - steep)]
        xo = 0.56 * far
        outer = [(6.0, T, 180, 1.02), (-far, cy - 8.0, 270, 1.02), (-xo, xo * lean - k, 360.0 - steep)]
        return outer, inner

    def papercut_s(self, xl: float, xr: float, y0: float, y1: float, v: float, h: float) -> GlyphCanvas:
        """S s: a spine between two turns, its free ends cut aslant."""
        g, H = self.canvas(), y1 - y0
        c, m, phi = (xl + xr) * 0.5, (y0 + y1) * 0.5 + H * 0.022, self.pick(27.0, 24.0)
        k = v / 2 / math.cos(math.radians(phi))
        up, in_up = self.bend(y1 - m, c - xl - 10.0, v * 0.90, h, k, phi)
        lo, in_lo = self.bend(m - y0, xr - c, v * 0.94, h, k, phi)
        top, low = (xr - 12.0, y1 - H * 0.130), (xl + 10.0, y0 + H * 0.135)
        top_in, low_in = (top[0] - h * 0.72, top[1] - h * 0.50), (low[0] + h * 0.72, low[1] + h * 0.50)
        at = lambda nodes: moved(nodes, c, m)  # noqa: E731
        back = lambda nodes: moved(turned(nodes, 0.0, 0.0), c, m)  # noqa: E731
        one = [(*top, (None, 134)), *at(up), (c, m - k, -phi), *back(backwards(in_lo))]
        two = [(*top_in, (None, onward(0.0, at(in_up)[0][:2], top_in) + 180.0)), *at(in_up), (c, m + k, -phi), *back(backwards(lo))]
        one.append((*low_in, (onward(180.0, one[-1][:2], low_in), None)))
        two.append((*low, (134, None)))
        contour(g, [*one, *backwards(two)])
        return g
