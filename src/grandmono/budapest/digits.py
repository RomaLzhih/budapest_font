"""Budapest figures 0-9, and the zeros of ss01 (slashed) and ss02 (diamond)."""

from __future__ import annotations

import math

from grandmono.budapest.bit import soften
from grandmono.budapest.kit import Cutter
from grandmono.drawing import GlyphCanvas
from grandmono.edges import Cap, level_width, outline, polar
from grandmono.metrics import StyleConfig


def build_digits(s: StyleConfig) -> dict[str, GlyphCanvas]:
    p = Cutter(s)
    pick = p.pick
    v, h = p.v * 1.01, p.h * 1.01
    hv, t = v / 2, (v + h) / 2 * 1.02
    W, c, C = p.W, p.c, float(s.fig_height)
    top, low = C + p.ov, -p.ov
    L, R = p.round_x + 10, W - p.round_x - 10
    G: dict[str, GlyphCanvas] = {}

    # 0: an upright bar in the middle, so it never passes for an O
    for name in ("zero", "zero.ss01", "zero.ss02"):
        g = p.canvas()
        p.ring(g, L, R, low, top, v, h)
        if name == "zero":
            g.rect(c - pick(44, 47), C / 2 - pick(92, 88), c + pick(44, 47), C / 2 + pick(92, 88))
        elif name == "zero.ss01":  # both ends of the slash lie inside the ring
            x, y, w = L + v - pick(12, 27), pick(126, 122), p.h * pick(0.86, 0.78)
            a = math.degrees(math.atan2(C - 2 * y, W - 2 * x))
            p.trace(g, [(x, y, a, w), (W - x, C - y, a, w)])
        else:  # a finer bit: the one that cuts the strokes would turn the diamond into a round dot
            core = p.canvas()
            core.diamond(c, C / 2, pick(68, 74), pick(104, 116))
            g.contours += soften(core, 20.0).contours
        G[name] = g

    g = p.canvas()
    x, reach = c + 18, hv + pick(160, 142)
    p.stem(g, x - hv, x + hv, h / 2, C)
    p.bar(g, x - reach, x + reach, 0, h)
    a, b = (x + hv * 0.2, C - hv * 0.75), (x - pick(186, 176), C - pick(168, 178))  # the flag: one straight cut
    d = math.hypot(a[0] - b[0], a[1] - b[1])
    n = (-(a[1] - b[1]) / d * v * 0.46, (a[0] - b[0]) / d * v * 0.46)
    g.polygon([(a[0] + n[0], min(a[1] + n[1], C)), (x + hv, C), (a[0] - n[0], a[1] - n[1]), (b[0] - n[0], b[1] - n[1]), (b[0] + n[0], b[1] + n[1])])
    g.center_x_in_cell()
    G["one"] = g

    g = p.canvas()
    outer, inner = p.tip("tl", L + 18, top, True, h=h)
    x, foot, y = R - 8, L - 6, C * 0.700
    n = polar(219 + 90, h * 0.49)  # the diagonal and the foot end on the same half circle
    out, into = (foot + h / 2 + n[0], h / 2 + n[1], 219), (foot + h / 2 - n[0], h / 2 - n[1], 219)
    p.band(
        g,
        [outer, (c + 10, top, 0), (x, y, -90), out],
        [inner, (c + 4, top - h, 0), (x - v, y + 4, -90), into],
        fit=[(1, 1, t)],
    )
    p.bar(g, foot, R + 2, 0, h)
    G["two"] = g

    g = p.canvas()
    waist = C * 0.530
    a, b = waist + h * 0.47, waist - h * 0.47
    x = c - 88
    outer, inner = p.tip("tl", L + 20, top, True, h=h)
    p.band(
        g,
        [outer, (c + 6, top, 0), (R - 22, (top + b) / 2 + 6, -90), (c + 14, b, 180), (x, b, 180)],
        [inner, (c + 2, top - h, 0), (R - 22 - v, (top - h + a) / 2, -90), (c + 12, a, 180), (x, a, 180)],
        fit=[(1, 1, t), (2, 2, t)],
    )
    foot = p.tip("bl", L + 8, low, h=h)
    p.band(
        g,
        [(x, a, 0), (c + 20, a, 0), (R, (a + low) / 2, -90), (c + 4, low, 180), foot[0]],
        [(x, b, 0), (c + 16, b, 0), (R - v, (b + low + h) / 2, -90), (c, low + h, 180), foot[1]],
        fit=[(1, 1, t), (2, 2, t)],
    )
    G["three"] = g

    g = p.canvas()
    x, y, bar = R - pick(96, 86) - v, pick(160.0, 150.0), h * 0.97
    p.stem(g, x, x + v, 0, C)
    left = L - 12
    a, b, q = (left + bar / 2, y + bar / 2), (x + v / 2, C - v / 2), v * pick(0.42, 0.38)  # from the round end of the bar to that of the stem
    d = math.dist(a, b)
    n = (-(b[1] - a[1]) / d * q, (b[0] - a[0]) / d * q)
    g.polygon([(a[0] + n[0], a[1] + n[1]), (b[0] + n[0], b[1] + n[1]), (b[0] - n[0], b[1] - n[1]), (a[0] - n[0], a[1] - n[1])])
    p.bar(g, left, R + 12, y, y + bar)
    G["four"] = g

    g = p.canvas()
    x, w, y, join = L + 26, v * 0.94, C * 0.640, C * 0.402
    roof = Cap((x, join), [  # up the stem, along the bar and back down to where the bowl leaves the stem
        ("L", (x, C)), ("L", (R - 14, C)), ("L", (R - 14, C - h)), ("L", (x + w, C - h)), ("L", (x + w * 0.92, y - 38)),
    ])
    rise = math.degrees(math.atan2(y - h - join, 112))
    p.band(
        g,
        [(*roof.end, 24), (c + 24, y, 0), (R, (y + low) / 2, -90), (c + 2, low, 180), foot[0]],
        [(*roof.start, rise), (c + 12, y - h, 0), (R - v, (y + low) / 2, -90), (c - 2, low + h, 180), foot[1]],
        fit=[(1, 1, t), (2, 2, t)], head=roof,
    )
    G["five"] = g

    g = p.canvas()
    y = C * 0.630
    p.ring(g, L, R, low, y, v, h)
    outer, inner = p.tip("tr", R - 20, top, h=h)
    p.band(
        g,
        [(L, y * 0.48, 90), (L, y * 0.48 + 40, 90), (c + 12, top, 0), outer],
        [(L + v, y * 0.48, 90), (L + v, y * 0.48 + 48, 90), (c + 16, top - h, 0), inner],
        fit=[(1, 1, t)],
    )
    G["six"] = g
    g = g.copy()
    g.rotate(180, c, C / 2)
    G["nine"] = g

    g = p.canvas()
    corner, foot_x = R + 2, c - 70
    w = level_width((corner - 60, C - h), (foot_x, 0), v * 0.97)
    outline(g, (L - 2, C), [
        ("L", (corner, C)), ("L", (corner, C - h)), ("L", (foot_x + w / 2, 0.0)), ("L", (foot_x - w / 2, 0.0)),
        ("L", (corner - w, C - h)), ("L", (L - 2, C - h)),
    ])
    G["seven"] = g

    g = p.canvas()
    waist = C * 0.525
    p.ring(g, L + 14, R - 14, waist - h * 0.46, top, v * 0.95, h * 0.95)
    p.ring(g, L, R, low, waist + h * 0.46, v, h)
    G["eight"] = g
    return G
