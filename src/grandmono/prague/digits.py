"""Prague figures 0-9, and the zeros of ss01 (slashed) and ss02 (round dot)."""

from __future__ import annotations

import math

from grandmono.drawing import GlyphCanvas
from grandmono.edges import Cap, level_width
from grandmono.metrics import StyleConfig
from grandmono.prague.kit import OVAL, Chisel


def build_digits(s: StyleConfig) -> dict[str, GlyphCanvas]:
    p = Chisel(s)
    pick = p.pick
    p.v, p.h = p.v * 1.02, p.h * 1.01
    v, h, hv = p.v, p.h, p.v / 2
    W, c, C, ov, b = p.W, p.c, float(s.fig_height), p.ov, p.bar_h
    top, low = C + ov, -ov
    L, R = pick(62.0, 52.0), W - pick(62.0, 52.0)
    G: dict[str, GlyphCanvas] = {}

    # 0: a lozenge in the middle, so it never passes for an O
    for name in ("zero", "zero.ss01", "zero.ss02"):
        g = p.canvas()
        p.leaning(g, L, R, low, top, k=0.85)
        if name == "zero":
            g.diamond(c, C / 2, 46, pick(88, 92))
        elif name == "zero.ss01":  # both ends of the slash lie inside the ring
            x, y, w = L + v - pick(7, 22), pick(139, 133), p.h * pick(0.90, 0.80)
            a = math.degrees(math.atan2(C - 2 * y, W - 2 * x))
            p.trace(g, [(x, y, a, w), (W - x, C - y, a, w)])
        else:
            g.oval(c, C / 2, pick(46, 48), pick(52, 54))
        G[name] = g

    g = p.canvas()
    x, r = c + 14, pick(156.0, 134.0)
    p.post(g, x - hv, x + hv, p.foot(x - hv, x + hv, 0, r, r, T=p.blade), [
        (x + hv, C + 6), (x + hv - 30, C + 6), (x - hv - pick(122, 108), C - 104), (x - hv - pick(108, 94), C - pick(148, 156)), (x - hv, C - pick(112, 116)),
    ])
    g.center_x_in_cell()
    G["one"] = g

    def base(g, x0, x1, reach, size):
        """The level foot of 2, with a wedge standing on its right end."""
        g.rect(x0, 0, x1, b)
        g.polygon([(x1 - reach, 0), (x1 + 1, 0), (x1 + 9, size), (x1 + 9 - pick(15, 19), size), (x1 - reach, b * 0.6)])

    g = p.canvas()
    tip = p.beak("tl", L + 14, top, True, size=1.62, drop=36.0)
    xr, y, foot = R - 10, C * 0.712, L + 2
    p.band(
        g,
        [tip[0], (c + 2, top, 0), (xr, y + 6, -90), (foot + v * 1.40, b * 0.7, 221)],
        [tip[1], (c - 14, top - h, 0), (xr - v * 1.02, y - 8, -90), (foot + 2, b * 0.7, 221)],
        square=OVAL * 1.02,
    )
    base(g, foot, R - 6, pick(76, 66), pick(150, 158))
    G["two"] = g

    # 3: a flat roof, a diagonal that breaks back, and an open bowl
    g = p.canvas()
    x0, x1, y = L + 14, R - 14, C * 0.560
    g.rect(x0, C - b, x1, C)
    g.polygon([(x0 + pick(64, 56), C), (x0 + 1, C), (x0 - 7, C - pick(150, 158)), (x0 - 7 + pick(15, 19), C - pick(150, 158)), (x0 + pick(64, 56), C - b)])
    t = p.tr * 1.02
    w = level_width((x1, C - b), (c - 40, y), t)
    foot = (c - pick(64, 62), y - 8)
    g.polygon([(x1, C - b * 0.8), (x1 - w, C - b * 0.8), foot, (foot[0] + w * 0.92, foot[1])])
    tip = p.beak("bl", L + 4, low, size=1.62, drop=34.0)
    p.band(
        g,
        [(foot[0], y - 8 - 20, 26), (c + 18, y - 10 + h * 0.36, 0), (R, C * 0.268, -90), (c - 16, low, 180), tip[0]],
        [(foot[0], y - 8 - 20 - h * 0.72, 26), (c + 2, y - 10 - h * 0.62, 0), (R - v * 1.02, C * 0.250, -90), (c - 28, low + h, 180), tip[1]],
        square=OVAL * 1.02,
    )
    g.polygon([(foot[0], foot[1]), (foot[0] + w * 0.92, foot[1]), (foot[0] + w * 0.92, foot[1] - 24), (foot[0], y - 28 - h * 0.72)])
    G["three"] = g

    g = p.canvas()
    x, y = R - pick(98, 88) - v, pick(166.0, 152.0)
    p.post(g, x, x + v, p.foot(x, x + v, 0, pick(66, 54), pick(66, 54)), [(x + v, C), (x, C)])
    left, apex, t = L - 14, x + v * 0.60, p.tr * 1.04
    w = level_width((left, y), (apex, C), t)
    g.polygon([(left, y + b), (apex - w * 0.62, C), (apex + w * 0.38, C), (left + w * 1.02, y + b * 0.8), (left + w, y + b * 0.4), (left, y + b * 0.4)])
    g.rect(left, y, R + 6, y + b)
    g.polygon([(R + 6 - 34, y), (R + 6 - 34, y + b), (R + 6, y + b + pick(26, 20)), (R + 6, y - pick(26, 20))])
    G["four"] = g

    g = p.canvas()
    x, w, y, join = L + 26, p.tr * 1.02, C * 0.632, C * 0.402
    bx = R - 18
    roof = Cap((x, join), [
        ("L", (x + 8, C)), ("L", (bx - pick(52, 46), C)), ("L", (bx - 4, C + pick(36, 32))), ("L", (bx + pick(20, 22), C + pick(36, 32))),
        ("L", (bx + 4, C - b)), ("L", (x + w + 6, C - b)), ("L", (x + w * 0.98, y - 32)),
    ])
    tip = p.beak("bl", L + 6, low, size=1.62, drop=34.0)
    p.band(
        g,
        [(*roof.end, 26), (c + 22, y, 0), (R, C * 0.310, -90), (c - 16, low, 180), tip[0]],
        [(*roof.start, 42), (c + 4, y - h, 0), (R - v * 1.02, C * 0.290, -90), (c - 28, low + h, 180), tip[1]],
        head=roof, square=OVAL * 1.02,
    )
    G["five"] = g

    g = p.canvas()
    y = C * 0.612
    p.leaning(g, L, R, low, y, k=0.95)
    tip = p.beak("tr", R - 26, top + 2, size=1.30, drop=26.0, a=(20.0, 44.0))
    p.band(
        g,
        [(L, y * 0.47, 90), (L, y * 0.47 + 22, 90), (c + 42, top + 2, 0), tip[0]],
        [(L + v * 1.02, y * 0.47, 90), (L + v * 1.02, y * 0.47 + 46, 90), (c + 62, top + 2 - h, 0), tip[1]],
        square=0.96,
    )
    G["six"] = g
    g = g.copy()
    g.rotate(180, c, C / 2)
    G["nine"] = g

    g = p.canvas()
    x0, x1, foot = L + 2, R + 2, c - 74
    g.rect(x0, C - b, x1, C)
    g.polygon([(x0 + pick(70, 62), C), (x0 + 1, C), (x0 - 7, C - pick(158, 164)), (x0 - 7 + pick(15, 19), C - pick(158, 164)), (x0 + pick(70, 62), C - b)])
    w = level_width((x1 - 60, C - b), (foot, 0), p.tl)
    g.polygon([(x1, C - b * 0.8), (x1 - w * 0.86, C - b * 0.8), (foot - w / 2, 0.0), (foot + w / 2 + 6, 0.0)])
    G["seven"] = g

    g = p.canvas()
    waist = C * 0.538
    p.leaning(g, L + 24, R - 24, waist - h * 0.46, top, v * 0.92, h * 0.94, 0.7)
    p.leaning(g, L, R, low, waist + h * 0.46, v * 1.02, h, 0.85)
    G["eight"] = g
    return G
