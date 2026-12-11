"""Beitie figures 0-9: lozenge zero (default), slashed zero (zero.ss01), round-dot zero (zero.ss02)."""

from __future__ import annotations

import math

from budapest.beitie.kit import ABOVE, LEFT, RIGHT, Bar, Proportions, beak, ctrl_for, wedge
from budapest.drawing import GlyphCanvas
from budapest.metrics import StyleConfig


def build_digits(s: StyleConfig) -> dict[str, GlyphCanvas]:
    p = Proportions(s)
    stroke, arc = p.stroke, p.arc  # kit.stroke / kit.arc with this style's flare
    v, h, hv = p.v, p.h, p.hv
    cap = float(s.fig_height)
    ov, cx, W = p.ov, p.cx, p.W
    e, H, T = p.e, p.H, p.T
    hb = p.hb
    bold = s.is_bold
    L, R = (72.0, W - 72.0) if not bold else (58.0, W - 58.0)
    sl, sr = L + hv, R - hv
    G: dict[str, GlyphCanvas] = {}
    sv2, sh2 = v * 0.97, h * 0.98

    def zero_base():
        z = GlyphCanvas(W)
        z.ring(cx, cap * 0.5, (R - L) * 0.5 - 6, cap * 0.5 + ov, v, h, k=p.k)
        return z

    # 0 - tall lozenge inside (default)
    g = zero_base()
    g.diamond(cx, cap * 0.5, 48.0 if not bold else 54.0, 124.0 if not bold else 128.0)
    G["zero"] = g

    # zero.ss01 - slashed, slash kept inside the oval
    g = zero_base()
    rx0, ry0 = (R - L) * 0.5 - 6, cap * 0.5 + ov
    ang = math.radians(55.0)
    dx = (rx0 - v * 0.5) * math.cos(ang)
    dy = (ry0 - h * 0.5) * math.sin(ang)
    g.diag_bar(cx - dx, cap * 0.5 - dy, cx + dx, cap * 0.5 + dy, v * 0.62)
    G["zero.ss01"] = g

    # zero.ss02 - plain round dot
    g = zero_base()
    g.oval(cx, cap * 0.5, 52.0 if not bold else 60.0, 52.0 if not bold else 60.0)
    G["zero.ss02"] = g

    # 1 - chiselled nose + blade base
    g = GlyphCanvas(W)
    sx = cx + 18
    g.rect(sx - hv, 0, sx + hv, cap)
    g.polygon([(sx - hv + 2, cap), (sx - hv + 2, cap - 96), (sx - hv - 148, cap - 182), (sx - hv - 170, cap - 128)])
    wedge(g, sx - hv, sx + hv, 0, 152, 136, p.bt, p.bt2, d=1)
    g.center_x_in_cell()
    G["one"] = g

    # 2
    g = GlyphCanvas(W)
    yt = ctrl_for(cap - 180, cap - 202, cap + ov * 0.8 - sh2 * 0.5, "max")
    stroke(g, [((sl + 8, cap - 180), (sl + 14, yt), (sr - 6, yt), (sr - 4, cap - 202)),
               ((sr - 4, cap - 202), (sr - 4, cap - 348), (sl + 110, 186), (L + sv2 * 0.42, 0.0))],
           sv2, sh2, ts=1.12, span=0.18, cuts=[ABOVE(0.0), RIGHT(L)])
    g.rect(L, 0, R, hb)
    beak(g, R, 0, hb, -1, 1, 60, hb + 44)
    G["two"] = g

    # 3 - flat-topped engraver's three
    g = GlyphCanvas(W)
    tl, tr = L + 24, R - 22
    g.rect(tl, cap - hb, tr, cap)
    beak(g, tl, cap, hb, 1, -1, 58, hb + 42)
    mid_y = cap * 0.575
    dw = v * 0.92
    Bar((tr - dw * 0.5, cap - hb * 0.35), (cx - 4, mid_y - sh2 * 0.5), dw).draw(g)
    yb = ctrl_for(mid_y * 0.46, 134, -ov * 0.8 + sh2 * 0.5, "min")
    stroke(g, [((cx - 44, mid_y - sh2 * 0.5), (cx + 40, mid_y - sh2 * 0.5), (sr, mid_y - 44), (sr, mid_y * 0.46)),
               ((sr, mid_y * 0.46), (sr, yb), (sl + 50, yb), (sl + 2, 134))], sv2, sh2, te=1.12, span=0.18)
    G["three"] = g

    # 4
    g = GlyphCanvas(W)
    sx4 = R - 98
    bar_y = 222.0
    dw = v * 0.86
    g.rect(sx4 - hv, 0, sx4 + hv, cap)
    g.rect(L - 8, bar_y - hb * 0.5, R + 8, bar_y + hb * 0.5)
    Bar((sx4 - hv + dw * 0.5, cap), (L - 8 + dw * 0.5, bar_y), dw).draw(g)
    wedge(g, sx4 - hv, sx4 + hv, 0, e, e, H, T, d=1)
    G["four"] = g

    # 5
    g = GlyphCanvas(W)
    fl = L + 28
    g.rect(fl, cap - hb, R - 14, cap)
    beak(g, R - 14, cap, hb, -1, -1, 58, hb + 42)
    g.rect(fl, cap * 0.50 - sh2 * 0.36, fl + v * 0.92, cap)
    yb = ctrl_for(228, 130, -ov * 0.8 + sh2 * 0.5, "min")
    stroke(g, [((fl + v * 0.46, cap * 0.50), (cx - 10, cap * 0.585), (sr, cap * 0.555), (sr, 228)),
               ((sr, 228), (sr, yb), (sl + 46, yb), (sl + 2, 130))], sv2, sh2, te=1.08, span=0.22)
    G["five"] = g

    # 6
    g = GlyphCanvas(W)
    bcy = 226.0
    bry = 226.0 + ov
    brx = (R - L) * 0.5
    g.ring(cx, bcy, brx, bry, sv2, h * 0.97, k=p.k)
    stroke(g, [((L + sv2 * 0.5, bcy), (L + sv2 * 0.5, 520), (cx - 12, cap + ov), (R - 52, cap - 30))],
           sv2, h * 0.97, te=1.12, span=0.18)
    G["six"] = g

    # 7
    g = GlyphCanvas(W)
    g.rect(L, cap - hb, R, cap)
    beak(g, L, cap, hb, 1, -1, 58, hb + 44)
    dw = v * 1.02
    Bar((R - dw * 0.5, cap - hb * 0.4), (cx - 46, 0.0), dw).draw(g)
    G["seven"] = g

    # 8
    g = GlyphCanvas(W)
    split = cap * 0.53
    urx = (R - L) * 0.44
    ury = (cap - split) * 0.5 + h * 0.35 + ov * 0.5
    g.ring(cx, (split + cap) * 0.5, urx, ury, v * 0.94, h * 0.94, k=p.k)
    lrx = (R - L) * 0.50
    lry = split * 0.5 + h * 0.35 + ov * 0.5
    g.ring(cx, split * 0.5, lrx, lry, v * 0.96, h * 0.96, k=p.k)
    G["eight"] = g

    # 9
    g = GlyphCanvas(W)
    bcy = cap - 226.0
    g.ring(cx, bcy, brx, bry, sv2, h * 0.97, k=p.k)
    stroke(g, [((R - sv2 * 0.5, bcy), (R - sv2 * 0.5, cap - 520), (cx + 12, -ov), (L + 52, 30))],
           sv2, h * 0.97, te=1.12, span=0.18)
    G["nine"] = g

    return G
