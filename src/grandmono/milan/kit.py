"""Kit of Grand Mono Milan: feather stems, silk waves, leaning ovals and willow petals (La Scala Silk Ribbon)."""

from __future__ import annotations

import math

from grandmono.drawing import GlyphCanvas, Point
from grandmono.edges import Tool, edge, outline, polar, reverse
from grandmono.metrics import StyleConfig
from grandmono.nodes import Bar, backwards, contour, joined, turned


def petal_dot(g: GlyphCanvas, x: float, y: float, rx: float, ry: float, deg: float = -24.0) -> None:
    """Delicate forward-leaning Milanese willow-petal dot (leans gracefully right '/')."""
    rad = math.radians(deg)
    ca, sa = math.cos(rad), math.sin(rad)

    def rot(px: float, py: float) -> Point:
        return (x + px * ca - py * sa, y + px * sa + py * ca)

    nodes = [
        (*rot(0.0, ry), deg + 180.0 - 16.0),
        (*rot(-rx, 0.0), deg - 90.0),
        (*rot(0.0, -ry), deg - 16.0),
        (*rot(rx, 0.0), deg + 90.0),
        (*rot(0.0, ry), deg + 180.0 - 16.0),
    ]
    outline(g, nodes[0][:2], edge(nodes, 0.98), hole=False)


def milan_s(p: Tool, xl: float, xr: float, y0: float, y1: float, v: float, h: float, phi: float = -24.0) -> GlyphCanvas:
    """Smooth high-fashion Milanese S / s with razor-open tapered ends (zero pearls, balanced spine)."""
    g = p.canvas()
    c, H = (xl + xr) * 0.5, y1 - y0
    m = (y0 + y1) * 0.5 + H * 0.025
    n = polar(phi + 90.0, v * 0.48)
    upper = (c + n[0], m + n[1])
    lower = (c - n[0], m - n[1])
    w_top, w_bot = v * 0.86, v * 0.92
    top_r = (xr - 18.0, y1 - H * 0.14)
    bot_l = (xl + 14.0, y0 + H * 0.15)
    # the counters keep clear of the corner where their flank and the spine cross
    xi, xj, lean = xl + 12 + w_top, xr - w_bot, math.tan(math.radians(-phi))
    yi = max(y1 - H * 0.215, upper[1] + (upper[0] - xi) * (lean + 0.22))
    yj = min(y0 + H * 0.21, lower[1] - (xj - lower[0]) * (lean + 0.22))
    one = [
        (top_r[0], top_r[1], 136),
        (c + 8, y1, 180),
        (xl + 12, y1 - H * 0.255, -90),
        (lower[0], lower[1], phi),
        (xj, yj, -90),
        (c - 4, y0 + h, 180),
        (bot_l[0] + h * 0.78, bot_l[1] + h * 0.55, 134),
    ]
    two = [
        (top_r[0] - h * 0.75, top_r[1] - h * 0.62, 138),
        (c + 4, y1 - h, 180),
        (xi, yi, -90),
        (upper[0], upper[1], phi),
        (xr, y0 + H * 0.255, -90),
        (c - 8, y0, 180),
        (bot_l[0], bot_l[1], 136),
    ]
    p.band(g, one, two, square=1.03)
    return g


def _angle(dy: float, dx: float) -> float:
    return math.degrees(math.atan2(dy, dx))


class Scala(Tool):
    """La Scala Silk Ribbon upright & shared geometric kit.

    Every hairline that runs level at the top of a letter ends at `head(y)`: that is a whole number of pixels
    at 13 pt on a Retina screen (500, 731 and 846 are 13, 19 and 22 px), so it fills one row instead of dimming two.
    """

    square = 1.03

    def __init__(self, s: StyleConfig):
        super().__init__(s)
        pick = self.pick
        self.S, self.SR = pick(102.0, 88.0), self.W - pick(102.0, 88.0)
        self.O, self.OR = pick(56.0, 44.0), self.W - pick(56.0, 44.0)
        self.r = self.v * pick(1.05, 1.02)
        self.bar = self.h * 1.04
        self.sill = self.head(self.cap) - 38.6  # the waves on T I Z 5 7 hang from here, one row below the top, into which their ends rise
        self.tl = self.v * 0.96
        self.tr = self.h * pick(1.18, 1.12)
        self.plume = pick(70.0, 58.0)
        self.flick = pick(72.0, 60.0)
        self.dot_rx = pick(34.0, 44.0)
        self.dot_ry = pick(68.0, 78.0)
        self.tittle = pick(673.0, 654.0)  # the middle of the dot of i and j: it fills three rows, in Bold four

    def head(self, y1: float) -> float:
        return y1 + self.ov

    def dot(self, g: GlyphCanvas, x: float, y: float, r: float | None = None) -> None:
        """Forward-leaning willow-petal dot, strictly bounded vertically by r when passed by Marks."""
        if r is None:
            petal_dot(g, x, y, self.dot_rx, self.dot_ry, deg=-24.0)
        else:
            petal_dot(g, x, y, r * 0.56, r * 0.96, deg=-22.0)

    def period_dot(self, g: GlyphCanvas, x: float, y: float, scale: float = 1.0) -> None:
        petal_dot(g, x, y, self.dot_rx * 1.24 * scale, self.dot_ry * 0.88 * scale, deg=-20.0)

    # ---- silk waves ------------------------------------------------------

    def wave(self, xl: float, xr: float, y: float, amp: float, t: float | None = None) -> tuple[list[tuple], list[tuple]]:
        """Upper and lower edge, left to right, of a ribbon that dips on the left and lifts to the right."""
        t = self.bar if t is None else t
        run = xr - xl
        ends = [(xl, -0.36, (None, -_angle(0.80 * amp, 0.30 * run))), (xl + 0.30 * run, -0.68, 0.0), (xr, 0.92, (_angle(0.50 * amp, 0.70 * run), None))]
        return tuple([(x, y + k * t / 2 + a * amp, d) for x, a, d in ends] for k in (1, -1))

    def wave_top(self, top: float, amp: float, t: float | None = None) -> float:
        """The middle of a wave whose lifted end reaches the height `top`."""
        return top - (self.bar if t is None else t) / 2 - 0.92 * amp

    def wave_under(self, top: float, amp: float, t: float | None = None) -> float:
        """The middle of a wave whose dip, the longer part of it, hangs from the height `top`; its lifted end rises above that."""
        return top - (self.bar if t is None else t) / 2 + 0.68 * amp

    def wave_base(self, amp: float, t: float | None = None) -> float:
        """The middle of a wave whose dip stands on the line."""
        return (self.bar if t is None else t) / 2 + 0.68 * amp

    def wave_bar(self, g: GlyphCanvas, xl: float, xr: float, y: float, amp: float = 18.0, t: float | None = None, left: Bar | None = None, right: Bar | None = None) -> None:
        """Asymmetric sinuous S-wave silk ribbon. left, right: the slanted stroke along whose edge that end is cut; else it is cut upright."""
        upper, lower = self.wave(xl, xr, y, amp, t)
        if left:
            upper[0], lower[0] = ((left.left(n[1]), *n[1:]) for n in (upper[0], lower[0]))
        if right:
            upper[-1], lower[-1] = ((right.right(n[1]), *n[1:]) for n in (upper[-1], lower[-1]))
        contour(g, [*upper, *backwards(lower)])

    def zed(self, g: GlyphCanvas, xl: float, xr: float, y1: float, amp: float) -> None:
        """z, Z: two waves and the diagonal that runs from corner to corner between them, in one outline. y1: where the upper wave hangs from."""
        (over, under), (top, base) = self.wave(xl, xr, self.wave_under(y1, amp), amp), self.wave(xl, xr, self.wave_base(amp), amp)
        a, b = under[-1][:2], top[0][:2]
        d = self.strip(a, b, self.tl)
        right = joined([(*a, d.down), (d.right(b[1] - self.h), b[1] - self.h, d.down)], top)
        left = joined([(*b, d.up), (d.left(a[1] + self.h), a[1] + self.h, d.up)], backwards(under))
        contour(g, [*over, *right, *backwards(base), *left])

    def capped(self, g: GlyphCanvas, b: Bar, y: float, reach: float, amp: float, foot: bool = False) -> list[Point]:
        """Lay a short wave over the head of a slanted stroke: a serif that points to the left and ends on the stroke's right edge.

        y: the middle of the wave. foot: the same turned round, a serif that points to the right at the stroke's foot.
        Returns the two corners, left and right, with which the stroke itself has to end inside the wave.
        """
        if foot:
            self.wave_bar(g, b.left(y), b.right(y) + reach, y, amp, left=b)
        else:
            self.wave_bar(g, b.left(y) - reach, b.right(y), y, amp, right=b)
        return [(b.left(y), y), (b.right(y), y)]

    def strip(self, a: Point, b: Point, t: float) -> Bar:
        """The rising stroke of thickness t whose right edge runs through a, at its head, and whose left edge through b, at its foot."""
        dx, dy = a[0] - b[0], a[1] - b[1]
        k = 1.0 / math.tan(math.atan2(dy, dx) + math.asin(t / math.hypot(dx, dy)))
        return Bar(b[0], a[0] - k * dy, k, b[1])

    # ---- feather stems ---------------------------------------------------

    def wing(self, xl: float, xr: float, y1: float, reach: float, fall: float = 14.0) -> list[tuple]:
        """The head of a stem from its left edge around to its right one: a wing the wind blows to the left. fall: how much lower its right corner lies."""
        if reach <= 0:
            return [(xl, y1), (xr, y1)]
        h, top = self.h, self.head(y1)
        drop, tip, crest = 14.0 + 0.29 * reach, xl - reach, xl + min(xr - xl, 2.0 * self.v) * 0.12
        a = _angle(drop, crest - tip)
        return [
            (xl, top - h * 1.24, (None, 181)), (tip + 5.0, top - drop - h * 0.74, (180 + 1.75 * a, None)), (tip, top - drop, (None, 1.95 * a)),
            (crest, top, 0), (xr, top - fall, (-2.0 * _angle(fall, xr - crest), None)),
        ]

    def silk_head(self, xl: float, xr: float, xe: float, y1: float, reach: float, amp: float) -> list[tuple]:
        """The head of E and F, from the stem's left edge to its right one: the wing runs on to the right as a ribbon that ends at xe."""
        t, top, wing = self.bar, self.head(y1), self.wing(xl, xr, y1, reach)[:-1]
        x0 = wing[-1][0]
        xd, low, a = x0 + 0.42 * (xe - x0), top - 1.60 * amp, _angle(0.50 * amp, 0.58 * (xe - x0))
        under = joined([(xe, top - t, 180 + a), (xd, low - t, 180), (x0, top - t, 180)], [(xr, top, -90), (xr, top - 200.0, -90)])
        under[0] = (xe, top - t, (None, 180 + a), *under[0][3:])
        return [*wing, (xd, low, 0), (xe, top, (a, None)), *under[:-1]]

    def silk_base(self, xr: float, xe: float, amp: float) -> list[tuple]:
        """The foot of E and L, from the stem's right edge down to the line: a ribbon that lifts to the right and ends at xe."""
        t = self.bar
        xd, up, a = xr + 0.16 * (xe - xr), 1.60 * amp, _angle(0.50 * amp, 0.84 * (xe - xr))
        return [(xr, t + 5.0, (None, -9)), (xd, t, 0), (xe, t + up, (a, None)), (xe, up, (None, 180 + a)), (xd, 0.0, (180, None))]

    def lift(self, xr: float, y0: float, reach: float, w: float, slope: float = 0.0) -> list[tuple]:
        """The foot of a stem from its right edge down to the line: a flick of silk to the right. w: how wide the stem is; slope: how it leans."""
        if reach <= 0:
            return [(xr, y0)]
        h, rise = self.h, 34.0 + 0.29 * reach
        a = min(1.62 * _angle(rise, reach * 0.88), 74.0)
        cut = polar(122.0, h * 0.80)
        return [
            (xr + slope * h * 1.50, y0 + h * 1.50, (None, 0.21 * reach - 74.0), (0.62, 0.60)), (xr + reach + cut[0], y0 + rise + cut[1], (a + 3.0, None)),
            (xr + reach, y0 + rise, (None, 180 + a)), (xr - w * 0.14, y0, (180, None)),
        ]

    def foot(self, xl: float, y0: float, reach: float, slope: float = 0.0) -> list[tuple]:
        """The foot of a stem from the line up to its left edge: a small wedge."""
        if reach <= 0:
            return [(xl, y0)]
        h = self.h
        return [(xl - reach, y0), (xl - reach, y0 + h * 0.68, (None, 5)), (xl + slope * h * 1.36, y0 + h * 1.36, (62, None))]

    def feather_stem(
        self,
        g: GlyphCanvas,
        xl: float,
        xr: float,
        y0: float,
        y1: float,
        plume_l: float = 0.0,
        flick_r: float = 0.0,
        foot_l: float = 0.0,
        fall: float = 14.0,
    ) -> None:
        """Ultra-airy upright stem with a wing at its head and a flick or a wedge at its foot, in one outline."""
        contour(g, [*self.wing(xl, xr, y1, plume_l, fall), *self.lift(xr, y0, flick_r, xr - xl), *self.foot(xl, y0, foot_l)])

    # ---- rounds ----------------------------------------------------------

    def ribbon_ring(self, g: GlyphCanvas, xl: float, xr: float, y0: float, y1: float, v: float | None = None, h: float | None = None) -> None:
        """Luminous slightly tilted calligraphic oval (thin at 11 and 5 o'clock)."""
        v = self.r if v is None else v
        h = self.h if h is None else h
        cx, cy = (xl + xr) * 0.5, (y0 + y1) * 0.5
        dx, dy = 14.0, 12.0
        no = [(cx + dx, y1, 0), (xr, cy + dy, -90), (cx - dx, y0, 180), (xl, cy - dy, 90), (cx + dx, y1, 0)]
        outline(g, no[0][:2], edge(no, 1.03), hole=False)
        ni = [(cx + dx * 0.5, y1 - h, 0), (xr - v, cy - dy * 0.5, -90), (cx - dx * 0.5, y0 + h, 180), (xl + v, cy + dy * 0.5, 90), (cx + dx * 0.5, y1 - h, 0)]
        outline(g, ni[0][:2], edge(ni, 1.01), hole=True)

    def ribbon_arch(self, g: GlyphCanvas, xs: float, xr: float, v: float | None = None, h: float | None = None, flick_r: float = 0.0) -> None:
        """High-springing silk arch that grows out of the stem on its left and comes down as a stem of its own."""
        v = self.v if v is None else v
        over, under = self._arch(xs, xr, v, self.h if h is None else h)
        contour(g, [*over, *self.lift(xr, 0.0, flick_r, v), (xr - v, 0.0), *under])

    def ribbon_cup(self, g: GlyphCanvas, xl: float, xs: float, plume_l: float) -> None:
        """The arch of n turned round: a stem with a wing on the left whose foot swings up into the stem on the right."""
        over, under = (turned(e, self.W / 2, self.xh / 2) for e in self._arch(self.W - xs, self.W - xl, self.v, self.h))
        contour(g, [*over, *self.wing(xl, xl + self.v, self.xh, plume_l), *under])

    def _arch(self, xs: float, xr: float, v: float, h: float) -> tuple[list[tuple], list[tuple]]:
        """Upper edge of the arch down to its right stem, and lower edge back from there."""
        top, xm, rx, low = self.xh + self.ov, xs + (xr - xs) * 0.58, xs - v * 0.55, self.xh - 156.0
        return (
            [(rx, low, (None, 60), 1.03), (xm, top, 0, 1.03), (xr, low + 4.0, -90)],
            [(xr - v, low - 8.0, 90, 1.03), (xm - 8.0, top - h, 180, 1.03), (rx, low - h * 1.12, (244, None))],
        )

    def ribbon_bowl(self, g: GlyphCanvas, xs: float, xr: float, y0: float = 0.0, y1: float | None = None) -> None:
        """Airy calligraphic bowl rooted deeply into its stem (zero auto-hinter seams)."""
        y1 = self.xh if y1 is None else y1
        v, h, ov = self.r, self.h, self.ov
        cy = (y0 + y1) * 0.5
        side = 1 if xr > xs else -1
        face = lambda a: a if side > 0 else 180 - a
        xi = xr - side * v
        xo, xn = xs + (xr - xs) * 0.54, xs + (xi - xs) * 0.50
        rx = xs - side * v * 0.55
        one = [(rx, y1 - 88, face(48)), (xo, y1 + ov, face(0)), (xr, cy, -90), (xo, y0 - ov, face(180)), (rx, y0 + 88, face(132))]
        two = [(rx, y1 - 88 - h * 1.14, face(54)), (xn, y1 + ov - h, face(0)), (xi, cy, -90), (xn, y0 - ov + h, face(180)), (rx, y0 + 88 + h * 1.14, face(126))]
        self.band(g, one, two, square=1.03)

    def half(self, xs: float, xr: float, y0: float, y1: float) -> tuple[list[tuple], list[tuple]]:
        """The bowl of B D P R beside the stem whose right edge is xs: its outer edge from the top down, and its counter."""
        v, h, cy = self.r, self.h, (y0 + y1) * 0.5
        xm = xs + (xr - xs) * 0.46 - self.v * 0.27
        return (
            [(xm, y1, 0, 1.03), (xr, cy, -90, 1.03), (xm, y0, 180)],
            [(xs, y1 - h), (xm, y1 - h, 0, 1.01), (xr - v, cy, -90, 1.01), (xm, y0 + h, 180), (xs, y0 + h)],
        )
