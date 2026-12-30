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
"""

from __future__ import annotations

import math

from grandmono.drawing import GlyphCanvas
from grandmono.edges import Cap, edge, level_width, outline
from grandmono.london.digits import build_digits as _up_digits
from grandmono.london.kit import Lancet
from grandmono.london.uppercase import build_uppercase as _up_uppercase
from grandmono.metrics import StyleConfig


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
        self.dot_rx = pick(54.0, 66.0)
        self.dot_ry = pick(68.0, 80.0)

    def entry_cap(self, xl: float, y: float, v: float | None = None, reach: float = 72.0) -> Cap:
        v = self.v if v is None else v
        t = self.up * 0.82
        tip = (xl - reach, y - reach * 0.62)
        return Cap.around([
            (xl + v, y + 10),
            (xl + v * 0.15, y + 14),
            tip,
            (tip[0] + t * 0.42, tip[1] - t * 0.92),
            (xl, y - reach * 0.52 - t * 0.72),
        ])

    def spire_cap(self, xl: float, y: float, v: float | None = None, reach: float = 82.0) -> Cap:
        v = self.v if v is None else v
        t = self.up * 0.78
        tip = (xl - reach, y - reach * 0.48)
        return Cap.around([
            (xl + v, y + 18),
            (xl + v * 0.08, y + 26),
            tip,
            (tip[0] + t * 0.36, tip[1] - t * 0.92),
            (xl, y - reach * 0.40 - t * 0.80),
        ])

    def foot_flick_cap(self, xl: float, v: float | None = None, y0: float = 0.0) -> Cap:
        v = self.v if v is None else v
        return Cap.around([(xl, y0 - 8), (xl + v, y0 + v * 0.36)])

    def stem_flick(
        self,
        g: GlyphCanvas,
        xl: float,
        y1: float,
        head: Cap,
        v: float | None = None,
        reach: float = 96.0,
        y0: float = 0.0,
    ) -> None:
        v = self.v if v is None else v
        xr = xl + v
        low = y0 - self.ov
        turn_y = y0 + 132.0
        tip = (xr + reach, y0 + self.pick(78.0, 84.0))
        one = [
            (xl, y1, -90),
            (xl, turn_y, -90),
            (xl + v * 0.72, low, 0, 1.06),
            (tip[0], tip[1], 44),
        ]
        t_tip = (tip[0] - self.up * 0.52, tip[1] + self.up * 0.62)
        two = [
            (xr, y1, -90),
            (xr, turn_y - 16, -90),
            (xr + 18, low + self.h * 0.94, 18),
            (t_tip[0], t_tip[1], 44),
        ]
        self.band(g, one, two, head=head, square=1.02)

    def stem_taper(self, g: GlyphCanvas, xl: float, y0: float, y1: float, head: Cap, v: float | None = None) -> None:
        v = self.v if v is None else v
        xr = xl + v
        tip_x = xl + v * 0.14
        one = [(xl, y1, -90), (xl, 40.0, -90), (tip_x, y0, -96)]
        two = [(xr, y1, -90), (xr, 56.0, -90), (tip_x + self.up * 0.56, y0 + 38.0, -108)]
        self.band(g, one, two, head=head, square=1.0)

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
        R, L = (xr, cy - 12.0), (xl, cy + 12.0)
        right_arc = edge([(T[0], T[1], -22), (R[0], R[1], -90), (B[0], B[1], -152)], 0.94)
        left_arc = edge([(B[0], B[1], 158), (L[0], L[1], 90), (T[0], T[1], 28)], 0.94)
        outline(g, T, right_arc + left_arc, hole=False)

        xi_l, xi_r = xl + v, xr - v
        yh = h * 1.16
        yi0, yi1 = y0 + yh, y1 - yh
        ti = tilt * 0.68
        Ti, Bi = (cx + ti, yi1), (cx - ti, yi0)
        Ri, Li = (xi_r, cy - 10.0), (xi_l, cy + 10.0)
        ir_arc = edge([(Ti[0], Ti[1], -26), (Ri[0], Ri[1], -90), (Bi[0], Bi[1], -148)], 0.92)
        il_arc = edge([(Bi[0], Bi[1], 154), (Li[0], Li[1], 90), (Ti[0], Ti[1], 32)], 0.92)
        outline(g, Ti, ir_arc + il_arc, hole=True)

    def broken_cursive_arch(
        self,
        g: GlyphCanvas,
        xs: float,
        xr: float,
        v: float | None = None,
        h: float | None = None,
        flick_reach: float = 84.0,
        spring_y: float = 280.0,
    ) -> None:
        v = self.v if v is None else v
        h = self.h if h is None else h
        top = self.xh + self.ov
        xi = xr - v
        peak_x = xs + (xr - xs) * 0.58
        up_w = self.up * 0.96
        p0 = (xs - v * 0.55, spring_y - 24.0)  # deeply rooted inside left stem
        p1 = (peak_x, top)
        ang = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
        nx, ny = -math.sin(math.radians(ang)), math.cos(math.radians(ang))
        g.polygon([
            (p0[0] + nx * up_w * 0.25, p0[1] + ny * up_w * 0.25),
            (p1[0] - 8, p1[1]),
            (p1[0] + 22, p1[1] - 10),
            (p1[0] + 6, p1[1] - h * 1.15),
            (p0[0] - nx * up_w * 0.78, p0[1] - ny * up_w * 0.78),
        ])
        low = -self.ov
        tip = (xr + flick_reach, self.pick(74.0, 80.0))
        t_tip = (tip[0] - self.up * 0.52, tip[1] + self.up * 0.62)
        one = [
            (peak_x - 8, top, -26),
            (xr, top - 118, -90),
            (xr, 126, -90),
            (xr + 18, low + h * 0.94, 18),
            (t_tip[0], t_tip[1], 44),
        ]
        two = [
            (peak_x - 14, top - h * 1.12, -32),
            (xi, top - 126, -90),
            (xi, 134, -90),
            (xi + v * 0.72, low, 0, 1.06),
            (tip[0], tip[1], 44),
        ]
        self.band(g, two, one, square=1.02)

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

    # n, h : Bastarda stem + broken gothic cursive arch
    g = b.canvas()
    b.band(g, [(L, xh, -90), (L, 0.0, -90)], [(L + v, xh, -90), (L + v, 0.0, -90)],
           head=b.entry_cap(L, xh), foot=b.foot_flick_cap(L))
    b.broken_cursive_arch(g, L + v, R - 18, flick_reach=pick(78, 68))
    G["n"] = g

    g = b.canvas()
    b.band(g, [(L, asc, -90), (L, 0.0, -90)], [(L + v, asc, -90), (L + v, 0.0, -90)],
           head=b.spire_cap(L, asc), foot=b.foot_flick_cap(L))
    b.broken_cursive_arch(g, L + v, R - 18, flick_reach=pick(78, 68))
    G["h"] = g

    # m : balanced double gothic broken-arch
    g = b.canvas()
    ml = pick(58.0, 46.0)
    wm = v * pick(0.82, 0.72)
    hm = h * pick(0.94, 0.86)
    b.band(g, [(ml, xh, -90), (ml, 0.0, -90)], [(ml + wm, xh, -90), (ml + wm, 0.0, -90)],
           head=b.entry_cap(ml, xh, wm, reach=52.0), foot=b.foot_flick_cap(ml, wm))
    mid_r = c + wm * 0.46
    right_r = W - ml - 14
    top = yt
    for idx, (x0, x1) in enumerate(((ml + wm, mid_r), (mid_r, right_r))):
        if idx == 0:
            px = x0 + (x1 - x0) * 0.58
            rx0 = x0 - wm * 0.55
            g.polygon([
                (rx0, 240), (px - 6, top), (px + 18, top - 10),
                (px + 4, top - hm * 1.12), (rx0, 240 - up * 0.94),
            ])
            b.band(g, [(px - 10, top - hm * 1.1, -34), (x1 - wm, top - 114, -90), (x1 - wm, 0.0, -90)],
                   [(px - 6, top, -26), (x1, top - 106, -90), (x1, 0.0, -90)],
                   foot=b.foot_flick_cap(x1 - wm, wm), square=1.02)
        else:
            b.broken_cursive_arch(g, x0, x1, wm, hm, flick_reach=pick(64, 54), spring_y=260.0)
    G["m"] = g

    # u : inverted gothic cadence
    g = b.canvas()
    ul, ur = L + 6, R - 22
    b.band(
        g,
        [(ul, xh, -90), (ul, 134, -90), (ul + (ur - ul) * 0.36, yb, -24), (ur - v * 0.45, 260, 48)],
        [(ul + v, xh, -90), (ul + v, 140, -90), (ul + (ur - ul) * 0.42, yb + h * 1.1, -20), (ur - v * 0.45, 260 + up * 0.95, 50)],
        head=b.entry_cap(ul, xh), square=1.0,
    )
    b.stem_flick(g, ur - v, xh, b.entry_cap(ur - v, xh, reach=42.0), reach=pick(78, 68))
    G["u"] = g

    # o : pure Oxford Bastarda pointed almond
    g = b.canvas()
    b.almond(g, OL + 8, OR - 8, yb, yt)
    G["o"] = g

    # a : true single-story pointed-almond cursive a
    g = b.canvas()
    ar = R - 16
    b.almond_bowl(g, ar - v, OL + 8, 0.0, xh, on_right=False)
    b.stem_flick(g, ar - v, xh, Cap.around([(ar - v, xh - 24), (ar, xh + 12)]), reach=pick(84, 72))
    G["a"] = g

    # d : pointed-almond bowl + tall Tudor spire stem (inset slightly left so sheared dcroat bar stays < 600)
    g = b.canvas()
    dr = R - 42
    b.almond_bowl(g, dr - v, OL - 16, 0.0, xh, on_right=False)
    b.stem_flick(g, dr - v, asc, b.spire_cap(dr - v, asc, reach=68.0), reach=pick(84, 72))
    G["d"] = g

    # b : tall Tudor spire stem + pointed-almond bowl
    g = b.canvas()
    bl = L + 6
    b.band(g, [(bl, asc, -90), (bl, 0.0, -90)], [(bl + v, asc, -90), (bl + v, 0.0, -90)],
           head=b.spire_cap(bl, asc), foot=b.foot_flick_cap(bl))
    b.almond_bowl(g, bl + v, OR - 6, 0.0, xh, on_right=True)
    G["b"] = g

    # p : Bastarda entry + tapered dagger descender + pointed-almond bowl
    g = b.canvas()
    pl = L + 6
    b.stem_taper(g, pl, desc - 8, xh, b.entry_cap(pl, xh))
    b.almond_bowl(g, pl + v, OR - 6, 0.0, xh, on_right=True)
    G["p"] = g

    # q : pointed-almond bowl + tapered dagger descender
    g = b.canvas()
    qr = R - 10
    b.almond_bowl(g, qr - v, OL + 6, 0.0, xh, on_right=False)
    b.stem_taper(g, qr - v, desc - 8, xh, Cap.around([(qr - v, xh - 24), (qr, xh + 12)]))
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

    # e : pointed-almond gothic e with 32° rising calligraphic quill bar
    g = b.canvas()
    el, er = OL + 12, OR - 12
    cy = xh * 0.50
    bar_l, bar_r = xh * 0.34, xh * 0.58
    top_p, bot_p = (c + 20, yt), (c - 14, yb)
    yh = h * 1.12
    one = [(er, bar_r - b.bar * 0.4, 90), (er, cy + 68, 90), (top_p[0], top_p[1], 198), (el, cy + 10, -90), (bot_p[0], bot_p[1], -16), (er, 102, 44)]
    two = [(er - v * 0.92, bar_r - b.bar * 0.4, 90), (er - v * 0.92, cy + 64, 90), (top_p[0] - 6, top_p[1] - yh, 202), (el + b.r, cy + 10, -90), (bot_p[0] + 4, bot_p[1] + yh, -18), (er - up * 0.56, 102 + up * 0.68, 44)]
    b.band(g, one, two, square=0.96)
    g.polygon([
        (el + b.r * 0.35, bar_l - b.bar * 0.48),
        (er - v * 0.15, bar_r - b.bar * 0.48),
        (er - v * 0.15, bar_r + b.bar * 0.48),
        (el + b.r * 0.35, bar_l + b.bar * 0.48),
    ])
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
    tip_bot = (fx - 96, desc - 12)
    b.band(
        g,
        [(tip_top[0], tip_top[1], 144), (fx + 96, top_f, 188), (fx - hv, top_f - 178, -90), (fx - hv, 10.0, -90), (tip_bot[0], tip_bot[1], -114)],
        [(tip_top[0] - up * 0.56, tip_top[1] - up * 0.72, 146), (fx + 90, top_f - h * 1.08, 190), (fx + hv, top_f - 186, -90), (fx + hv, 18.0, -90), (tip_bot[0] + up * 0.64, tip_bot[1] + 34.0, -116)],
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
    b.stem_flick(g, ix, xh, b.entry_cap(ix, xh, reach=124.0), reach=pick(154, 140))
    g.center_x_in_cell()
    G["dotlessi"] = g

    gi = g.copy()
    bx0, _, bx1, _ = gi.bounds()
    b.diamond(gi, (bx0 + bx1) / 2 + 12, xh + pick(166, 174), b.dot_rx, b.dot_ry)
    G["i"] = gi

    g = b.canvas()
    lx = c - hv - 32
    b.stem_flick(g, lx, asc, b.spire_cap(lx, asc, reach=152.0), reach=pick(204, 176))
    g.center_x_in_cell()
    # Slight leftward offset pre-shear so tall ascender leans right into cell center!
    g.translate(-18.0, 0.0)
    G["l"] = g

    g = b.canvas()
    tx = c - hv - 24
    top_t = xh + 178.0
    head_t = Cap.around([(tx + v, top_t + 16), (tx, top_t - 44)])
    b.stem_flick(g, tx, top_t, head_t, reach=pick(126, 114))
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
    b.band(
        g,
        [(jx + hv, xh, -90), (jx + hv, 10.0, -90), (jx - 24, desc + 16, -138), (jx - 110, desc - 8, 180), (tip_j[0], tip_j[1], 132)],
        [(jx - hv, xh, -90), (jx - hv, 18.0, -90), (jx - hv - 46, desc + 64, -136), (jx - 102, desc - 8 + h * 1.04, 180), (tip_j[0] + up * 0.66, tip_j[1] + up * 0.68, 134)],
        head=b.entry_cap(jx - hv, xh, reach=84.0), square=1.0,
    )
    b.diamond(g, jx, xh + pick(166, 174), b.dot_rx, b.dot_ry)
    g.center_x_in_cell()
    G["j"] = g

    # r : Bastarda stem + rising gothic diagonal diamond flag
    g = b.canvas()
    rx = L + 22
    b.band(g, [(rx, xh, -90), (rx, 0.0, -90)], [(rx + v, xh, -90), (rx + v, 0.0, -90)],
           head=b.entry_cap(rx, xh), foot=b.foot_flick_cap(rx))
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

    # k : tall Tudor spire + pointed gothic upper crest + sweeping flicked leg
    g = b.canvas()
    kl = L + 4
    b.band(g, [(kl, asc, -90), (kl, 0.0, -90)], [(kl + v, asc, -90), (kl + v, 0.0, -90)],
           head=b.spire_cap(kl, asc), foot=b.foot_flick_cap(kl))
    ky = xh * 0.40
    kr = OR - 12
    yh = h * 1.06
    apex_k = (c + 34, yt)
    g.polygon([
        (kl + v * 0.4, ky + 18),
        (apex_k[0], apex_k[1]),
        (kr, yt - 96),
        (kl + v + 34, ky - 18),
        (kl + v + 12, ky + 14),
        (kr - v * 0.88, yt - 106),
        (apex_k[0] - 8, apex_k[1] - yh),
        (kl + v * 0.4, ky + 18 - up * 0.90),
    ])
    tip_k = (OR + 4, 72.0)
    b.band(
        g,
        [(kl + v + 12, ky + 28, -54), (OR - 84, yb + 22, -24), (tip_k[0], tip_k[1], 44)],
        [(kl + v + 12 + v * 0.90, ky + 48, -52), (OR - 64, yb + h * 1.08, -14), (tip_k[0] - up * 0.52, tip_k[1] + up * 0.62, 44)],
        square=1.0,
    )
    G["k"] = g

    # v : sweeping left downstroke + rising right stroke with gothic inward beak
    g = b.canvas()
    vl, vr = OL + 12, OR - 10
    vx_b = c - 14
    b.band(
        g,
        [(vl, xh, -76), (vx_b - v * 0.34, yb, -72)],
        [(vl + v, xh, -76), (vx_b + v * 0.44, yb + 12, -72)],
        head=b.entry_cap(vl, xh, reach=52.0), square=1.0,
    )
    beak_v = Cap.around([(vr + 10, yt - 12), (vr - 44, yt + 4), (vr - 86, yt - 44), (vr - 58, yt - 72), (vr - up * 1.05, yt - 38)])
    b.band(
        g,
        [(vx_b + v * 0.28, yb, 62), (vr, xh * 0.56, 82), (vr + 4, yt - 16, 94)],
        [(vx_b - v * 0.22, yb + 24, 64), (vr - up * 1.06, xh * 0.56, 82), (vr - up * 1.05, yt - 36, 94)],
        foot=beak_v, square=1.0,
    )
    G["v"] = g

    # w : double calligraphic downstrokes + gothic inward beak
    g = b.canvas()
    wl, wr = pick(46.0, 36.0), W - pick(42.0, 32.0)
    ww = v * pick(0.82, 0.72)
    u_w = up * pick(0.94, 0.88)
    x_b1 = wl + (c - wl) * 0.52
    x_mid = c + 12
    x_b2 = x_mid + (wr - x_mid) * 0.46
    b.band(g, [(wl, xh, -80), (x_b1 - ww * 0.34, yb, -76)], [(wl + ww, xh, -80), (x_b1 + ww * 0.42, yb + 12, -76)],
           head=b.entry_cap(wl, xh, ww, reach=42.0), square=1.0)
    g.polygon([(x_b1 + ww * 0.26, yb), (x_mid + u_w * 0.42, xh), (x_mid - u_w * 0.52, xh), (x_b1 - ww * 0.24, yb + 26)])
    b.band(g, [(x_mid - ww * 0.36, xh, -80), (x_b2 - ww * 0.34, yb, -76)], [(x_mid + ww * 0.64, xh, -80), (x_b2 + ww * 0.42, yb + 12, -76)], square=1.0)
    beak_w = Cap.around([(wr + 8, yt - 12), (wr - 38, yt + 4), (wr - 74, yt - 40), (wr - 50, yt - 66), (wr - u_w, yt - 34)])
    b.band(
        g,
        [(x_b2 + ww * 0.26, yb, 64), (wr, xh * 0.56, 82), (wr + 4, yt - 16, 94)],
        [(x_b2 - ww * 0.22, yb + 24, 66), (wr - u_w, xh * 0.56, 82), (wr - u_w, yt - 34, 94)],
        foot=beak_w, square=1.0,
    )
    G["w"] = g

    # x : sweeping gothic slash + thin counter-slash
    g = b.canvas()
    xl, xr = OL + 18, OR - 18
    b.band(
        g,
        [(xl, xh, -56), (xr - v * 0.3, yb, -50)],
        [(xl + v * 0.96, xh + 8, -56), (xr + v * 0.62, yb + 26, -50)],
        head=b.entry_cap(xl, xh, reach=54.0), square=1.0,
    )
    w2 = level_width((xr, xh), (xl, 0), up * 1.16)
    g.polygon(b.slope((xr - w2 * 0.4, xh), (xl + w2 * 0.4, 0.0), w2))
    G["x"] = g

    # y : taut joined left stroke + long Bastarda scythe tail
    g = b.canvas()
    yl, yr = OL + 14, OR - 10
    b.band(
        g,
        [(yl, xh, -74), (c - 10, yb + 12, -66)],
        [(yl + v, xh, -74), (c + v * 0.62, yb + 46, -66)],
        head=b.entry_cap(yl, xh, reach=52.0), square=1.0,
    )
    tip_y = (OL + 12, desc + 32)
    b.band(
        g,
        [(yr, xh, -108), (c + 12, 24.0, -118), (c - 72, desc - 8, 180), (tip_y[0], tip_y[1], 134)],
        [(yr - v * 0.86, xh, -108), (c + 12 - v * 0.84, 38.0, -118), (c - 64, desc - 8 + h * 1.02, 180), (tip_y[0] + up * 0.62, tip_y[1] + up * 0.66, 136)],
        square=1.0,
    )
    G["y"] = g

    # z : calligraphic Bastarda swept wave z
    g = b.canvas()
    zl, zr = OL + 14, OR - 14
    b.trace(g, [(zl, xh - 72, 46, up * 0.92), (c - 22, yt - 16, 4, h * 1.04), (zr, yt - 24, -10, h * 1.02)], square=0.98, cut_start=True, cut_end=True)
    wd = level_width((zr - 22, xh - b.bar), (zl + 22, b.bar), v * 0.94)
    g.polygon(b.slope((zr - wd * 0.45, xh - 24), (zl + wd * 0.45, 22), wd))
    b.trace(g, [(zl, 24, -10, h * 1.02), (c + 22, yb + 24, 4, h * 1.04), (zr + 8, 86, 46, up * 0.92)], square=0.98, cut_start=True, cut_end=True)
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
