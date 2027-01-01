"""Italic of Grand Mono Paris: copperplate, written with a pointed pen.

The pen draws a hairline on its way up and a heavy stroke on its way down. Stems come in with a
hairline from the left and leave with one to the right, b h k l loop over at the top, g j y z loop
below the line, and what ends in the air ends in a pearl. The letters are drawn upright and leant
at the end; angles and thicknesses are chosen for the leaning letter.
"""

from __future__ import annotations

import math
from dataclasses import replace

from grandmono.drawing import GlyphCanvas
from grandmono.edges import add, polar
from grandmono.glyphs.cursive import slanted
from grandmono.metrics import StyleConfig
from grandmono.nodes import Bar, arc, backwards, contour, slanting_bar, turned
from grandmono.paris.digits import build_digits
from grandmono.paris.kit import OVAL, Atelier
from grandmono.paris.lowercase import double_curve, slant, train
from grandmono.paris.uppercase import build_uppercase

SWING = (0.56, 0.88)  # a hairline that rises into a heavy stroke: how far its two handles reach, the second one at the top
NARROW = 0.93  # capitals and figures lean far out of the cell, so they are narrower than the upright ones


def _narrowed(build, s: StyleConfig, height: float) -> dict[str, GlyphCanvas]:
    G = build(replace(s, v_stem=s.v_stem / NARROW))
    for g in G.values():
        g.scale(NARROW, 1.0, s.cx, 0.0)
    return slanted(G, s, height, 2.0)


def build_italic_uppercase(s: StyleConfig) -> dict[str, GlyphCanvas]:
    return _narrowed(build_uppercase, s, s.cap_height)


def build_italic_digits(s: StyleConfig) -> dict[str, GlyphCanvas]:
    return _narrowed(build_digits, s, s.fig_height)


class Copperplate(Atelier):
    def __init__(self, s: StyleConfig):
        super().__init__(s)
        pick = self.pick
        self.k = math.tan(math.radians(-s.italic_angle))
        self.L, self.N = pick(100.0, 86.0), pick(500.0, 514.0)  # outer edges of the stems of n
        self.O, self.OR = pick(60.0, 48.0), pick(540.0, 552.0)  # and of the rounds
        self.r = self.v * pick(1.04, 1.01)
        self.R = pick(48.0, 56.0)
        self.toe = pick(98.0, 82.0)  # how far a stem runs out
        self.top, self.low = self.xh + self.ov, -self.ov
        self.dots: dict[str, tuple[float, float, float]] = {}  # pearls stay round: they are set after the slant

    def at(self, a: float, b: float) -> float:
        """A height between the line and the top of x, as it was drawn for an x-height of 500: Italic, Bold Italic."""
        return self.pick(a, b) * self.xh / 500.0

    def leg(self, p, q, t: float, side: str) -> Bar:
        """As upright, but t is the thickness it has once it leans."""
        k = (q[0] - p[0]) / (q[1] - p[1])
        w = t * math.hypot(1.0, k + self.k)
        return Bar(p[0], p[0] + w, k, p[1]) if side == "left" else Bar(p[0] - w, p[0], k, p[1])

    def up(self, a: float) -> float:
        """How thick, measured upright, a hairline is that rises at the angle a before the slant."""
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        return self.h * 1.02 * math.hypot(c + self.k * s, s) / abs(c + self.k * s)

    # ---- how a stem starts and ends ------------------------------------------

    def entry(self, st: Bar, y: float, reach: float, drop: float | None = None) -> list[tuple]:
        """The head of a stem: from its upper right corner to a hairline that comes in from the left, and down to its left edge."""
        w, drop = st.xr - st.xl, self.pick(92.0, 88.0) if drop is None else drop
        tip, q = (st.xl - reach, y - drop), (st.xl + w * 0.24, y)
        a = slant(q[0] - tip[0], drop, 0.60)
        first, last = self.hair(tip, q, a, 0.0, None, -1, end=st.xl, t0=self.h * 0.96, t1=self.h * self.pick(1.55, 1.50))
        return [(st.xr, y), (*q, (None, 180)), (*tip, (180 + a, None)), (*first[:2], (None, a), first[3]), (*last[:2], (last[2], None))]

    def end(self, st: Bar, reach: float | None = None, rise: float | None = None, y0: float = 0.0) -> list[tuple]:
        """The foot of a stem: down its left edge, round on the line, and out to the right in a hairline."""
        pick, w = self.pick, st.xr - st.xl
        reach, long = self.toe if reach is None else reach, (reach or 0.0) > 110
        rise = pick(96.0, 98.0) if rise is None else rise
        if long:
            tail = [*train(self, st.xr + reach * 0.10, st.xr + reach * 0.40, st.xr + reach, y0 + rise, y0 + self.low), (st.xr, y0 + pick(136.0, 134.0), 90)]
        else:  # no room for a turn: the hairline leaves the stem in a corner
            tail = train(self, st.xl + w * 0.60 + reach * 0.20, st.xr, st.xr + reach, y0 + rise, y0 + self.low)
            tail[-1] = (*tail[-1][:2], (tail[-1][2], None))
        return [(st.xl, y0 + pick(140.0, 142.0) if long else y0 + pick(132.0, 134.0), -90, 1.02), *tail]

    # ---- loops ---------------------------------------------------------------

    def tall(self, g: GlyphCanvas, st: Bar, wide: float | None = None) -> list[tuple]:
        """The loop of an ascender: from the right edge of its stem up and over to its left edge."""
        pick, h, top = self.pick, self.h, self.asc + self.ov
        wide = pick(104.0, 99.0) if wide is None else wide
        y, a, xt = self.at(436.0, 440.0), 56.0, st.xr + pick(12.0, 8.0)
        yr, k = pick(722.0, 722.0), (0.56, 0.56)
        first, last = self.hair((st.xr, y), (st.xr + wide, yr), a, 90, k, 1, stop=st.xr)
        contour(g, [(*first[:2], (-90, first[2]), first[3]), (*last[:2], 90, OVAL), (xt + pick(16.0, 14.0), top - h, 180, OVAL), (st.xr, pick(680.0, 692.0), -90)], True)
        return [(st.xr, y, (90, a), k), (st.xr + wide, yr, 90, OVAL), (xt, top, 180, OVAL), (st.xl, pick(640.0, 636.0), -90)]

    def deep(self, g: GlyphCanvas, st: Bar, wide: float | None = None, out: float | None = None) -> list[tuple]:
        """The loop below the line: down the right edge of a stem, round to the left and back into its left edge.

        The hairline crosses the stem and runs out to the right.
        """
        pick, h, low = self.pick, self.h, self.desc - 4
        wide = pick(156.0, 148.0) if wide is None else wide
        w, xb, yl, a, y = st.xr - st.xl, st.xl - pick(22.0, 20.0), low + h + pick(32.0, 30.0), 29.0, pick(-18.0, -14.0)
        neck, rise, k = self.up(a), math.tan(math.radians(a)), (0.52, 0.60)
        first, last = self.hair((st.xl - wide, yl), (st.xl, y), 90, a, k, -1, end=st.xl)
        contour(g, [(*last[:2], (last[2], -90)), (st.xl, pick(-108.0, -112.0), -90, OVAL), (xb - pick(18.0, 14.0), low + h, 180, OVAL), (*first[:2], 90, first[3])], True)
        out = pick(92.0, 78.0) if out is None else out
        x0, x1, y1 = st.xr - 34.0, st.xr + out, y + (w + out) * rise + pick(14.0, 12.0)
        b = a + 14.0
        d, s = math.radians(b), h * 0.90
        contour(g, [
            (x0, y - neck + (x0 - st.xl) * rise), (st.xr, y - neck + w * rise, (None, a), 1.0), (x1, y1 - neck, (b, None)),
            (x1 - math.sin(d) * s, y1 - neck + math.cos(d) * s, (None, b + 180), 1.0), (st.xr, y + w * rise, (a + 180, None)), (x0, y + (x0 - st.xl) * rise),
        ])
        return [(st.xr, pick(-86.0, -88.0), -90, OVAL), (xb, low, 180, OVAL), (st.xl - wide, yl, 90, k), (st.xl, y, (a, 90))]

    def bud(self, xr: float, y: float, r: float) -> list[tuple]:
        """A pearl on top of a hairline that rises along x = xr: from the outer edge around to the inner one."""
        turn = 360.0 - math.degrees(math.acos(max(1.0 - self.h * math.hypot(1.0, self.k) / r, -1.0)))
        nodes = arc(xr - r, y, r, 0.0, turn)
        return [*nodes[:-1], (*nodes[-1][:2], (nodes[-1][2], -90.0))]

    def pin(self, x: float, y: float, r: float, a: float, t: float) -> list[tuple]:
        """A pearl at (x, y) at the end of a straight hairline of thickness t that rises at the angle a: from its upper edge around to its lower one."""
        nodes = arc(x, y, r, a + 90.0, a + 90.0 + math.degrees(math.acos(1.0 - t / r)) - 360.0)
        return [(*nodes[0][:2], (None, a)), *nodes[1:-1], (*nodes[-1][:2], (nodes[-1][2], None))]

    # ---- arches ----------------------------------------------------------------

    def branch(self, xs: float, b: Bar, y: float, peak: float = 0.62, turn: float | None = None) -> tuple[list, list]:
        """The arch of n: a hairline that leaves the stem at xs low down (its upper edge at y), and turns into the stem b.

        Its inner edge up to b, and its outer edge back.
        """
        top, r = self.top, self.at(172.0, 168.0) if turn is None else turn
        x = xs + (b.xl - xs) * peak
        a = slant(x - xs, top - y, 0.46)
        first, last = self.hair((xs, y), (x, top), a, 0.0, SWING, -1, stop=xs)
        return [
            (xs, first[1], (90.0, a), first[3]), (last[0], last[1], 0.0, OVAL), (b.xl, top - r - 30.0, -90.0),
        ], [
            (b.xr, top - r, 90.0, 0.98), (x, top, 180.0, SWING[::-1]), (xs, y, (180.0 + a, 90.0)),
        ]


def build_italic_lowercase(s: StyleConfig) -> dict[str, GlyphCanvas]:
    p = Copperplate(s)
    G: dict[str, GlyphCanvas] = {}
    for part in (_arches, _bowls, _rounds, _stems, _curls):
        G.update(part(p))
    G["g.ss03"] = G["g"].copy()
    for g in G.values():
        g.shear(s.italic_angle, pivot_y=p.xh / 2)
    for name, (x, y, r) in p.dots.items():
        p.bead(G[name], x + (y - p.xh / 2) * p.k, y, r)
    return G


def _arches(p: Copperplate) -> dict[str, GlyphCanvas]:
    """n h ŋ m u y r."""
    v, pick, xh = p.v, p.pick, p.xh
    G: dict[str, GlyphCanvas] = {}
    left, right = Bar(p.L, p.L + v), Bar(p.N - v, p.N)
    arch = dict(y=p.at(300.0, 340.0), peak=pick(0.66, 0.68))
    reach = pick(66.0, 56.0)

    g = p.canvas()
    over, back = p.branch(left.xr, right, **arch)
    contour(g, [(left.xl, 0), (left.xr, 0), *over, *p.end(right), *back, *p.entry(left, xh, reach)])
    G["n"] = g

    g = p.canvas()
    contour(g, [(left.xl, 0), (left.xr, 0), *over, *p.end(right), *back, *p.tall(g, left)])
    G["h"] = g

    g = p.canvas()
    contour(g, [(left.xl, 0), (left.xr, 0), *over, *backwards(p.deep(g, right)), *back, *p.entry(left, xh, reach)])
    G["eng"] = g

    g, w = p.canvas(), v * pick(0.76, 0.66)
    x0, x1 = pick(74.0, 64.0), pick(530.0, 538.0)
    a, b, m = Bar(x0, x0 + w), Bar(x1 - w, x1), (x0 + x1) / 2
    mid = Bar(m - w / 2, m + w / 2)
    kw = dict(y=p.at(350.0, 366.0), peak=pick(0.65, 0.70), turn=p.at(138.0, 130.0))
    over, back = p.branch(a.xr, mid, **kw)
    contour(g, [(a.xl, 0), (a.xr, 0), *over, (mid.xl, 0), (mid.xr, 0), *back, *p.entry(a, xh, pick(50.0, 46.0), pick(80.0, 76.0))])
    over, back = p.branch(mid.xr, b, **kw)
    d, first, last = 26.0, over[0], back[-1]
    contour(g, [
        (mid.xr - d, first[1] - d * 2.4), (first[0], first[1], (None, first[2][1]), first[3]), *over[1:], *p.end(b, pick(72.0, 64.0)), *back[:-1],
        (last[0], last[1], (last[2][0], None)), (mid.xr - d, last[1] - d * 2.0),
    ])
    G["m"] = g

    c, m = (p.L + p.N) / 2, xh / 2
    over, back = p.branch(left.xr, right, **arch)
    over, back = turned(over, c, m), turned(back, c, m)
    for name in ("u", "y"):
        g = p.canvas()
        foot = p.end(right) if name == "u" else backwards(p.deep(g, right))
        contour(g, [(right.xl, xh), *over, *p.entry(left, xh, reach), *back[:-1], (right.xl, back[-1][1], (back[-1][2][0], -90)), *foot, (right.xr, xh)])
        G[name] = g

    g = G["u"].copy()  # µ
    g.rect(left.xl, p.desc, left.xr, 180.0)
    G["mu"] = g

    g, st = p.canvas(), Bar(pick(142.0, 124.0), pick(142.0, 124.0) + v)
    xc, y = st.xr + pick(166.0, 158.0), p.at(306.0, 330.0)
    a = slant(xc - st.xr, p.top - y, 0.52)
    first, last = p.hair((st.xr, y), (xc, p.top), a, 0.0, SWING, -1, stop=st.xr)
    hook = p.hang("tr", pick(522.0, 534.0) - p.R, p.top - p.R - pick(36.0, 38.0), (xc, p.top), last[:2])
    contour(g, [
        (st.xl, 0), (st.xr, 0), (st.xr, first[1], (90, a), first[3]), (*last[:2], 0, OVAL), *backwards(hook),
        (xc, p.top, 180, SWING[::-1]), (st.xr, y, (180 + a, 90)), *p.entry(st, xh, pick(84.0, 66.0)),
    ])
    G["r"] = g
    return G


def _bowls(p: Copperplate) -> dict[str, GlyphCanvas]:
    """a d g q and b p þ."""
    v, h, pick, xh, desc = p.v, p.h, p.pick, p.xh, p.desc
    G: dict[str, GlyphCanvas] = {}
    top, low, r = p.top, p.low, p.r
    joint, k = p.at(144.0, 134.0), SWING[::-1]

    def bowl(st: Bar, xl: float) -> tuple[list, list]:
        """The round of a on the left of the stem st: its outer edge, from the top down, and the counter."""
        w = st.xl - xl
        xb = xl + w * pick(0.52, 0.60)
        a = slant(st.xl - xb, joint - low, 0.46)
        first, last = p.hair((xb, low), (st.xl, joint), 0, a, k, 1, end=st.xl)
        return [
            (st.xr, xh, (None, 172), (0.50, 0.42)), (xl + w * 0.64, top, 180, OVAL), (xl, xh * 0.45, -90, OVAL), (xb, low, 0, k), (st.xl, joint, (a, -90)),
        ], [
            (st.xl, xh - h * 1.08, (90, 168)), (xl + w * 0.68, top - h, 180, OVAL), (xl + r, xh * 0.46, -90, OVAL), first, (*last[:2], (a, 90)),
        ]

    st = Bar(p.N - v, p.N)
    outer, inner = bowl(st, p.O)
    for name in ("a", "g", "q"):
        g = p.canvas()
        if name == "a":
            foot = p.end(st)
        elif name == "g":
            foot = backwards(p.deep(g, st))
        else:
            foot = p.end(st, pick(78.0, 64.0), pick(76.0, 78.0), desc + 8)
        contour(g, [*outer, *foot])
        contour(g, inner, True)
        G[name] = g

    g, st = p.canvas(), Bar(pick(466.0, 476.0) - v, pick(466.0, 476.0))  # its square ascender leans out to the right
    outer, inner = bowl(st, pick(48.0, 32.0))
    contour(g, [*p.entry(st, pick(792.0, 792.0), pick(62.0, 48.0), pick(70.0, 66.0)), (st.xl, xh - 4, (-90, 168), (0.50, 0.42)), *outer[1:], *p.end(st, pick(96.0, 80.0))])
    contour(g, inner, True)
    G["d"] = g

    def belly(st: Bar, xr: float, foot: bool) -> tuple[list, list]:
        """The round of b and p on the right of the stem: the bowl of a, turned round."""
        w, y = xr - st.xr, xh - joint
        xt = xr - w * pick(0.52, 0.60)
        a = slant(xt - st.xr, top - y, 0.46)
        first, last = p.hair((st.xr, y), (xt, top), a, 0, (k[1], k[0]), -1, stop=st.xr)
        out = [(st.xr + w * 0.36, low, 0, OVAL), (xr, xh * 0.55, 90, OVAL), (xt, top, 180, k), (st.xr, y, (180 + a, 90))]
        inn = [
            (*first[:2], (90, a), first[3]), (*last[:2], 0, OVAL), (xr - r, xh * 0.54, -90, OVAL), (st.xr + w * 0.26, low + h, 180, OVAL),
            (st.xr, h * 1.04, (168, 90)) if foot else (st.xr, pick(108.0, 112.0), 90),
        ]
        return out, inn

    g, st = p.canvas(), Bar(p.L, p.L + v)
    out, inn = belly(st, p.OR - 6, False)
    contour(g, [(st.xl, pick(128.0, 126.0), -90, OVAL), *out, *p.tall(g, st)])
    contour(g, inn, True)
    G["b"] = g

    for name in ("p", "thorn"):
        g, st = p.canvas(), Bar(pick(146.0, 138.0), pick(146.0, 138.0) + v)
        out, inn = belly(st, pick(548.0, 560.0), True)
        contour(g, [(st.xl, desc), (st.xr, desc), (st.xr, 0, (90, -11)), *out, *(p.entry(st, xh, pick(72.0, 60.0)) if name == "p" else p.tall(g, st))])
        contour(g, inn, True)
        G[name] = g
    return G


def _rounds(p: Copperplate) -> dict[str, GlyphCanvas]:
    """o ð c e s."""
    h, pick, xh, r = p.h, p.pick, p.xh, p.r
    G: dict[str, GlyphCanvas] = {}
    top, low, O, OR, m, c = p.top, p.low, p.O, p.OR, xh / 2, (p.O + p.OR) / 2

    g = p.canvas()
    p.ring(g, O, OR, low, top)
    G["o"] = g

    g = p.canvas()  # ð: the right side of the oval runs on upwards and thins to a hairline
    p.ring(g, O, OR, low, xh - 6)
    p.trace(g, [(c - 128, p.asc - 42, -20, h), (c + 62, p.asc - 164, -46, h * pick(1.66, 1.78)), (OR - r / 2, (xh - 6 + low) / 2, -90, r)], square=OVAL)
    slanting_bar(g, c + 18, p.asc - pick(148, 152), 118.0, h * pick(1.06, 1.02))
    G["eth"] = g

    tip, rise = OR - pick(6.0, 4.0), pick(150.0, 152.0)
    tail = train(p, c + pick(10.0, 10.0), c + pick(26.0, 26.0), tip, rise)
    g = p.canvas()
    hook = p.hang("tr", OR - pick(24.0, 20.0) - p.R, xh - pick(76.0, 80.0), (c + 6, top), (c + 8, top - h))
    contour(g, [*backwards(hook), (c + 6, top, 180, OVAL), (O, m - 6, -90, OVAL), *tail, (O + r, m - 6, 90, OVAL), (c + 8, top - h, 0, OVAL)])
    G["c"] = g

    g = p.canvas()
    y, xr, rr = p.at(196.0, 192.0), OR - pick(20.0, 16.0), r * pick(0.84, 0.78)
    contour(g, [(O + r - 3, y, (None, 4), (0.66, 0.52)), (xr, p.at(376.0, 374.0), 90, OVAL), (c + 4, top, 180, OVAL), (O, m - 6, -90, OVAL), *tail, (O + r - 3, y, (90, None))])
    contour(g, [(O + r, y + h, (None, 90)), (O + r, m + 34, 90, OVAL), (c + 8, top - h, 0, OVAL), (xr - rr, p.at(388.0, 386.0), -90, (0.56, 0.62)), (O + r, y + h, (184, None))], True)
    G["e"] = g

    G["s"] = double_curve(p, O + pick(16, 14), OR - pick(20, 16), low, top, p.R * pick(0.94, 0.90), p.r * pick(0.94, 0.90))
    return G


def _stems(p: Copperplate) -> dict[str, GlyphCanvas]:
    """i l t j f k."""
    v, h, pick, xh, asc, desc, R = p.v, p.h, p.pick, p.xh, p.asc, p.desc, p.R
    G: dict[str, GlyphCanvas] = {}

    for name in ("i", "dotlessi"):
        g, st = p.canvas(), Bar(pick(234.0, 216.0), pick(234.0, 216.0) + v)
        contour(g, [*p.end(st, pick(152.0, 138.0), pick(136.0, 138.0)), *p.entry(st, xh, pick(120.0, 104.0), pick(112.0, 106.0))])
        if name == "i":
            p.dots[name] = (st.xl + v / 2 - 4, p.tittle, pick(60.0, 70.0))
        G[name] = g

    g, st = p.canvas(), Bar(pick(212.0, 194.0), pick(212.0, 194.0) + v)
    contour(g, [*p.end(st, pick(162.0, 148.0), pick(140.0, 142.0)), *p.tall(g, st, pick(114.0, 108.0))])
    G["l"] = g

    g, st = p.canvas(), Bar(pick(210.0, 188.0), pick(210.0, 188.0) + v)
    head, x0, x1 = 692.0, st.xl - pick(112.0, 94.0), st.xr + pick(138.0, 122.0)
    contour(g, [*p.end(st, pick(154.0, 142.0), pick(136.0, 138.0)), (st.xr, xh - h), (x1, xh - h), (x1, xh), (st.xr, xh), (st.xr, head), (st.xl, head - pick(26.0, 32.0)), (st.xl, xh), (x0, xh), (x0, xh - h), (st.xl, xh - h)])
    G["t"] = g

    g, st = p.canvas(), Bar(pick(312.0, 300.0), pick(312.0, 300.0) + v)
    contour(g, [*p.entry(st, xh, pick(120.0, 104.0), pick(112.0, 106.0)), *backwards(p.deep(g, st, pick(150.0, 142.0), pick(108.0, 96.0)))])
    p.dots["j"] = (st.xl + v / 2 - 4, p.tittle, pick(60.0, 70.0))
    G["j"] = g

    # f: a pearl at both ends
    g, w = p.canvas(), v * pick(0.94, 0.86)
    st, top, low, rp = Bar(pick(240.0, 230.0), pick(240.0, 230.0) + w), asc + 6, desc - 4, R * pick(0.82, 0.78)
    xt, xb = st.xr + pick(20.0, 12.0), st.xl - pick(20.0, 12.0)
    hook = p.hang("tr", pick(462.0, 464.0) - rp, top - rp - pick(44.0, 40.0), (xt, top), (xt + 6, top - h), rp)
    tail = p.hang("bl", pick(118.0, 116.0) + rp, low + rp + pick(44.0, 40.0), (xb, low), (xb - 6, low + h), rp)
    contour(g, [
        *tail, (xb - 6, low + h, 0, OVAL), (st.xl, desc + 176, 90), (st.xl, xh - h), (st.xl - pick(112.0, 90.0), xh - h), (st.xl - pick(112.0, 90.0), xh), (st.xl, xh),
        (st.xl, top - 206, 90, OVAL), (xt, top, 0, OVAL), *hook, (xt + 6, top - h, 180, OVAL), (st.xr, top - 182, -90),
        (st.xr, xh), (st.xr + pick(128.0, 108.0), xh), (st.xr + pick(128.0, 108.0), xh - h), (st.xr, xh - h), (st.xr, desc + 200, -90, OVAL), (xb, low, 180, OVAL),
    ])
    G["f"] = g

    # k: a loop, a small bowl, and a leg that runs out like every stem
    g, st = p.canvas(), Bar(p.L - 4, p.L - 4 + v)
    contour(g, [(st.xl, 0), (st.xr, 0), *p.tall(g, st)])
    xr, xc, ys = pick(480.0, 494.0), pick(350.0, 352.0), p.at(234.0, 238.0)
    rr, y = v * pick(0.86, 0.72), ys + p.at(110.0, 130.0)
    a = slant(xc - st.xr, p.top - y, 0.52)
    first, last = p.hair((st.xr, y), (xc, p.top), a, 0.0, SWING, -1, stop=st.xr)
    contour(g, [
        (st.xr - 30, max(first[1] - 66, ys + 12)), (st.xr, first[1], (None, a), first[3]), (*last[:2], 0, OVAL), (xr - rr, p.at(384.0, 384.0), -90, OVAL), (pick(262.0, 266.0), ys + h, 184), (st.xr - 30, ys + h - 2, (184, None)),
        (st.xr - 30, ys - 2), (pick(262.0, 266.0), ys, (None, 4), (0.4, 0.4)), (pick(330.0, 330.0), ys + 6, (8, 8)), (xr, p.at(372.0, 372.0), 90, OVAL), (xc, p.top, 180, SWING[::-1]), (st.xr, y, (180 + a, None)), (st.xr - 30, y - 60),
    ])
    leg = Bar(pick(362.0, 352.0), pick(362.0, 352.0) + v)
    foot = p.end(leg, pick(104.0, 88.0))
    contour(g, [
        (pick(262.0, 262.0), ys, (None, 0), OVAL), *foot, (leg.xr, pick(122.0, 120.0), (None, 90), 1.02), (pick(400.0, 404.0), ys + pick(34.0, 36.0), (150, None)), (pick(262.0, 262.0), ys + h * 0.8),
    ])
    G["k"] = g
    return G


def _curls(p: Copperplate) -> dict[str, GlyphCanvas]:
    """v w x z."""
    v, h, pick, xh, R = p.v, p.h, p.pick, p.xh, p.R
    G: dict[str, GlyphCanvas] = {}
    top, low = p.top, p.low

    def cup(st: Bar, xr: float, r: float) -> list[tuple]:
        """A stem that turns on the line into a hairline, which rises along xr into a pearl."""
        xb, y = st.xl + (xr - st.xl) * 0.44, xh * 0.72
        foot, side = p.hair((xb, low), (xr, y), 0, 90, OVAL, 1)
        bud = p.bud(xr, top - r - 2.0, r)
        return [(st.xl, pick(156.0, 156.0), -90, 1.02), (xb, low, 0, OVAL), (xr, y, 90), *bud, (*side[:2], -90, (foot[3][1], foot[3][0])), (*foot[:2], 180, OVAL), (st.xr, pick(140.0, 140.0), 90)]

    g, st = p.canvas(), Bar(pick(118.0, 104.0), pick(118.0, 104.0) + v)
    contour(g, [*cup(st, pick(516.0, 528.0), R), *p.entry(st, xh, pick(76.0, 64.0))])
    G["v"] = g

    g, w = p.canvas(), v * pick(0.78, 0.68)
    st, mid = Bar(pick(78.0, 68.0), pick(78.0, 68.0) + w), Bar(pick(276.0, 274.0), pick(276.0, 274.0) + w)
    contour(g, [*cup(mid, pick(538.0, 548.0), R * pick(0.92, 0.86)), (mid.xr, xh), (mid.xl, xh)])
    over, back = p.branch(st.xr, mid, y=p.at(350.0, 366.0), peak=pick(0.65, 0.70), turn=p.at(138.0, 130.0))
    c, m = (st.xl + mid.xr) / 2, xh / 2
    over, back = turned(over, c, m), turned(back, c, m)
    d, first, last = 26.0, over[0], back[-1]
    last = (*add(last[:2], polar(last[2][0], 1.5)), last[2])  # a little way into the stem, which begins to turn there
    contour(g, [
        (mid.xl + d, first[1] + d * 2.4), (first[0], first[1], (None, first[2][1]), first[3]), *over[1:], *p.entry(st, xh, pick(50.0, 46.0), pick(80.0, 76.0)), *back[:-1],
        (last[0], last[1], (last[2][0], None)), (mid.xl + d, last[1] + d * 2.0),
    ])
    G["w"] = g

    # x: a stem that leans back, crossed by a hairline with a pearl at both ends
    g, t = p.canvas(), v * pick(0.98, 0.94)
    a, y = p.leg((pick(402.0, 414.0), 0.0), (pick(208.0, 200.0), xh), t, "right"), pick(112.0, 112.0)
    neck = pick(70.0, 78.0)
    contour(g, [
        *p.entry(Bar(a.left(xh), a.right(xh)), xh, pick(76.0, 62.0), pick(92.0, 86.0))[:-1], (a.left(xh - neck), xh - neck), (a.left(y + 14), y + 14, a.down, 1.0),
        *train(p, a.right(0.0) + pick(4.0, 2.0), a.right(0.0) + pick(34.0, 32.0), pick(582.0, 590.0), pick(104.0, 106.0)), (a.right(y), y, a.up),
    ])
    r = R * pick(0.94, 0.90)
    c, m, px, py = pick(302.0, 304.0), xh / 2, pick(484.0, 492.0), top - r - 6.0
    rise = math.degrees(math.atan2(py - m, px - c))
    for _ in range(4):  # the pearl hangs below the end of the hairline, whose middle runs through (c, m)
        d = math.radians(rise)
        off = r - h * 0.55
        rise = math.degrees(math.atan2(py + math.cos(d) * off - m, px - math.sin(d) * off - c))
    t = h * 1.08 * math.hypot(math.cos(math.radians(rise)) + p.k * math.sin(math.radians(rise)), math.sin(math.radians(rise)))
    pearl = p.pin(px, py, r, rise, t)
    contour(g, [*pearl, *turned(pearl, c, m)])
    G["x"] = g

    # z: a flat head, a heavy diagonal, and the loop of French handwriting
    g = p.canvas()
    x0, x1, t = pick(92.0, 78.0), pick(506.0, 516.0), v * pick(0.80, 0.74)
    d = p.leg((pick(128.0, 118.0), 0.0), (x1 - 8 - t * 1.50, xh), t, "left")
    contour(g, [*p.spur(x0, xh, pick(120.0, 122.0), -1, -1), (x1 - 8, xh), (x1 - 8, xh - h * 0.5), (d.right(0), 0), (d.left(0), 0), (d.left(xh - h), xh - h)])
    st, yt = Bar(pick(366.0, 356.0), pick(366.0, 356.0) + v * pick(0.88, 0.82)), pick(104.0, 108.0)
    down = p.deep(g, st, pick(152.0, 142.0), pick(100.0, 88.0))
    xt = pick(338.0, 334.0)
    contour(g, [
        (d.right(30) - 34, 30), (d.right(58), 58, (None, 36), 1.0), (xt, yt, 0, OVAL), (st.xr, pick(-6.0, -6.0), -90), *down[:-1], (st.xl, down[-1][1], (down[-1][2][0], 90)), (st.xl, pick(-14.0, -14.0), 90, OVAL),
        (xt - 8, yt - h, 180, OVAL), (d.right(0) - 30, 0, (218, None)), (d.right(0) - 60, 0),
    ])
    G["z"] = g
    return G
