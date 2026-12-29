"""Plaque italic: the upright capitals and figures slanted, and a cursive lowercase.

The lowercase is what the pen adds to the engraved card: a single-storey a,
ascenders that loop over (b h k l), descenders that sweep to the left
(f g j y), strokes that enter from the left and leave with an upward flick.
It is drawn without its slant, on the same graver as the upright, and leans
over at the end together with everything else.
"""

from __future__ import annotations

import math

from budapest.beitie.kit import ABOVE
from budapest.drawing import GlyphCanvas
from budapest.metrics import StyleConfig
from budapest.plaque.digits import build_digits
from budapest.plaque.kit import FINE, SPURS, Cap, Corners, Graver, edge, level_width, outline, reverse, root, spur
from budapest.plaque.lowercase import s_curve
from budapest.plaque.uppercase import build_uppercase

ROUND = 1.12  # squareness of the cursive rounds; the upright's are squarer
RIGHT_SPUR = Corners((None, spur()))
LEFT_SPUR = Corners((spur(), None))


def _slanted(glyphs: dict[str, GlyphCanvas], s: StyleConfig, height: float, offset: float) -> dict[str, GlyphCanvas]:
    """Lean every glyph and put it back `offset` right of the middle of the cell, where it looks centred."""
    for g in glyphs.values():
        g.shear(s.italic_angle, pivot_y=height * 0.45)
        g.center_x_in_cell(s.cx + offset)
    return glyphs


def build_italic_uppercase(s: StyleConfig) -> dict[str, GlyphCanvas]:
    return _slanted(build_uppercase(s), s, s.cap_height, 10.0)


def build_italic_digits(s: StyleConfig) -> dict[str, GlyphCanvas]:
    return _slanted(build_digits(s), s, s.fig_height, 6.0)


class Quill(Graver):
    """The cursive strokes, before the slant: it moves the baseline to the left and the x-height to the right.

    `head` and `foot` of a stem are the finishes of its (left, right) corner, or a cap: `entry` or `loop`.
    """

    def __init__(self, s: StyleConfig):
        super().__init__(s)
        self.up = s.thin_stem * 1.09  # an upstroke: the slant takes 9% of its thickness away
        self.L, self.R = self.pick(87.0, 76.0), self.pick(501.0, 512.0)  # outer edges of the stems of n
        self.top, self.low = self.xh + self.ov * 0.8, -self.ov

    # ---- how a stem starts ---------------------------------------------

    def entry(self, xl, v=None, reach=73.0, lean=0.0) -> Cap:
        """The stroke that comes in from the left and becomes a stem with its left edge at xl.

        lean: how far the stem moves to the right for every unit it goes down.
        """
        v, t, y1 = self.v if v is None else v, self.up * 0.84, self.xh
        low = 62.0 + t
        return Cap((xl + v, y1), [
            ("C", (xl + v * 0.50, y1 - 7), (xl - reach * 0.26, y1 - 40), (xl - reach, y1 - 108)),
            ("L", (xl - reach, y1 - 108 - t)),
            ("C", (xl - reach * 0.60, y1 - 72 - t), (xl - reach * 0.30, y1 - 60 - t), (xl + lean * low, y1 - low)),
        ])

    def loop(self, g, xl) -> Cap:
        """The ascender of b h k l: a thin stroke out of the stem that turns over and comes down as the stem."""
        v, t, h = self.v, self.up * self.pick(0.96, 0.84), self.h * self.pick(0.92, 0.80)
        xr, top, gap = xl + v, self.asc + 18, self.pick(75.0, 60.0)
        x1, y, y0 = xr + gap + t, top - self.pick(116.0, 122.0), 474.0
        y1 = y0 + t * 1.26
        inner = [(xr, y1, 38), (x1 - t, y, 90), (xr + gap * 0.44, top - h, 180), (xr, y - 16, -90), (xr, y1, -90)]
        outline(g, inner[0][:2], edge(inner, 1.04), hole=True)
        return Cap((xr, y0), edge([(xr, y0, 36), (x1, y, 90), (xl + (x1 - xl) * 0.57, top, 180), (xl, y - 10, -90)], 1.04))

    # ---- stems ---------------------------------------------------------

    def post(self, g, xl, head, foot, v=None, y0=0.0) -> None:
        """A stem that stands on y0."""
        v, y1 = self.v if v is None else v, self.xh
        self.band(g, [(xl, y1, -90), (xl, y0, -90)], [(xl + v, y1, -90), (xl + v, y0, -90)], head=head, foot=foot)

    def _flick(self, xl, v, reach, base=0.0) -> tuple[list, list]:
        """Left and right edge of a stem's foot that turns and leaves the letter to the right."""
        h, xr, y, low = self.h * 0.95, xl + v, base + 128.0, base + self.low
        tip, cut = (xr + reach, base + 46.0), self.up * 0.80 * max(v / self.v, 0.80)
        turn = min(29.0, reach * 0.30)  # a short flick has to turn sooner, or its upper edge waves
        return (
            [(xl, y, -90), (xl + v * 0.98, low, 0), (*tip, 44)],
            [(xr, y - 6, -90), (xr + turn, low + h, 0), (tip[0], tip[1] + cut, 46)],
        )

    def flick(self, g, xl, head, y1=0.0, reach=95.0, base=0.0) -> None:
        """A stem that leaves the letter to the right. y1: its height, if no cap gives it."""
        left, right = self._flick(xl, self.v, reach, base)
        self.band(g, [(xl, y1, -90), *left], [(xl + self.v, y1, -90), *right], square=ROUND, head=head)

    def sweep(self, g, xr, head, reach) -> None:
        """A stem that runs down below the baseline and sweeps out to the left (g j y)."""
        low, x, y1 = self.desc - 6, xr - self.v, self.xh
        end = self.end("bl", xr - reach, self.desc + self.pick(58, 66), False, 0.98)
        self.band(
            g,
            [(xr, y1, -90), (xr, low + 200, -90), (xr - reach * 0.50, low, 180), end[0]],
            [(x, y1, -90), (x, low + 198, -90), (xr - reach * 0.53, low + self.h * 0.97, 180), end[1]],
            fit=[(1, 1, self.mean)], head=_swapped(head), spur_end=2, square=ROUND,
        )

    def spring(self, g, xs, xr, v=None, h=None, t=None, branch=132.0, reach=0.0, foot=None, turned=False) -> None:
        """The arch of n: a thin stroke that grows out of a stem's edge xs, swings over and comes down as a stem to xr.

        reach: the stem leaves with a flick that long; without one it stands on the baseline.
        turned: by 180 degrees, for u and y; `foot` is then the start of the left stem.
        """
        v, h, t = self.v if v is None else v, self.h * 0.98 if h is None else h, self.up if t is None else t
        w, xh = xr - xs, self.xh
        yo, xt = xh - branch, xs + w * 0.60
        one = [root((xs, yo, 60)), (xs, yo, 60), (xt, self.top, 0), (xr, xh - 178, -90)]
        two = [(xs - 44, yo - t * 2.9, None), (xs, yo - t * 2.9, 90), (xs + (w - v) * 0.64, self.top - h, 0), (xr - v, xh - 184, -90)]
        left, right = self._flick(xr - v, v, reach) if reach else ([(xr - v, 0, -90)], [(xr, 0, -90)])
        one, two = one + right, two + left
        if turned:
            one, two = ([(xs + xr - x, xh - y, None if a is None else a + 180) for x, y, a in nodes] for nodes in (one, two))
        self.band(g, one, two, fit=[(1, 1, t * 1.04), (2, 2, (v + h) / 2 * 1.02)], foot=_swapped(foot), square=ROUND)

    # ---- other parts ---------------------------------------------------

    def pod(self, g, xl, xs) -> None:
        """The bowl of a d g q, left of the stem edge xs: a level roof, round on the left, and a thin stroke back up into the stem."""
        v, h, t, xh = self.v, self.h, self.up, self.xh
        w, m = xs - xl, xh * 0.475
        rise = (xs, 150, 55)
        one = [(xs + 44, xh, 180), (xl + w * 0.62, xh, 180), (xl, m, -90), (xl + w * 0.40, self.low, 0), rise, root(rise, 1)]
        two = [
            (xs + 44, xh - h, 180), (xl + w * 0.66, xh - h, 180), (xl + v, m, -90),
            (xl + w * self.pick(0.43, 0.485), self.low + h * 0.95, 0), (xs, 150 + t * 2.7, 90), (xs + 44, 150 + t * 2.7, None),
        ]
        mean = (v + h) / 2 * 1.02
        self.band(g, one, two, fit=[(1, 1, mean), (2, 2, mean), (3, 3, t * 1.04)], square=ROUND)

    def cup(self, g, xl, points: list[float], xr, thick, thin, flat, reach=73.0) -> None:
        """v and w: in from the left at xl, down and up through the points on the baseline, up to xr, where the stroke bends in."""
        xh, end = self.xh, points[-1] + flat / 2
        w = thick
        for _ in range(8):  # level width of the first stroke, and where its left edge meets the baseline
            foot = points[0] - flat / 2 if len(points) > 1 else end - w
            w = level_width((xl, xh), (foot, 0), thick)
        xs, ys = [xl], [xh]
        for a, b in zip(points, points[1:]):
            xs += [a, (a + b) / 2]
            ys += [0.0, xh * 0.94]
        head = self.entry(xl, w, reach, (foot - xl) / xh)
        self.zigzag(g, xs + [end], ys + [0.0], [thick, thin] * (len(points) - 1) + [thick], flat, cap=head)
        # the last stroke
        y = xh - 104.0
        a = math.degrees(math.atan2(y, xr - thin - end)) - 5
        # it grows out of the foot, which is w wide, and stays inside it on the left
        slope = math.radians(a)
        foot = max(end - thin * 0.62, end - w + 1 + thin / 2 / math.sin(slope) - 8 / math.tan(slope))
        self.trace(g, [
            (foot, -8, a, thin), (xr - thin * 0.54, y, 87, thin * 1.06), (xr - thin * 1.02, xh - thin * 0.20, 138, thin * 0.86),
        ], square=0.96, clip=[ABOVE(0.0)])


def _swapped(end):
    """The finishes of a (left, right) corner for a stroke whose first edge is the right one. Caps fit either way."""
    return Corners(reversed(end)) if isinstance(end, Corners) else end


def build_italic_lowercase(s: StyleConfig) -> dict[str, GlyphCanvas]:
    p = Quill(s)
    v, h, t, pick = p.v, p.h, p.up, p.pick
    xh, asc, desc, L, R, top, low = p.xh, p.asc, p.desc, p.L, p.R, p.top, p.low
    xi, hv, mean, c = R - v, v / 2, p.mean * 1.02, p.c
    OL, OR = pick(71.0, 60.0), p.W - pick(71.0, 60.0)
    G: dict[str, GlyphCanvas] = {}

    # a d g q: the pod and a stem on its right
    PL = pick(58.0, 47.0)
    g = p.canvas()
    p.pod(g, PL, xi)
    p.flick(g, xi, RIGHT_SPUR, xh)
    G["a"] = g

    g = p.canvas()
    p.pod(g, PL - 11, xi - 11)
    p.flick(g, xi - 11, LEFT_SPUR, asc)
    G["d"] = g

    g = p.canvas()
    p.pod(g, PL + 6, xi + 6)
    p.sweep(g, R + 6, RIGHT_SPUR, pick(391.0, 400.0))
    G["g"] = g
    G["g.ss03"] = g.copy()

    g = p.canvas()
    p.pod(g, PL + 2, xi + 2)
    p.flick(g, xi + 2, RIGHT_SPUR, xh, 71.0, desc + 6)
    G["q"] = g

    # h n r u m
    for name in "hn":
        g = p.canvas()
        p.post(g, L, p.loop(g, L) if name == "h" else p.entry(L), SPURS)
        p.spring(g, L + v, R, reach=95.0)
        G[name] = g

    g = p.canvas()
    x = L + pick(27.0, 24.0)
    xs, xe = x + v, R + 9
    p.post(g, x, p.entry(x), SPURS)
    end, yo = p.end("tr", xe, xh - pick(64.0, 72.0), False), xh - 132
    p.band(
        g,
        [root((xs, yo, 60)), (xs, yo, 60), (xs + (xe - xs) * 0.62, top, 0), end[0]],
        [(xs - 44, yo - t * 2.9, None), (xs, yo - t * 2.9, 90), (xs + (xe - xs) * 0.68, top - h, 0), end[1]],
        fit=[(1, 1, t * 1.04)], spur_end=2, square=ROUND,
    )
    G["r"] = g

    g = p.canvas()
    p.spring(g, L, xi, foot=p.entry(L), turned=True)
    p.flick(g, xi, RIGHT_SPUR, xh)
    G["u"] = g

    g = p.canvas()
    w, x0, x1 = v * pick(0.80, 0.70), pick(80.0, 69.0), pick(537.0, 546.0)
    mid, arch = (x0 + x1) / 2 + w / 2, (w, h * 0.90, t * pick(0.82, 0.74), 92.0)
    p.post(g, x0, p.entry(x0, w, 53.0), FINE, w)
    p.spring(g, x0 + w, mid, *arch, foot=FINE)
    p.spring(g, mid, x1, *arch, reach=60.0)
    G["m"] = g

    # b p
    g = p.canvas()
    x, r = L - 4, OR - 8
    w, m, xs, yo = r - x, xh * 0.49, x + v, xh - 126
    p.band(
        g,
        [(x, xh, -90), (x, 180, -90), (x + w * 0.50, low, 0), (r, m, 90), (xs + (r - xs) * 0.54, top, 180), (xs, yo, 238), root((xs, yo, 238), 1)],
        [(xs, xh, -90), (xs, 176, -90), (x + w * 0.52, low + h, 0), (r - v, m, 90), (xs + (r - xs) * pick(0.50, 0.45), top - h, 180),
         (xs, yo - t * 2.7, -90), (xs - 44, yo - t * 2.7, None)],
        fit=[(1, 1, mean), (2, 2, mean), (3, 3, mean), (4, 4, t * 1.04)], head=p.loop(g, x), square=ROUND,
    )
    G["b"] = g

    g = p.canvas()
    x, r = L + pick(29.0, 25.0), OR + pick(22.0, 16.0)
    xs, yo = x + v, xh - 132
    w = r - xs
    p.post(g, x, p.entry(x), SPURS, y0=desc)
    p.band(
        g,
        [root((xs, yo, 60)), (xs, yo, 60), (xs + w * 0.52, top, 0), (r, m, -90), (xs + w * 0.44, low, 180), (xs, 30, 158), root((xs, 30, 158), 1)],
        [(xs - 44, yo - t * 2.9, None), (xs, yo - t * 2.9, 90), (xs + w * pick(0.50, 0.44), top - h, 0), (r - v, m, -90), (xs + w * 0.44, low + h, 180),
         (xs, 34 + h * 1.02, 160), root((xs, 34 + h * 1.02, 160), 1)],
        fit=[(1, 1, t * 1.04), (2, 2, mean), (3, 3, mean)], square=ROUND,
    )
    G["p"] = g

    # c e o s
    m, xl = xh * 0.48, OL - 4
    g = p.canvas()
    end, tip = p.end("tr", OR - 16, xh - pick(92.0, 102.0), True), (OR + 29, 66.0)
    p.band(
        g,
        [end[0], (c + 16, top, 180), (xl, m, -90), (c + 18, low, 0), (*tip, 40)],
        [end[1], (c + 12, top - h, 180), (xl + v, m, -90), (c + 28, low + h, 0), (tip[0], tip[1] + t * 0.80, 42)],
        fit=[(1, 1, mean), (2, 2, mean)], spur_start=2, square=ROUND,
    )
    G["c"] = g

    g = p.canvas()  # one stroke: the bar rises from the left, bends up into the round and goes on around
    xr, y0, below, above = OR - 12, 200.0, t * 0.44, t * 0.56
    p.band(
        g,
        [(xl + hv, y0 - 14 - below, 2, 1.0), (c - 20, y0 + 4 - below, 12, 1.0),
         (xr, 352, 90), (c + 6, top, 180), (xl, m, -90), (c + 18, low, 0), (*tip, 40)],
        [(xl + hv, y0 - 14 + above, 2, 1.0), (c - 30, y0 + 4 + above, 12, 1.0),
         (xr - v, 356, 90), (c + 6, top - h, 180), (xl + v, m, -90), (c + 28, low + h, 0), (tip[0], tip[1] + t * 0.80, 42)],
        fit=[(2, 2, mean), (3, 3, mean), (4, 4, mean)], square=ROUND,
    )
    G["e"] = g

    g = p.canvas()
    p.ring(g, OL, OR, low, top + 2)
    G["o"] = g

    g = p.canvas()
    s_curve(p, g, OL + 13, OR - 13, low, top + 2, v * 0.985, h, -17.0, 10.0, pick(98.0, 108.0))
    G["s"] = g

    # f t
    g = p.canvas()  # from the hook below, up the stem, to the hook at the top
    x = c + 2
    low_end = p.end("bl", x - pick(195, 200), desc + pick(58, 66), True)
    top_end = p.end("tr", x + pick(190, 195), asc - pick(56, 66), False)
    p.band(
        g,
        [low_end[1], (x - 108, desc - 6 + h, 0), (x - hv, desc + 176, 90), (x - hv, asc - 180, 90), (x + 95, asc + 10, 0), top_end[0]],
        [low_end[0], (x - 97, desc - 6, 0), (x + hv, desc + 180, 90), (x + hv, asc - 176, 90), (x + 106, asc + 10 - h, 0), top_end[1]],
        fit=[(3, 3, p.mean)], fit_one=[(1, 1, p.mean)], spur_start=1, spur_end=2, square=ROUND,
    )
    p.bar(g, x - hv - pick(113, 98), x + hv + pick(124, 109), xh - h * 0.98, xh, LEFT_SPUR, RIGHT_SPUR)
    G["f"] = g

    g = p.canvas()
    x = c - 96
    p.flick(g, x, LEFT_SPUR, xh + 146, pick(153.0, 145.0))
    p.bar(g, x - pick(113, 98), x + v + pick(151, 136), xh - h * 0.98, xh, LEFT_SPUR, RIGHT_SPUR)
    G["t"] = g

    # i j l
    for name, dotted in (("i", True), ("dotlessi", False)):
        g = p.canvas()
        x = c - 54
        p.flick(g, x, p.entry(x, reach=pick(109.0, 98.0)), reach=pick(137.0, 127.0))
        if dotted:
            _dot(p, g, x + hv + 8)
        G[name] = g

    g = p.canvas()
    x = c + 48
    p.sweep(g, x + v, p.entry(x, reach=pick(120.0, 107.0)), pick(300.0, 309.0))
    _dot(p, g, x + hv + 8)
    G["j"] = g

    g = p.canvas()
    x = c - 120
    p.flick(g, x, p.loop(g, x), reach=pick(156.0, 147.0))
    G["l"] = g

    # k: the arm closes into a small bowl, and the leg leaves from there
    g = p.canvas()
    x, r, yo = L - 4, R - pick(16.0, 11.0), xh - 160
    xs, y0 = x + v, xh * 0.46
    w = r - xs
    p.post(g, x, p.loop(g, x), SPURS)
    p.band(
        g,
        [root((xs, yo, 60)), (xs, yo, 60), (xs + w * 0.60, top, 0), (r, xh - 126, -90), (xs + w * 0.42, y0 - h * 0.44, 188), (xs + 3, y0 - h * 0.44 - 10, 188)],
        [(xs - 44, yo - t * 2.6, None), (xs, yo - t * 2.6, 90), (xs + w * pick(0.58, 0.53), top - h * 0.96, 0), (r - v * 0.95, xh - 130, -90),
         (xs + w * 0.42, y0 + h * 0.44, 188), (xs + 3, y0 + h * 0.44 - 10, 188)],
        fit=[(1, 1, t), (2, 2, mean * 0.98), (3, 3, mean * 0.96)], square=ROUND,
    )
    tip = (R + 95, 68.0)
    p.trace(g, [
        (xs + w * 0.16, y0 - 6, -12, h * 0.80), (xs + w * 0.66, y0 * 0.50, -56, v * 0.98), (r + 4, low + h * 0.46, 0, h * 0.92), (*tip, 44, t * 0.60),
    ], square=1.04, cut_end=True)
    G["k"] = g

    # v w x y z
    g = p.canvas()
    p.cup(g, L + 9, [c - 15], R + 22, v * 0.97, t * 1.06, p.flat * 0.86)
    G["v"] = g

    g = p.canvas()
    a, b = pick(71.0, 62.0), pick(542.0, 549.0)
    p.cup(g, a, [a + (b - a) * 0.235, a + (b - a) * 0.70], b, v * pick(0.82, 0.70), t * pick(0.92, 0.82), p.flat * pick(0.72, 0.64), 53.0)
    G["w"] = g

    g = p.canvas()
    a, b = L - 6, R + 4
    wa = level_width((b, xh), (a + 82, 0), t) / 2
    p.diagonal(g, (b + 11 - wa, xh), (a + wa, 0), t, SPURS, SPURS)
    p.trace(g, [
        (a - 53, xh - 126, pick(52, 50), t * pick(0.585, 0.61)), (a + 38, top - h * 0.46, 0, h * 0.92), (c - 6, xh * 0.5, -66, v * 0.98),
        (b - 36, low + h * 0.46, 0, h * 0.92), (b + 67, 82, 46, t * 0.66),
    ], square=1.0, cut_start=True, cut_end=True)
    G["x"] = g

    g = p.canvas()
    p.spring(g, L, xi + 6, foot=p.entry(L), turned=True)
    p.sweep(g, R + 6, RIGHT_SPUR, pick(391.0, 400.0))
    G["y"] = g

    g = p.canvas()  # one outline: the bar at the top, the diagonal, and a foot that leaves with a flick
    a, b, k = L - 2, R + 4, h * 0.98
    w, tip = level_width((b, xh), (a, 0), t * 1.04), (b + 42, 62.0)
    c0, corner = reverse(p._corner((a, xh - k), (0.0, -1.0), (1.0, 0.0), spur()))
    _, under = reverse(((a, 0.0), edge([(a, 0, 0), (b - 91, 0, 0), (*tip, 42)])))
    over = edge([(a + w, k, 0), (b - 87, k, 0), (tip[0], tip[1] + t * 0.80, 44)])
    outline(g, (a, xh), [
        ("L", (b, xh)), ("L", (b, xh - k)), ("L", (a + w, k)), *over, ("L", tip), *under, ("L", (a, k)), ("L", (b - w, xh - k)), ("L", c0), *corner,
    ])
    G["z"] = g

    for g in G.values():
        g.shear(s.italic_angle, pivot_y=xh * 0.5)
    return G


def _dot(p: Quill, g: GlyphCanvas, x: float) -> None:
    w, t, y = p.pick(52.0, 68.0), p.pick(47.0, 58.0), p.pick(682.0, 692.0)
    g.rect(x - w, y - t, x + w, y + t)
