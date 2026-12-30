"""Figures (0-9, zero.ss01 slashed, zero.ss02 crescent moon) of Grand Mono Copenhagen."""

from __future__ import annotations

import math

from grandmono.copenhagen.kit import UncialKit, crescent, crossing, nordic_star, onto, onward
from grandmono.drawing import GlyphCanvas
from grandmono.edges import level_width
from grandmono.metrics import StyleConfig
from grandmono.nodes import Bar, contour, joined


def build_digits(s: StyleConfig) -> dict[str, GlyphCanvas]:
    p = UncialKit(s)
    pick = p.pick
    p.v, p.h = p.v * 1.02, p.h * 1.02
    p.r = p.v * 1.02
    v, h, hv, r = p.v, p.h, p.v * 0.5, p.r
    W, c, C, ov = p.W, p.c, float(s.fig_height), p.ov
    top, low = C + ov, -ov
    L, R = pick(52.0, 42.0), W - pick(52.0, 42.0)
    shelf = 423.0  # tops of the bowls of 3 5 6 8: the eleventh row of pixels at 13 pt
    G: dict[str, GlyphCanvas] = {}

    for name in ("zero", "zero.ss01", "zero.ss02"):
        g = p.canvas()
        p.ring(g, L, R, low, top, r, h)
        if name == "zero":
            # Default: sparkling Nordic 4-point North Star!
            nordic_star(g, c, 365.0, pick(80.0, 72.0), pick(116.0, 104.0), pinch=0.36)
        elif name == "zero.ss01":
            g.diag_bar(L + r * 0.66, C * 0.28, R - r * 0.66, C * 0.72, h * 0.94)
        else:
            # ss02: fairy-tale crescent moon!
            crescent(g, c + 6, 365.0, pick(92.0, 82.0))
        G[name] = g

    # 1 : the flag grows out of the head of the stem
    g = p.canvas()
    x = c + 12
    tip, neck, under = (x - hv - 128, top - 74), (x - hv * 0.46, top), (x - hv - 88, top - 130)
    rise = onward(28, tip, neck)
    contour(g, [
        (*tip, (None, 28)), (*neck, (rise, None)), (x + hv, top), *p.wedge(x - hv, x + hv, 0.0, 1.4),
        (x - hv, crossing(under, (x + hv * 0.46, top - h * 0.72), 28, rise, x - hv), (None, 180 + 40)), (*under, (180 + 28, None)),
    ])
    g.center_x_in_cell()
    G["one"] = g

    # 2 : a round shoulder that runs straight down into the base
    g = p.canvas()
    hood = lambda x: [(L + 16 + h * 0.68, C - 116), (x, top - h)]  # noqa: E731  the white under the free end of 2 and 3
    (tx, ty), mid = hood(c)
    a, b = (L + v * 1.1, h * 0.2), (L + 2, h * 0.2)
    base = lambda q: (q[0] + (h - q[1]) / 1.0355, h)  # noqa: E731  46 degrees
    one, two = (R - 12, C * 0.72), (R - 12 - r, C * 0.72)
    contour(g, [
        (L + 16, C - 96, (None, onward(180, (c, top), (L + 16, C - 96)) - 180)), (c, top, 0, 1.01), (*one, -90), (*onto(one, -90, a, -134), -134), (*base(a), (-134, None)), (R + 6, h), (R + 6, 0.0),
        (L, 0.0), (L, h), (*base(b), (None, 46)), (*onto(two, -90, b, -134), 46), (*two, 90), (*mid, 180), (tx, ty, (onward(180, mid, (tx, ty)), None)),
    ])
    G["two"] = g

    # 3
    g = p.canvas()
    y1, y0, x3 = shelf, shelf - h * 0.92, c - 60
    end, lip = (L + 12, 98.0), (L + 12 + h * 0.68, 120.0)
    tx, ty = L + 20 + h * 0.68, C - 108
    upper = [(c + 4, top, 0, 1.01), (R - 16, (top + y0) / 2, -90, 1.01), (c + 6, y0, 180)]
    lower = [(c + 12, y1, 0, 1.01), (R, (y1 + low) / 2, -90, 1.01), (c, low, 180, 1.01)]
    contour(g, [
        (L + 20, C - 88, (None, onward(180, (c + 4, top), (L + 20, C - 88)) - 180), 1.01), *joined(upper, lower), (*end, (onward(180, (c, low), end), None)),
        (*lip, (None, onward(180, (c, low + h), lip) - 180)), (c, low + h, 0), (R - r, (y1 + low) / 2, 90), (c + 8, y0, 180), (x3, y0), (x3, y1), (c + 4, y1, 0), (R - 16 - r, (top + y0) / 2, 90), (c, top - h, 180),
        (tx, ty, (onward(180, (c, top - h), (tx, ty)), None)),
    ])
    G["three"] = g

    # 4 : the diagonal covers the corner of the stem
    g = p.canvas()
    fx, fy = R - pick(96, 86) - v, pick(192.5, 184.0)
    d = Bar.from_ends((L, fy + h), (fx - 2, top), 0.0)
    d.xr = d.xl + level_width((L, fy + h), (fx - 2, top), p.tr * 1.18)
    base = p.wedge(fx, fx + v, 0.0)
    contour(g, [(L, fy + h), (fx - 2, top), (fx + v, top), (fx + v, fy + h), (R + 6, fy + h), (R + 6, fy), (fx + v, fy), *base, (fx, fy), (L, fy)])
    contour(g, [(d.right(fy + h), fy + h), (fx, d.y0 + (fx - d.xr) / d.slope), (fx, fy + h)], hole=True)
    G["four"] = g

    # 5 : the bowl leaves the stem thin
    g = p.canvas()
    x5, t5, y5, cy = L + 20, p.tr * 1.04, shelf, (shelf + low) / 2
    root, fork = (x5 + t5, y5 - 13), (x5 + t5, y5 - h * 0.74)
    contour(g, [
        (x5, top), (R - 6, top), (R - 6, top - h), (x5 + t5, top - h), (*root, (None, -onward(0, (0, 0), (c + 16 - root[0], root[1] - y5)))), (c + 16, y5, 0, 1.01), (R, cy, -90, 1.01), (c, low, 180, 1.01),
        (*end, (onward(180, (c, low), end), None)), (*lip, (None, onward(180, (c, low + h), lip) - 180)), (c, low + h, 0), (R - r, cy, 90), (c + 8, y5 - h, 180), (*fork, (onward(180, (c + 8, y5 - h), fork), None)),
        (x5 + t5, C * 0.40), (x5, C * 0.40),
    ])
    G["five"] = g

    # 6 9 : one sweep from the bowl to the free end
    def six(y6: float) -> GlyphCanvas:
        g, cy6 = p.canvas(), (low + y6) * 0.5
        hat, end, lip = (c + 16, top), (R - 14, top - 74), (R - 14 - h * 0.62, top - 94)
        flank = [(c + 14, top - h, 180), (L + r, C * 0.46, -90), (L + r, cy6, -90)]
        contour(g, [
            (L, C * 0.48, 90, 1.17), (*hat, 0, 1.01), (*end, (onward(0, hat, end), None)), (*lip, (None, onward(0, (c + 14, top - h), lip) + 180)),
            *joined(flank, [(L, cy6, 90, 1.01), (c, y6, 0, 1.01)]), (R, cy6, -90, 1.01), (c, low, 180, 1.17),
        ])
        p.eye(g, L, R, low, y6, r, h)
        return g

    G["six"] = six(shelf)
    G["nine"] = six(C - 307.7)
    G["nine"].scale(-1.0, -1.0, W * 0.5, C * 0.5)

    # 7 : a straight leg that turns down to the line
    g = p.canvas()
    foot, w7 = c - 38 - hv * 0.96, v * 0.96
    out = (R - 4, top - h * 0.86)
    inn = (out[0] - h * 0.14 / math.tan(math.radians(62)) - w7 / math.sin(math.radians(62)), top - h)
    contour(g, [
        (L, top), (R - 4, top), (*out, (None, -118)), (*onto((foot + w7, 0.0), 94, out, 62), -118), (foot + w7, 0.0, (-86, None)), (foot, 0.0, (None, 94)),
        (*onto((foot, 0.0), 94, inn, 62), 62), (*inn, (62, None)), (L, top - h),
    ])
    G["seven"] = g

    g = p.canvas()
    p.ring(g, L + 18, R - 18, shelf - h * 0.92, top, r * 0.94, h * 0.96)
    p.ring(g, L, R, low, shelf, r, h * 0.98)
    G["eight"] = g

    if s.is_italic:
        for glyph in G.values():
            glyph.shear(s.italic_angle, C * 0.44)
    return G
