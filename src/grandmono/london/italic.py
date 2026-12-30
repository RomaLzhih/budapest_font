"""Oxford Bastarda / Gothic Cursive Italic (-12 deg) for Grand Mono London.

A purpose-built English Bastarda / Secretary Hand cursive companion to the
Westminster lancet upright:
- Pointed gothic almond (vesica piscis) bowls on o a b d p q c e g: curved
  flanks meeting at sharp pointed gothic apexes at top-right and bottom-left
- Broken-arch calligraphic shoulders on n h m u: taut thin rising diagonals
  snapping over a pointed gothic crest into heavy downstrokes with 42° flicks
- Tudor swept spire finials on b h k l d (no loops — loops belong to Budapest & Paris)
- Spindle-tapered descending f, tapered p/q, scythe g, single-story a, beaked v/w
- Drawn upright and sheared cleanly by s.italic_angle (-12 deg) at the end

A stem and everything that grows out of it is one outline, drawn node by node (nodes.py): strokes that
only lay on top of each other used to leave notches at the crests, the toes and the vertices.
"""

from __future__ import annotations

import math

from grandmono.drawing import GlyphCanvas
from grandmono.edges import Cap, edge, level_width, outline
from grandmono.london.digits import build_digits as _up_digits
from grandmono.london.kit import Lancet
from grandmono.london.uppercase import build_uppercase as _up_uppercase
from grandmono.metrics import StyleConfig
from grandmono.nodes import Bar, _d1, backwards, contour, cubic_at, curve, joined, slanting_bar


def corners(edge: list) -> list:
    """An edge whose two ends are corners."""
    sides = lambda n: n[2] if len(n) > 2 and isinstance(n[2], tuple) else (n[2], n[2]) if len(n) > 2 else (None, None)  # noqa: E731
    first, last = edge[0], edge[-1]
    return [(*first[:2], (None, sides(first)[1]), *first[3:]), *edge[1:-1], (*last[:2], (sides(last)[0], None))]


class Bastarda(Lancet):
    """Broad-edged English Gothic cursive quill hand."""

    square = 1.04

    def __init__(self, s: StyleConfig):
        super().__init__(s)
        pick = self.pick
        self.v = s.v_stem
        self.h = s.h_stem
        self.up = s.thin_stem * pick(1.12, 1.08)
        self.r = self.v * 1.02
        self.bar = self.h * 1.02
        self.L = pick(84.0, 72.0)
        self.R = self.W - pick(88.0, 76.0)
        self.OL = pick(56.0, 44.0)
        self.OR = self.W - pick(56.0, 44.0)
        self.tl = self.v * 0.96
        self.tr = self.up * 1.06
        self.dot_rx, self.dot_ry = self.stud

    # ---- ends of stems: corners from the left edge of the stem over its end to the right one ----

    def entry(self, xl: float, y: float, v: float | None = None, reach: float = 72.0) -> list:
        """The flag at the head of a stem of x-height."""
        v, t = self.v if v is None else v, self.up * 0.82
        tip = (xl - reach, y - reach * 0.62)
        return [(xl, y - reach * 0.52 - t * 0.72), (tip[0] + t * 0.42, tip[1] - t * 0.92), tip, (xl + v * 0.15, y + 14), (xl + v, y + 10)]

    def spire(self, xl: float, y: float, v: float | None = None, reach: float = 82.0) -> list:
        """The swept finial at the head of an ascender."""
        v, t = self.v if v is None else v, self.up * 0.78
        tip = (xl - reach, y - reach * 0.48)
        return [(xl, y - reach * 0.40 - t * 0.80), (tip[0] + t * 0.36, tip[1] - t * 0.92), tip, (xl + v * 0.08, y + 26), (xl + v, y + 18)]

    def foot(self, xl: float, v: float | None = None) -> list:
        """The slanting cut at the foot of a stem, from its right edge to its left one."""
        v = self.v if v is None else v
        return [(xl + v, v * 0.36), (xl, -8.0)]

    def toe(self, xl: float, v: float | None = None, reach: float = 96.0) -> list:
        """The foot of a stem that flicks up to the right, from its right edge round to its left one.

        The flick is equally thick all the way and parts from the stem in a small crisp corner.
        """
        v = self.v if v is None else v
        xr, t = xl + v, self.up * 0.86
        heel, tip = (xl + v * 0.72, -self.ov), (xr + reach, self.pick(78.0, 84.0))
        c = curve(heel, tip, 0.0, 44.0, 1.06)[1:]
        for i in range(161):  # where the upper edge of the flick comes out of the stem
            at, d = cubic_at(heel, c, i / 160), _d1(heel, c, i / 160)
            k = t / math.hypot(*d)
            x, y = at[0] - d[1] * k, at[1] + d[0] * k
            if x >= xr + 12.0:
                break
        rise = math.degrees(math.atan2(d[1], d[0]))
        return [
            (xr, y + 26.0, -90), (x, y, rise), (tip[0] - self.up * 0.52, tip[1] + self.up * 0.62, (44, None)),
            (*tip, (None, 224), 1.06), (*heel, 180, 1.02), (xl, 132.0, 90),
        ]

    def stem_flick(self, g: GlyphCanvas, xl: float, head: list, v: float | None = None, reach: float = 96.0) -> None:
        """A stem with a head and a toe."""
        contour(g, [*head, *self.toe(xl, v, reach)])

    def dagger(self, xl: float, y0: float, v: float | None = None) -> list:
        """A descender that tapers into a point, from its right edge to its left one."""
        v = self.v if v is None else v
        x = xl + v * 0.14
        return [(xl + v, 84.0, -90), (x + self.up * 0.56, y0 + 38.0, (-114, None)), (x, y0, (None, 96)), (xl, 40.0, 90)]

    def scythe(self, xl: float, xr: float, reach: float) -> list:
        """A stem that swings to the left below the line and ends in a point, from its right edge to its left one. reach: how far that lies from its middle."""
        x, low, t = (xl + xr) / 2, self.desc, self.up
        tip = (x - reach, low + 48)
        return [
            (xr, 10.0, -90), (x - 24, low + 16, -138), (x - 110, low - 8, 180), (*tip, (132, None)), (tip[0] + t * 0.66, tip[1] + t * 0.68, (None, -46)),
            (x - 108, low - 8 + self.h * 1.04, 0), (xl, 18.0, 90),
        ]

    # ---- arches ----------------------------------------------------------

    def arches(self, g: GlyphCanvas, head: list, xl: float, rights: list, v: float, h: float, reach: float, springs: list, foot: list | None = None) -> None:
        """n, h and m in one outline. xl: left edge of the first stem; rights: right edge of every stem after it.

        foot: what the last stem ends in, if not in a toe."""
        top, up = self.xh + self.ov, self.up * 0.96
        front, back = list(head), self.foot(xl, v)
        x0 = xl + v
        for i, (xr, spring) in enumerate(zip(rights, springs)):
            xi = xr - v
            peak = x0 + (xr - x0) * 0.58
            p0 = (x0 - v * 0.55, spring - 24.0)  # the rising hairline starts deep inside the stem
            d = (peak - p0[0], top - p0[1])
            n = (-d[1] / math.hypot(*d), d[0] / math.hypot(*d))
            crest, pit = (peak - 8.0, top), (peak - 4.0, top - h * 1.15 - 10.0)
            over = (p0[0] + n[0] * up * 0.25, p0[1] + n[1] * up * 0.25)
            under = (p0[0] - n[0] * up * 0.78, p0[1] - n[1] * up * 0.78)
            at = lambda a, b, x: (x, a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]))  # noqa: E731
            front += [at(over, crest, x0), (*crest, (None, -24), (0.60, 0.86)), (xr, top - 128.0, -90)]
            last = i == len(rights) - 1
            end = (foot or self.toe(xi, v, reach)) if last else self.foot(xi, v)
            inside = [(xi, top - 134.0, 90), (*pit, (142, None))] if pit[0] < xi - 12.0 else [at(under, pit, xi)]
            back = [*end, *inside, at(under, pit, x0), *back]
            x0 = xr
        contour(g, front + back)

    # ---- almonds ---------------------------------------------------------

    def almond(
        self,
        g: GlyphCanvas,
        xl: float,
        xr: float,
        y0: float,
        y1: float,
        v: float | None = None,
        h: float | None = None,
        tilt: float = 24.0,
    ) -> None:
        """Pointed Gothic almond (vesica piscis): smooth bowed flanks + crisp gothic points."""
        v = self.r if v is None else v
        h = self.h if h is None else h
        cx, cy = (xl + xr) / 2, (y0 + y1) / 2
        T, B = (cx + tilt, y1), (cx - tilt, y0)
        R, L = (xr, cy + 6.0), (xl, cy - 6.0)
        right_arc = edge([(T[0], T[1], -22), (R[0], R[1], -90), (B[0], B[1], -152)], 0.94)
        left_arc = edge([(B[0], B[1], 158), (L[0], L[1], 90), (T[0], T[1], 28)], 0.94)
        outline(g, T, right_arc + left_arc, hole=False)

        xi_l, xi_r = xl + v, xr - v
        yh = h * 1.16
        yi0, yi1 = y0 + yh, y1 - yh
        ti = tilt * 0.68
        Ti, Bi = (cx + ti, yi1), (cx - ti, yi0)
        Ri, Li = (xi_r, cy + 2.0), (xi_l, cy - 2.0)
        ir_arc = edge([(Ti[0], Ti[1], -26), (Ri[0], Ri[1], -90), (Bi[0], Bi[1], -148)], 0.92)
        il_arc = edge([(Bi[0], Bi[1], 154), (Li[0], Li[1], 90), (Ti[0], Ti[1], 32)], 0.92)
        outline(g, Ti, ir_arc + il_arc, hole=True)

    def almond_bowl(
        self,
        g: GlyphCanvas,
        xs: float,
        xr: float,
        y0: float = 0.0,
        y1: float | None = None,
        on_right: bool = True,
    ) -> None:
        """Curved pointed-almond gothic bowl rooted deeply into its stem (zero FreeType seams)."""
        y1 = self.xh if y1 is None else y1
        v, h, ov = self.r, self.h, self.ov
        yt, yb = y1 + ov, y0 - ov
        cy = (yt + yb) / 2
        yh = h * 1.12
        if on_right:
            top_x = xs + (xr - xs) * 0.54
            bot_x = xs + (xr - xs) * 0.44
            xi = xr - v
            rx = xs - v * 0.56
            one = [
                (rx, yt - 178, 46),
                (top_x, yt, -18),
                (xr, cy - 8, -90),
                (bot_x, yb, -162),
                (rx, yb + 114, 140),
            ]
            two = [
                (rx, yt - 178 - yh * 0.9, 52),
                (top_x - 8, yt - yh, -22),
                (xi, cy - 8, -90),
                (bot_x - 4, yb + yh, -158),
                (rx, yb + 114 + yh * 0.86, 136),
            ]
        else:
            top_x = xs + (xr - xs) * 0.46
            bot_x = xs + (xr - xs) * 0.56
            xi = xr + v
            rx = xs + v * 0.56
            one = [
                (rx, yt - 146, 140),
                (top_x, yt, 198),
                (xr, cy + 12, -90),
                (bot_x, yb, -18),
                (rx, yb + 174, 44),
            ]
            two = [
                (rx, yt - 146 - yh * 0.85, 136),
                (top_x + 4, yt - yh, 202),
                (xi, cy + 12, -90),
                (bot_x + 8, yb + yh, -22),
                (rx, yb + 174 + yh * 0.9, 50),
            ]
        self.band(g, one, two, square=0.96)


def build_italic_lowercase(s: StyleConfig) -> dict[str, GlyphCanvas]:
    b = Bastarda(s)
    v, h, hv, up, pick = b.v, b.h, b.v / 2, b.up, b.pick
    W, c, xh, asc, desc, ov = b.W, b.c, b.xh, b.asc, b.desc, b.ov
    L, R, OL, OR = b.L, b.R, b.OL, b.OR
    yt, yb = xh + ov, -ov
    G: dict[str, GlyphCanvas] = {}

    # n, h, m : Bastarda stems + broken gothic cursive arches
    g = b.canvas()
    b.arches(g, b.entry(L, xh), L, [R - 18], v, h, pick(78, 68), [280.0])
    G["n"] = g

    g = b.canvas()
    b.arches(g, b.spire(L, asc), L, [R - 18], v, h, pick(78, 68), [280.0])
    G["h"] = g

    g = b.canvas()
    ml = pick(58.0, 46.0)
    wm = v * pick(0.82, 0.72)
    b.arches(g, b.entry(ml, xh, wm, reach=52.0), ml, [c + wm * 0.46, W - ml - 14], wm, h * pick(0.94, 0.86), pick(64, 54), [264.0, 260.0])
    G["m"] = g

    # ŋ : n on the scythe of j
    g = b.canvas()
    b.arches(g, b.entry(L, xh), L, [R - 18], v, h, 0.0, [280.0], b.scythe(R - 18 - v, R - 18, 232.0))
    G["eng"] = g

    # u : inverted gothic cadence
    g = b.canvas()
    ul, ur = L + 6, R - 22
    xi, low, high = ur - v, pick(136.0, 86.0), pick(236.0, 206.0)  # where the rising hairline runs into the second stem
    rise = lambda y, y_stem: (xi - (y_stem - y) / math.tan(math.radians(56.0)), y, 56)  # noqa: E731
    toe = b.toe(xi, v, pick(78, 68))
    contour(g, [
        *b.entry(ul, xh), (ul + v, 142, -90), (ul + v + (xi - ul - v) * 0.31, yb + h * 1.12, 0), rise(pick(102.0, 116.0), high), (xi, high),
        *b.entry(xi, xh, reach=42.0), *toe[:-2],
        *joined([*toe[-2:], (xi, high)], [rise(high, low)[:2], rise(pick(48.0, 30.0), low)[:2]])[:-1], *backwards([rise(pick(48.0, 30.0), low)]),
        (ul + (ur - ul) * pick(0.37, 0.42), yb, 176), (ul, 136, 90),
    ])
    G["u"] = g

    # µ : the first stem of u on the dagger of p
    g = g.copy()
    contour(g, [*b.entry(ul, xh), *b.dagger(ul, desc - 8)])
    G["mu"] = g

    # o : pure Oxford Bastarda pointed almond
    g = b.canvas()
    b.almond(g, OL + 8, OR - 8, yb, yt)
    G["o"] = g

    # ð : the right flank of the almond sweeps on up to the left, under a slanting bar
    g = b.canvas()
    b.almond(g, OL + 8, OR - 8, yb, xh - 22)
    b.trace(g, [(c - 132, asc - 8, -32, up * 1.16), (c + 58, asc - 160, -46, v * pick(0.86, 0.80)), (OR - 8 - b.r / 2, (xh - 22 + yb) / 2 + 6, -90, b.r)], square=0.98)
    slanting_bar(g, c + 24, asc - pick(150, 154), 122.0, h * pick(1.02, 0.96))
    G["eth"] = g

    # a : true single-story pointed-almond cursive a
    g = b.canvas()
    ar = R - 16
    b.almond_bowl(g, ar - v, OL + 8, 0.0, xh, on_right=False)
    b.stem_flick(g, ar - v, [(ar - v, xh - 24), (ar, xh + 12)], reach=pick(84, 72))
    G["a"] = g

    # d : pointed-almond bowl + tall Tudor spire stem (inset slightly left so sheared dcroat bar stays < 600)
    g = b.canvas()
    dr = R - 42
    b.almond_bowl(g, dr - v, OL - 16, 0.0, xh, on_right=False)
    b.stem_flick(g, dr - v, b.spire(dr - v, asc, reach=68.0), reach=pick(84, 72))
    G["d"] = g

    # b : tall Tudor spire stem + pointed-almond bowl, whose floor carries on the cut of the foot
    g = b.canvas()
    bl = L + 6
    contour(g, [*b.spire(bl, asc), (bl + v, pick(66.0, 72.0)), (bl, -8.0)])
    b.almond_bowl(g, bl + v, OR - 6, 0.0, xh, on_right=True)
    G["b"] = g

    # p : Bastarda entry + tapered dagger descender + pointed-almond bowl
    g = b.canvas()
    pl = L + 6
    contour(g, [*b.entry(pl, xh), *b.dagger(pl, desc - 8)])
    b.almond_bowl(g, pl + v, OR - 6, 0.0, xh, on_right=True)
    G["p"] = g

    # þ : the spire of b on the dagger of p
    g = b.canvas()
    contour(g, [*b.spire(pl, asc), *b.dagger(pl, desc - 8)])
    b.almond_bowl(g, pl + v, OR - 6, 0.0, xh, on_right=True)
    G["thorn"] = g

    # q : pointed-almond bowl + tapered dagger descender
    g = b.canvas()
    qr = R - 10
    b.almond_bowl(g, qr - v, OL + 6, 0.0, xh, on_right=False)
    contour(g, [(qr - v, xh - 24), (qr, xh + 12), *b.dagger(qr - v, desc - 8)])
    G["q"] = g

    # c : sweeping pointed-almond gothic c
    g = b.canvas()
    cl, cr = OL + 14, OR - 18
    cy = xh * 0.50
    top_p, bot_p = (c + 26, yt), (c - 12, yb)
    yh = h * 1.12
    one = [(cr, yt - 114, 134), (top_p[0], top_p[1], 198), (cl, cy + 10, -90), (bot_p[0], bot_p[1], -16), (cr + 10, 108, 46)]
    two = [(cr - yh * 0.62, yt - 114 - yh * 0.78, 138), (top_p[0] - 8, top_p[1] - yh, 202), (cl + b.r, cy + 10, -90), (bot_p[0] + 6, bot_p[1] + yh, -18), (cr + 10 - up * 0.56, 108 + up * 0.68, 46)]
    b.band(g, one, two, square=0.96)
    G["c"] = g

    # e : pointed-almond gothic e with 32 deg rising calligraphic quill bar, which cuts off the right flank
    g = b.canvas()
    el, er = OL + 12, OR - 12
    cy = xh * 0.50
    x0, x1 = el + b.r * 0.35, er - v * 0.15
    under = lambda x: xh * 0.34 - b.bar * 0.48 + xh * 0.24 * (x - x0) / (x1 - x0)  # noqa: E731
    top_p, bot_p = (c + 20, yt), (c - 14, yb)
    yh, xi = h * 1.12, er - v * 0.92
    one = [(er, under(er), 90), (er, cy + 68, 90), (top_p[0], top_p[1], 198), (el, cy + 10, -90), (bot_p[0], bot_p[1], -16), (er, 102, 44)]
    two = [(xi, under(xi), 90), (xi, cy + 64, 90), (top_p[0] - 6, top_p[1] - yh, 202), (el + b.r, cy + 10, -90), (bot_p[0] + 4, bot_p[1] + yh, -18), (er - up * 0.56, 102 + up * 0.68, 44)]
    b.band(g, one, two, square=0.96)
    xe = er - v * 0.45  # inside the flank
    g.polygon([(x0, under(x0)), (xe, under(xe)), (xe, under(xe) + b.bar * 0.96), (x0, under(x0) + b.bar * 0.96)])
    G["e"] = g

    # g (and g.ss03) : calligraphic Oxford Bastarda scythe g
    g = b.canvas()
    gr = R - 14
    b.almond_bowl(g, gr - v, OL + 8, 22.0, xh, on_right=False)
    tip_g = (OL + 24, desc + 64)
    b.band(
        g,
        [(gr, xh + 12, -90), (gr, 20.0, -90), (gr - 64, desc + 36, -134), (c - 32, desc - 8, 180), (tip_g[0], tip_g[1], 132)],
        [(gr - v, xh - 24, -90), (gr - v, 28.0, -90), (gr - v - 56, desc + 76, -132), (c - 24, desc - 8 + h * 1.06, 180), (tip_g[0] + up * 0.66, tip_g[1] + up * 0.68, 134)],
        square=1.0,
    )
    G["g"] = g
    G["g.ss03"] = g

    # f : sweeping Bastarda descending dagger f with upward-tilted crossbar
    g = b.canvas()
    fx = c - 14
    top_f = asc + 14
    tip_top = (fx + 210, top_f - 76)
    tip_bot = (fx - 96, desc)
    b.band(
        g,
        [(tip_top[0], tip_top[1], 144), (fx + 96, top_f, 188), (fx - hv, top_f - 178, -90), (fx - hv, 10.0, -90), (tip_bot[0], tip_bot[1], -114)],
        [(tip_top[0] - up * 0.56, tip_top[1] - up * 0.72, 146), (fx + 90, top_f - h * 1.08, 190), (fx + hv, top_f - 186, -90), (fx + hv, 118.0, -90), (tip_bot[0] + up * 0.64, tip_bot[1] + 34.0, -127)],
        square=1.0,
    )
    g.polygon([
        (fx - hv - 108, xh - b.bar * 1.08),
        (fx + hv + 150, xh - b.bar * 0.52),
        (fx + hv + 150, xh + b.bar * 0.48),
        (fx - hv - 108, xh - b.bar * 0.08),
    ])
    g.center_x_in_cell()
    G["f"] = g

    # dotlessi, i, l, t : fill cell cleanly after -12 deg shear (width >= 310, max sb <= 165)
    g = b.canvas()
    ix = c - hv - 22
    b.stem_flick(g, ix, b.entry(ix, xh, reach=124.0), reach=pick(154, 140))
    g.center_x_in_cell()
    G["dotlessi"] = g

    gi = g.copy()
    bx0, _, bx1, _ = gi.bounds()
    b.diamond(gi, (bx0 + bx1) / 2 + 12, xh + pick(166, 174), b.dot_rx, b.dot_ry)
    G["i"] = gi

    g = b.canvas()
    lx = c - hv - 32
    b.stem_flick(g, lx, b.spire(lx, asc, reach=152.0), reach=pick(204, 176))
    g.center_x_in_cell()
    # Slight leftward offset pre-shear so tall ascender leans right into cell center!
    g.translate(-18.0, 0.0)
    G["l"] = g

    g = b.canvas()
    tx = c - hv - 24
    top_t = xh + 178.0
    b.stem_flick(g, tx, [(tx, top_t - 44), (tx + v, top_t + 16)], reach=pick(126, 114))
    g.polygon([
        (tx - 104, xh - b.bar * 1.05),
        (tx + v + 148, xh - b.bar * 0.52),
        (tx + v + 148, xh + b.bar * 0.48),
        (tx - 104, xh - b.bar * 0.05),
    ])
    g.center_x_in_cell()
    G["t"] = g

    # j : Bastarda entry + sweeping scythe descender + diamond dot
    g = b.canvas()
    jx = c + 48
    tip_j = (jx - 216, desc + 48)
    contour(g, [
        *b.entry(jx - hv, xh, reach=84.0), (jx + hv, 10.0, -90), (jx - 24, desc + 16, -138), (jx - 110, desc - 8, 180),
        (*tip_j, (132, None)), (tip_j[0] + up * 0.66, tip_j[1] + up * 0.68, (None, -46)),
        (jx - 108, desc - 8 + h * 1.04, 0), (jx - hv, 18.0, 90),
    ])
    b.diamond(g, jx, xh + pick(166, 174), b.dot_rx, b.dot_ry)
    g.center_x_in_cell()
    G["j"] = g

    # r : Bastarda stem + rising gothic diagonal diamond flag
    g = b.canvas()
    rx = L + 22
    contour(g, [*b.entry(rx, xh), *b.foot(rx)])
    peak_r = (rx + v + 136, yt)
    tip_r = (OR - 10, yt - 90)
    yh = h * 1.12
    g.polygon([
        (rx + v * 0.4, xh - 178), (peak_r[0], peak_r[1]), (tip_r[0], tip_r[1]),
        (tip_r[0] - yh * 0.56, tip_r[1] - yh * 0.80), (peak_r[0] - 8, peak_r[1] - yh),
        (rx + v * 0.4, xh - 178 - up * 0.94),
    ])
    G["r"] = g

    # s : sharp pointed-crest calligraphic gothic s
    g = b.canvas()
    sl, sr = OL + 14, OR - 14
    ym = xh * 0.51
    yh = h * 1.10
    g.polygon([
        (sr - 6, yt - 94),
        (sr - 6 - yh * 0.56, yt - 94 - yh * 0.78),
        (c + 18, yt - yh),
        (sl + v * 1.02, xh * 0.74),
        (sl + v * 1.02, ym + 72),
        (sr, ym + 10),
        (sr, xh * 0.24),
        (c - 18, yb),
        (sl + 6, yb + 94),
        (sl + 6 + yh * 0.56, yb + 94 + yh * 0.78),
        (c - 16, yb + yh),
        (sr - v * 1.02, xh * 0.26),
        (sr - v * 1.02, ym - 72),
        (sl, ym - 10),
        (sl, xh * 0.76),
        (c + 20, yt),
    ])
    G["s"] = g

    # k : tall Tudor spire + pointed gothic upper crest, whose hairline returns to the stem + sweeping flicked leg
    g = b.canvas()
    kl, kr = L + 4, OR - 12
    xs, ky, yh = kl + v, xh * 0.40, h * 1.06
    apex, corner = (c + 34, yt), (kr, yt - 96)
    on = lambda p, q, x: (x, p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0]))  # noqa: E731
    out_a, out_b = (kl + v * 0.4, ky + 18), (xs + 34, ky - 18)  # outer edges: up to the crest, back from the corner
    in_a, in_b = (kl + v * 0.4, ky + 18 - up * 0.90), (xs + 12, ky + 14)
    pit, bay = (apex[0] - 8, apex[1] - yh), (kr - v * 0.88, yt - 106)
    tip_k = (OR + 4, 72.0)
    contour(g, [
        *b.spire(kl, asc), on(out_a, apex, xs), apex, corner, (*on(out_b, corner, xs + pick(105, 123)), (None, pick(-57, -64))),
        (OR - 64, yb + h * 1.10, (pick(-38, -42), 40)), (tip_k[0] - up * 0.52, tip_k[1] + up * 0.62, (44, None)), (*tip_k, (None, 224)),
        (OR - 84, yb + 20, (212, 156)), (*on(out_b, corner, xs + 41), (126, None)), on(out_b, corner, xs), *b.foot(kl),
    ])
    contour(g, [on(in_a, pit, xs), pit, bay, on(in_b, bay, xs)], hole=True)
    G["k"] = g

    # v : sweeping left downstroke + rising right stroke with gothic inward beak
    g = b.canvas()
    vl, vr = OL + 12, OR - 10
    x, t = c - 14, up * 1.06
    head = b.entry(vl, xh, reach=52.0)
    down = [(*head[0], -76), (x - v * 0.34, yb, -72)], [(*head[-1], -76), (x + v * 0.44, yb + 12, -72)]
    rise = [(x - v * 0.22, yb + 24, 64), (vr - t, xh * 0.56, 82), (vr - t, yt - 70, 92)], [(x + v * 0.28, yb, 62), (vr, xh * 0.56, 82), (vr + 10, yt - 12, 91)]
    contour(g, [
        *head[1:-1], *corners(joined(down[1], rise[0])), (vr - 86, yt - 44), (vr - 44, yt + 4), *corners(backwards(rise[1])), *corners(backwards(down[0])),
    ])
    G["v"] = g

    # w : double calligraphic downstrokes + gothic inward beak
    g = b.canvas()
    wl, wr = pick(46.0, 36.0), W - pick(42.0, 32.0)
    ww = v * pick(0.82, 0.72)
    u_w = up * pick(0.94, 0.88)
    x_b1 = wl + (c - wl) * 0.52
    x_mid = c + 12
    x_b2 = x_mid + (wr - x_mid) * 0.46
    head = b.entry(wl, xh, ww, reach=42.0)
    first = [(*head[0], -80), (x_b1 - ww * 0.34, yb, -76)], [(*head[-1], -80), (x_b1 + ww * 0.42, yb + 12, -76)]
    up_1 = [(x_b1 - ww * 0.24, yb + 26), (x_mid - u_w * 0.52, xh)], [(x_b1 + ww * 0.26, yb), (x_mid + u_w * 0.42, xh)]
    second = [(x_mid - ww * 0.36, xh, -80), (x_b2 - ww * 0.34, yb, -76)], [(x_mid + ww * 0.64, xh, -80), (x_b2 + ww * 0.42, yb + 12, -76)]
    up_2 = [(x_b2 - ww * 0.22, yb + 24, 66), (wr - u_w, xh * 0.56, 82), (wr - u_w, yt - 64, 92)], [(x_b2 + ww * 0.26, yb, 64), (wr, xh * 0.56, 82), (wr + 8, yt - 12, 91)]
    contour(g, [
        *head[1:-1], *corners(joined(first[1], up_1[0])), *corners(joined(second[1], up_2[0])), (wr - 74, yt - 40), (wr - 38, yt + 4),
        *corners(backwards(up_2[1])), *corners(joined(backwards(second[0]), backwards(up_1[1]))), *corners(backwards(first[0])),
    ])
    G["w"] = g

    # x : sweeping gothic slash + thin counter-slash
    g = b.canvas()
    xl, xr = OL + 18, OR - 18
    b.band(
        g,
        [(xl, xh, -56), (xr - v * 0.3, yb, -50)],
        [(xl + v * 0.96, xh + 8, -56), (xr + v * 0.62, yb + 26, -50)],
        head=Cap.around(b.entry(xl, xh, reach=54.0)), square=1.0,
    )
    w2 = level_width((xr, xh), (xl, 0), up * 1.16)
    g.polygon(b.slope((xr - w2 * 0.4, xh), (xl + w2 * 0.4, 0.0), w2))
    G["x"] = g

    # y : taut left stroke that ends in the right one + long Bastarda scythe tail
    g = b.canvas()
    yl, yr = OL + 14, OR - 10
    head = b.entry(yl, xh, reach=52.0)
    left = [(*head[0], -74), (c - 10, yb + 12, -66)], [(*head[-1], -74), (c + v * 0.62, yb + 46, -66)]
    tip_y, low = (OL + 12, desc + 32), desc - 8
    outer = [(yr, xh, -110), (c + 16, 24.0, -114), (c - 38, -108.0, -111), (c - 108, low, 180), (*tip_y, 134)]
    inner = [(yr - v * 0.86, xh, -110), (c + 14 - v * 0.82, 36.0, -114), (c - 58 - v * 0.64, low + h * 1.02, (-100, 181)), (tip_y[0] + up * 0.62, tip_y[1] + up * 0.66, 136)]
    contour(g, [
        *head[1:-1], *corners(joined(left[1], backwards(inner[:3]))), *corners(outer), *corners(backwards(inner[2:])[:1] + joined(backwards(inner), backwards(left[0]))[1:]),
    ])
    G["y"] = g

    # z : calligraphic Bastarda swept wave z; the diagonal grows out of the ends of the two waves
    g = b.canvas()
    zl, zr = OL + 14, OR - 14
    e, m = up * 0.46 / math.cos(math.radians(46)), h * 0.52  # half the height of a wave where it starts, and further on
    wd = level_width((zr - 22, xh - b.bar), (zl + 22, b.bar), v * 0.94)
    d = Bar.from_ends((zr - wd / 2, xh - 24), (zl + wd / 2, 22), wd)
    x_low, x_top = d.right(24 + m * 0.62), d.left(xh - 24 - m * 0.62)
    contour(g, [
        (zl, xh - 72 - e, None), (zl, xh - 72 + e, (None, 46)), (c - 22, yt - 16 + m, 4), (zr, yt - 24 + m, (-10, None)), (zr, xh - 24),
        (x_low, 24 + m * 0.62, (None, -3)), (c + 20, yb + 24 + m, 4), (zr + 8, 86 + e, (46, None)), (zr + 8, 86 - e, (None, 226)),
        (c + 22, yb + 24 - m, 184), (zl, 24 - m, (170, None)), (zl, 22),
        (x_top, xh - 24 - m * 0.62, (None, 177)), (c - 20, yt - 16 - m, 184), (zl, xh - 72 - e, (226, None)),
    ][1:])
    G["z"] = g

    # Apply uniform -12 deg italic shear around optical x-mid
    for g in G.values():
        g.shear(s.italic_angle, pivot_y=xh * 0.48)
    return G


def build_italic_uppercase(s: StyleConfig) -> dict[str, GlyphCanvas]:
    """Oxford Gothic capitals narrowed slightly (0.94x) and sheared to -12 deg."""
    G = _up_uppercase(s)
    for g in G.values():
        g.scale(0.94, 1.0, s.cx, 0.0)
        g.shear(s.italic_angle, pivot_y=s.cap_height * 0.44)
    return G


def build_italic_digits(s: StyleConfig) -> dict[str, GlyphCanvas]:
    G = _up_digits(s)
    for g in G.values():
        g.scale(0.95, 1.0, s.cx, 0.0)
        g.shear(s.italic_angle, pivot_y=s.fig_height * 0.44)
    return G
