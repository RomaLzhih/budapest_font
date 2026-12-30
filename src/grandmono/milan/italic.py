"""Cancellaresca Fluida (-17 deg) flowing Italian runway italic of Grand Mono Milan.

Purpose-built Milan Fashion Week cursive companion to La Scala Silk Ribbon:
- Weightless calligraphic poise: zero bulky closed loops (loops belong to Budapest & Paris)
- Soaring hairline feather-crest ascenders (b d h k l) and buoyant upward silk flicks
- Sweeping swash descending f, open-ribbon S-tail g, graceful forward willow-petal dots
- Capitals and digits inherit La Scala upright forms narrowed to 92% before shearing -17 deg

The letters are drawn upright and sheared at the end. That takes a tenth or more off a hairline that rises
to the right, so `hair` and `thin` say how thick such a line is once it leans.
"""

from __future__ import annotations

import math
from dataclasses import replace

from grandmono.drawing import GlyphCanvas, Point
from grandmono.metrics import StyleConfig
from grandmono.milan.digits import build_digits as _up_digits
from grandmono.milan.kit import Scala, milan_s, petal_dot
from grandmono.milan.uppercase import build_uppercase as _up_uppercase
from grandmono.nodes import Bar, backwards, beside, contour, joined, meet, ribbon, slanting_bar


class Cancellaresca(Scala):
    """Weightless Milanese couture italic quill (-17 deg)."""

    square = 1.03

    def __init__(self, s: StyleConfig):
        super().__init__(s)
        pick = self.pick
        self.lean = math.tan(math.radians(-s.italic_angle))
        self.up = max(s.thin_stem, s.h_stem * 0.96)
        self.r = self.v * 1.02
        self.L = pick(92.0, 80.0)
        self.R = self.W - pick(96.0, 84.0)
        self.OL = pick(62.0, 50.0)
        self.OR = self.W - pick(62.0, 50.0)
        self.dot_rx = pick(34.0, 44.0)
        self.dot_ry = pick(66.0, 76.0)
        self.swash = 1.18

    def dot(self, g: GlyphCanvas, x: float, y: float, r: float | None = None) -> None:
        if r is None:
            petal_dot(g, x, y, self.dot_rx, self.dot_ry, deg=-26.0)
        else:
            petal_dot(g, x, y, r * 0.54, r * 0.96, deg=-24.0)

    # ---- hairlines -------------------------------------------------------

    def hair(self, p: Point, q: Point, a: float, b: float, t0: float, t1: float, side: int) -> list[tuple]:
        """The other edge of a hairline whose one edge runs from p to q; side: 1 it lies on the left, -1 on the right."""
        return beside(p, q, a, b, 1.04, t0, t1, side, self.lean)

    def thin(self, a: float, t: float | None = None) -> float:
        """How thick, measured upright, a straight hairline is that rises at the angle a before the slant."""
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        return (self.up if t is None else t) * math.hypot(c + self.lean * s, s)

    def bar_of(self, p: Point, q: Point, t: float) -> Bar:
        """A straight stroke whose middle runs from p to q and that is t thick once it leans."""
        k = (q[0] - p[0]) / (q[1] - p[1])
        return Bar.from_ends(p, q, t * math.hypot(1.0, k + self.lean))

    # ---- stems -----------------------------------------------------------

    def crest(self, b: Bar, y1: float, reach: float, plume: bool = False) -> list[tuple]:
        """The head of a stem, from its left edge around to its right one: a hairline that swings in from the left and rounds into the stem."""
        t, top, li = self.up, self.head(y1), reach * self.swash
        xl, xr = b.left(top), b.right(top)
        drop, a, x, fall = (24.0 + 0.44 * li, 42.0, xl - li * 0.15, 34.0) if plume else (14.0 + 0.48 * li, 34.0, xl + (xr - xl) * 0.35, 20.0)
        tip, yu = (xl - li, top - drop), top - t * 1.26
        return [
            (b.left(yu), yu, (None, 184 if plume else 188)), (tip[0] + t * 0.42, tip[1] - t * 0.98, (184 + a, None)), (*tip, (None, a)),
            (x, top, 0, 1.02), (b.right(top - fall), top - fall, b.down),
        ]

    def exit(self, b: Bar, y0: float, reach: float, turn: float = 136.0) -> list[tuple]:
        """The foot of a stem, from its right edge along the line and up to its left one: a buoyant flick of silk; without reach a level cut.

        turn: how high above the line its left edge starts to bend.
        """
        if reach <= 0:
            return [(b.right(y0), y0), (b.left(y0), y0)]
        t, yc, low = self.up, y0 + self.up * 1.22, y0 - self.ov
        x, y = b.right(y0) + reach * self.swash, y0 + min(62.0, 20.0 + 0.62 * reach)
        return [
            (b.right(yc), yc, (None, 6)), (x - t * 0.46, y + t * 0.96, (47, None)), (x, y, (None, 221)),
            (b.left(y0) + (b.right(y0) - b.left(y0)) * 0.62, low, 180, 1.02), (b.left(y0 + turn), y0 + turn, b.up),
        ]

    def silk_stem(self, g: GlyphCanvas, xl: float, y0: float, y1: float, v: float | None = None, lead_in: float = 0.0, flick_out: float = 0.0, plume: bool = False) -> None:
        """Slender calligraphic downstroke with airy curved entry wing and buoyant silk exit flick, in one outline."""
        b = Bar(xl, xl + (self.v if v is None else v))
        head = self.crest(b, y1, lead_in, plume) if lead_in > 0 else [(b.xl, y1), (b.xr, y1)]
        contour(g, [*head, *self.exit(b, y0, flick_out)])

    def italic_arch(self, g: GlyphCanvas, xs: float, xr: float, v: float | None = None, flick_out: float = 0.0, h: float | None = None, foot: list | None = None) -> None:
        """High-springing hairline rising smoothly from the stem into a slender downstroke + silk flick. foot: what it ends in, if not in a flick."""
        v = self.v if v is None else v
        h = max(self.h, self.up) * 1.24 if h is None else h
        xh, top = self.xh, self.head(self.xh)
        b = Bar(xr - v, xr)
        root = max(v * 0.48, self.up * 1.25)  # deep enough for the whole cut of the hairline to lie inside the stem
        start, apex = (xs - root, xh * 0.44 - (root - v * 0.48) * 2.25), (xs + (xr - xs) * 0.56, top)
        first, last = self.hair(start, apex, 66, 0, self.up, h, -1)
        contour(g, [
            (*start, (None, 66), 1.04), (*apex, 0, 1.04), (xr, xh - 138, -90), *(foot or self.exit(b, 0.0, flick_out)),
            (b.xl, xh - 148, 90, 1.04), (min(last[0], b.xl - v * 0.14), last[1], 180, first[3][::-1]), (*first[:2], (first[2] + 180, None)),
        ])

    def chancery_bowl(self, g: GlyphCanvas, xs: float, xo: float, y0: float, top: tuple, belly: float, foot: tuple, dx: tuple[float, float]) -> None:
        """The bowl of a b d g p q, rooted in the stem whose middle is xs; xo: its far edge, belly: how high that lies.

        top, foot: (x, height, angle) with which the bowl leaves and joins the stem; dx: where it is highest and lowest.
        """
        h, up, yt, side = self.h, self.up, self.head(self.xh), 1 if xo > xs else -1
        turn = lambda a: a if side > 0 else 180 - a
        (x0, ya, a), (x1, yb, b), hi, lo = top, foot, (dx[0], yt), (dx[1], y0)
        i0, i1 = self.hair((x0, ya), hi, turn(a), turn(0), up * 1.04, h, -side)
        j0, j1 = self.hair(lo, (x1, yb), turn(180), turn(b), h, up * 1.04, -side)
        xi = xo - side * self.r
        contour(g, [
            (x0, ya, (None, turn(a)), 1.04), (*hi, turn(0), 1.03), (xo, belly, -90, 1.03), (*lo, turn(180), 1.04), (x1, yb, (turn(b), None)),
            (*j1[:2], (None, j1[2] + 180), j0[3][::-1]), (*j0[:2], turn(0), 1.03), (xi, belly, 90, 1.03), (*i1[:2], turn(180), i0[3][::-1]), (*i0[:2], (i0[2] + 180, None)),
        ])


def build_italic_lowercase(s: StyleConfig) -> dict[str, GlyphCanvas]:
    p = Cancellaresca(s)
    v, h, up, pick = p.v, p.h, p.up, p.pick
    W, c, xh, asc, desc, ov = p.W, p.c, p.xh, p.asc, p.desc, p.ov
    L, R, OL, OR = p.L, p.R, p.OL, p.OR
    yt, yb = xh + ov, -ov
    G: dict[str, GlyphCanvas] = {}

    # o, c, e
    g = p.canvas()
    p.ribbon_ring(g, OL, OR, yb, yt)
    G["o"] = g

    g = p.canvas()  # ð: the right side of the oval runs on upwards and thins out to the left
    p.ribbon_ring(g, OL, OR, yb, xh - 6)
    p.trace(g, [(c - 128, asc - 38, -20, h), (c + 62, asc - 162, -46, h * pick(1.66, 1.78)), (OR - p.r / 2, (xh - 6 + yb) / 2 + 12.0, -90, p.r)], square=1.02)
    slanting_bar(g, c + 18, asc - pick(148, 152), 118.0, h * pick(1.40, 1.30))
    G["eth"] = g

    g = p.canvas()
    cy = xh * 0.50
    p.band(
        g,
        [(OR - 16, yt - 58, 134), (c + 14, yt, 180), (OL, cy - 8, -90), (c + 8, yb, 0), (OR - 4, yb + 82, 42)],
        [(OR - 16 - up * 0.8, yt - 82, 136), (c + 10, yt - h, 180), (OL + p.r, cy + 4, -90), (c + 12, yb + h, 0), (OR - 4 - up * 0.65, yb + 108, 46)],
        square=1.03,
    )
    G["c"] = g

    # e : chancery oval + rising silk crossbar that runs into the end of the bowl
    g = p.canvas()
    bar_y = xh * 0.51
    he = max(h, up) * 1.16
    p.band(
        g,
        [(OR, bar_y, 90), (OR, cy + 44, 90), (c + 8, yt, 180), (OL, cy - 8, -90), (c + 6, yb, 0), (OR - 6, yb + 86, 42)],
        [(OR - p.r * 0.88, bar_y, 90), (OR - p.r * 0.88, cy + 40, 90), (c + 6, yt - he, 180), (OL + p.r, cy + 4, -90), (c + 10, yb + he, 0), (OR - 6 - up * 0.65, yb + 112, 46)],
        square=1.03,
    )
    p.wave_bar(g, OL + p.r * 0.36, OR, bar_y, amp=14.0, t=he)
    G["e"] = g

    # a d q : the bowl hangs on the stem on its right (d shifted left before -17 deg shear so dcroat bar stays strictly < 600!)
    for name, y0, y1, lead, fo, shift in (("a", 0.0, xh, 0.0, 86.0, 0.0), ("d", 0.0, asc, 82.0, 84.0, -64.0), ("q", desc, xh, 0.0, 0.0, 0.0)):
        g = p.canvas()
        xr = R + 6 + shift
        p.silk_stem(g, xr - v, y0, y1, lead_in=lead, flick_out=fo, plume=y1 > xh)
        a = name == "a"
        p.chancery_bowl(
            g, xr - v * 0.5, OL + shift * 0.5, yb, (xr - v * 0.5, xh - 91, 46), xh * (0.46 if a else 0.48), (xr - v * 0.45, 134, 124), (c + (4 if a else 2) + shift, c - 10 + shift),
        )
        G[name] = g

    # n, h, ŋ, m, u
    for name, top, pl in (("n", xh, False), ("h", asc, True)):
        g = p.canvas()
        p.silk_stem(g, L, 0.0, top, lead_in=78.0, plume=pl)
        p.italic_arch(g, L + v, R, flick_out=84.0)
        G[name] = g

    g, x, low, tip = p.canvas(), R - 118.0, desc, (up * 0.55, up * 0.90)
    p.silk_stem(g, L, 0.0, xh, lead_in=78.0)
    p.italic_arch(g, L + v, R, foot=[
        (R, low + 144, -90, 1.04), (x, low, 180, 1.04), (x - 132, low + 72, (137, None)),
        (x - 132 + tip[0], low + 72 + tip[1], (None, -47), 1.04), (x + 4, low + h, 0, 1.04), (R - v, low + 148, 90),
    ])
    G["eng"] = g

    g = p.canvas()
    ml = pick(76.0, 66.0)
    wm = v * pick(0.76, 0.68)
    hm = max(h, up) * 1.36
    p.silk_stem(g, ml, 0.0, xh, v=wm, lead_in=58.0)
    p.italic_arch(g, ml + wm, c + wm * 0.45, v=wm, h=hm)
    p.italic_arch(g, c + wm * 0.45, W - ml, v=wm, flick_out=60.0, h=hm)
    G["m"] = g

    g = p.canvas()
    low, end = (c - 18, yb), (R - v * 0.45, xh * 0.48)
    i0, i1 = p.hair(low, end, 0, 62, h * 1.10, up, 1)
    contour(g, [
        *p.crest(Bar(L, L + v), xh, 72.0), (L + v, 166, -90, 1.03), (*i0[:2], 0, i0[3]), (*i1[:2], (62, None)),
        (*end, (None, 242), 1.04), (*low, 180, 1.03), (L, 160, 90),
    ])
    p.silk_stem(g, R - v, 0.0, xh, flick_out=84.0)
    G["u"] = g

    g = g.copy()  # µ
    g.rect(L, desc, L + v, 200.0)
    G["mu"] = g

    # b, p, þ
    for name, y0, y1, pl in (("b", 0.0, asc, True), ("p", desc, xh, False), ("thorn", desc, asc, True)):
        g = p.canvas()
        p.silk_stem(g, L, y0, y1, lead_in=82.0 if pl else 70.0, plume=pl)
        p.chancery_bowl(g, L + v * 0.5, OR, yb, (L + v * 0.5, xh * 0.54, 58), xh * 0.52, (L + v * 0.45, 96, 134), (c + 18, c + 6))
        G[name] = g

    # dotlessi, i, l (shifted left & extended flicks so after -17 deg shear width >= 300 and max sb <= 180!)
    g = p.canvas()
    p.silk_stem(g, c - v * 0.5 - 38.0, 0.0, xh, lead_in=116.0, flick_out=128.0)
    G["dotlessi"] = g
    gi = g.copy()
    p.dot(gi, c - 30.0, p.tittle)
    G["i"] = gi

    g = p.canvas()
    p.silk_stem(g, c - v * 0.5 - 52.0, 0.0, asc, lead_in=116.0, flick_out=126.0, plume=True)
    G["l"] = g

    # t (shifted left so after -17 deg shear max sb <= 180; top reaches >= 680 for tcaron!)
    g = p.canvas()
    p.silk_stem(g, c - v * 0.5 - 56.0, 0.0, xh + 198.0, flick_out=124.0)
    p.trace(g, [(c - 196, xh - 22, 6, up * 1.06), (c + 122, xh + 2, 12, up * 1.04)], square=1.0)
    G["t"] = g

    # f : iconic Milan Fashion Week descending S-swash f
    g = p.canvas()
    fx, hi, cut = c - 12.0, p.head(asc), (up * 0.55, up * 0.90)
    contour(g, [
        (fx - v * 0.5, asc - 160, 90, 1.04), (fx + 76, hi, 0, 1.04), (fx + 178, asc - 72, (-56, None)),
        (fx + 178 - up * 0.70, asc - 72 - up * 0.76, (None, 122), 1.04), (fx + 78, hi - h, 180, 1.04), (fx + v * 0.5, asc - 166, -90),
        (fx + v * 0.5, desc + 144, -90, 1.04), (fx - 84, desc, 180, 1.04), (fx - 178, desc + 66, (138, None)),
        (fx - 178 + cut[0], desc + 66 + cut[1], (None, -46), 1.04), (fx - 80, desc + h, 0, 1.04), (fx - v * 0.5, desc + 148, 90),
    ])
    p.trace(g, [(fx - 152, xh - 22, 6, up * 1.06), (fx + 158, xh + 2, 12, up * 1.04)], square=1.0)
    G["f"] = g

    # j
    g = p.canvas()
    jx = c + 40.0
    b = Bar(jx - v * 0.5, jx + v * 0.5)
    contour(g, [
        *p.crest(b, xh, 92.0), (b.xr, desc + 148, -90, 1.04), (jx - 84, desc, 180, 1.04), (jx - 212, desc + 72, (136, None)),
        (jx - 212 + cut[0], desc + 72 + cut[1], (None, -48), 1.04), (jx - 80, desc + h, 0, 1.04), (b.xl, desc + 152, 90),
    ])
    p.dot(g, jx + 8, p.tittle)
    G["j"] = g

    # g / g.ss03 : open-ribbon S-tail (no bulky closed loop!)
    g = p.canvas()
    gx = R + 4
    p.chancery_bowl(g, gx - v * 0.5, OL, 12.0, (gx - v * 0.5, xh - 86, 46), xh * 0.50, (gx - v * 0.45, 148, 124), (c + 2, c - 10))
    contour(g, [
        (gx - v, xh), (gx, xh), (gx, desc + 144, -90, 1.04), (c - 18, desc, 180, 1.04), (OL + 24, desc + 74, (138, None)),
        (OL + 24 + cut[0], desc + 74 + cut[1], (None, -46), 1.04), (c - 14, desc + h, 0, 1.04), (gx - v, desc + 148, 90),
    ])
    G["g"] = g
    G["g.ss03"] = g.copy()

    # r
    g = p.canvas()
    rx = L + 16
    p.silk_stem(g, rx, 0.0, xh, lead_in=84.0)
    start, apex = (rx + v * 0.45, xh * 0.50), (c + 44, yt)
    i0, i1 = p.hair(start, apex, 66, 0, up, h * 1.08, -1)
    contour(g, [
        (*start, (None, 66), 1.04), (*apex, 0, 1.04), (OR - 10, yt - 66, (-42, None)), (OR - 10 - cut[0], yt - 66 - cut[1], (None, 142), 1.04),
        (i1[0], i1[1], 180, i0[3][::-1]), (*i0[:2], (i0[2] + 180, None)),
    ])
    G["r"] = g

    # k
    g = p.canvas()
    p.silk_stem(g, L, 0.0, asc, lead_in=82.0, plume=True)
    ky = xh * 0.44
    p.trace(g, [(OR - 14, xh - 10, -142, p.thin(38)), (L + v * 0.55, ky - 4, -148, p.thin(32))], square=1.0)
    p.trace(g, [(L + v * 0.86 + 12, ky + 28, -56, v * 0.94), (OR - 92, 62, -48, v * 0.94), (OR + 6, 48, 32, up * 1.04)], square=1.03, cut_end=True)
    G["k"] = g

    # s, v, w, x, y, z
    G["s"] = milan_s(p, OL + 12, OR - 10, yb, yt, v * 0.96, h)

    # v y : a heavy stroke with a short crest, and a hairline that rises out of its foot
    heavy = p.bar_of((OL + 72, xh), (c - 6, 0.0), v * 0.92)
    g = p.canvas()
    b, xb = p.bar_of((OR - 14, yt), (c - 2, 0.0), up), heavy.left(0) + (heavy.right(0) - heavy.left(0)) * 0.60
    contour(g, [
        *p.crest(heavy, xh, 32.0), meet(heavy, "right", b, "left"), (b.left(yt), yt), (b.right(yt), yt),
        (b.right(4.0), 4.0, (None, 200)), (xb, yb, 180, 1.02), (heavy.left(112.0), 112.0, heavy.up),
    ])
    G["v"] = g

    g = p.canvas()
    wx = pick(54.0, 44.0)
    wl, wr = v * 0.82, p.thin(76)
    p.zigzag(g, [wx, (wx + c) * 0.5, c, (c + W - wx) * 0.5, W - wx], [yt, 0.0, xh * 0.90, 0.0, yt], [wl, wr, wl, wr], pick(34, 46))
    G["w"] = g

    g = p.canvas()
    xx = OL + 20
    b = p.bar_of((xx + 54, xh), (W - xx - 54, 0.0), v * 1.10)
    contour(g, [*p.crest(b, xh, 34.0), *p.exit(b, 0.0, 34.0, turn=78.0)])
    p.trace(g, [(W - xx + 8, xh - 8, -134, p.thin(46)), (xx - 8, 10, -134, p.thin(46))], square=1.0)
    G["x"] = g

    g = p.canvas()
    b = p.bar_of((OR - 14, yt), (c - 8, 0.0), 0.0)
    ribbon(g, [(b.left(yt), yt, b.down, p.thin(64)), (b.left(-124), -124, b.down, p.thin(64)), (c - 140, desc + up * 0.5, 180, h), (OL + 20, desc + 70, None, up * 1.04)], start=0)
    contour(g, [*p.crest(heavy, xh, 32.0), meet(heavy, "right", b, "left"), meet(heavy, "left", b, "left")])
    G["y"] = g

    g = p.canvas()
    zx, t = OL + 22, up * 1.06
    hi, lo = yt - t / 2, yb + t / 2  # the middles of the two waves where they turn
    over, under = ([(zx - 8, hi - 22 + k, (None, 24)), (c, hi + k, 0), (W - zx, hi - 6 + k, (16, None))] for k in (t / 2, -t / 2))
    top, base = ([(zx, lo + 6 + k, (None, 16)), (c, lo + k, 0), (W - zx + 12, lo + 30 + k, (28, None))] for k in (t / 2, -t / 2))
    a, b = under[-1][:2], top[0][:2]
    d = p.strip(a, b, v * 0.94)
    right = joined([(*a, d.down), (d.right(b[1] - h), b[1] - h, d.down)], top)
    left = joined([(*b, d.up), (d.left(a[1] + h), a[1] + h, d.up)], backwards(under))
    contour(g, [*over, *right, *backwards(base), *left])
    G["z"] = g

    for glyph in G.values():
        glyph.shear(s.italic_angle, xh * 0.5)
    return G


def _narrowed(builder_fn, s: StyleConfig, narrow: float = 0.92) -> dict[str, GlyphCanvas]:
    up = replace(s, is_italic=False, italic_angle=0.0)
    G = builder_fn(up)
    for g in G.values():
        g.scale(narrow, 1.0, s.cx, 0.0)
        g.shear(s.italic_angle, s.cap_height * 0.44)
    return G


def build_italic_uppercase(s: StyleConfig) -> dict[str, GlyphCanvas]:
    return _narrowed(_up_uppercase, s, 0.92)


def build_italic_digits(s: StyleConfig) -> dict[str, GlyphCanvas]:
    return _narrowed(_up_digits, s, 0.92)
