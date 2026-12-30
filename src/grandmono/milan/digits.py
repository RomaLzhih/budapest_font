"""Digits 0-9 and zero alternates (willow-petal jewel default, ss01 slashed, ss02 willow-petal dot) of Grand Mono Milan."""

from __future__ import annotations

import math

from grandmono.drawing import GlyphCanvas
from grandmono.edges import level_width
from grandmono.metrics import StyleConfig
from grandmono.milan.kit import Scala, petal_dot
from grandmono.nodes import backwards, contour, joined


def build_digits(s: StyleConfig) -> dict[str, GlyphCanvas]:
    p = Scala(s)
    pick = p.pick
    p.v, p.h = p.v * 1.02, p.h * 1.02
    p.r, p.bar = p.v * 1.04, p.h * 1.04
    v, h, hv = p.v, p.h, p.v * 0.5
    W, c, C, ov = p.W, p.c, float(s.fig_height), p.ov
    top, low = C + ov, -ov
    L, R = pick(56.0, 46.0), W - pick(56.0, 46.0)
    G: dict[str, GlyphCanvas] = {}

    # 0 : tilted luminous oval + slanted willow-petal jewel (ss01 slashed, ss02 small willow-petal dot)
    for name in ("zero", "zero.ss01", "zero.ss02"):
        g = p.canvas()
        p.ribbon_ring(g, L, R, low, top, p.r, h)
        if name == "zero":
            petal_dot(g, c, C * 0.50, pick(44, 52), pick(126, 134), deg=-24.0)
        elif name == "zero.ss01":
            # 4-corner straight slash strictly inside left & right flanks of ribbon_ring!
            w_sl = h * pick(1.16, 1.08)
            x1, y1 = L + p.r * 0.50, C * 0.28
            x2, y2 = R - p.r * 0.50, C * 0.72
            ang = math.atan2(y2 - y1, x2 - x1)
            nx, ny = -math.sin(ang) * w_sl * 0.5, math.cos(ang) * w_sl * 0.5
            g.polygon([
                (x1 + nx, y1 + ny), (x2 + nx, y2 + ny),
                (x2 - nx, y2 - ny), (x1 - nx, y1 - ny),
            ])
        else:
            petal_dot(g, c, C * 0.50, pick(36, 44), pick(58, 66), deg=-24.0)
        G[name] = g

    # 1 : its flag is steeper and straighter than the wing of an l
    g = p.canvas()
    xl, xr, tip = c + 10 - hv, c + 10 + hv, (c + 10 - hv - 132, C - 86)
    contour(g, [
        (xl, top - h * 1.42, (None, 202)), (tip[0] + h * 0.60, tip[1] - h * 0.82, (217, None)), (*tip, (None, 37)), (xl + v * 0.42, top, (15, None)), (xr, top),
        *p.lift(xr, 0.0, pick(162, 146), v), *p.foot(xl, 0.0, pick(150, 134)),
    ])
    g.center_x_in_cell()
    G["one"] = g

    # 2 : the spine runs into the left corner of the wave it stands on
    g = p.canvas()
    over, under = p.wave(L, R + 2, p.wave_base(18.0), 18.0)
    xe, ye = R - 14, C * 0.72
    spine = joined([(xe, ye, -90, 1.03), (L + v * 1.1 - 18, h * 0.55, 224)], over)
    contour(g, [
        (L + 18, C - 92, (None, 48), 1.03), (c, top, 0, 1.03), *spine, *backwards(under), (*over[0][:2], (None, 44), 1.03),
        (xe - p.r, ye, 90, 1.03), (c, top - h, 180, 1.03), (L + 18 + h * 0.75, C - 110, (224, None)),
    ])
    G["two"] = g

    g = p.canvas()
    waist = C * 0.56
    p.band(
        g,
        [(L + 22, C - 88, 48), (c + 4, top, 0), (R - 18, C * 0.76, -90), (c + 6, waist - h * 0.45, 180), (c - 64, waist - h * 0.45, 180)],
        [(L + 22 + h * 0.75, C - 106, 44), (c, top - h, 0), (R - 18 - p.r, C * 0.76, -90), (c + 4, waist + h * 0.45, 180), (c - 64, waist + h * 0.45, 180)],
        square=1.03,
    )
    p.band(
        g,
        [(c - 64, waist + h * 0.45, 0), (c + 12, waist + h * 0.45, 0), (R, C * 0.28, -90), (c, low, 180), (L + 14, 102, 136)],
        [(c - 64, waist - h * 0.45, 0), (c + 8, waist - h * 0.45, 0), (R - p.r, C * 0.28, -90), (c, low + h, 180), (L + 14 + h * 0.75, 124, 134)],
        square=1.03,
    )
    G["three"] = g

    # 4 : the diagonal runs from the corner of the wave to the corner of the stem
    g = p.canvas()
    fx, yb, amp = R - pick(106, 94) - v, pick(196.0, 184.0) + h * 0.5, 12.0
    p.feather_stem(g, fx, fx + v, 0.0, top, foot_l=pick(72, 62), flick_r=pick(84, 72))
    p.wave_bar(g, L, R + 2, yb, amp)
    ya = yb + p.bar / 2 - 0.36 * amp
    k, w = (fx - L) / (top - ya), level_width((L, ya), (fx, top), p.tr * 1.12)
    g.polygon([(L, ya), (fx, top), (fx + hv, top), (fx + hv, min(top, ya + (fx + hv - L - w) / k)), (L + w - k * h * 0.6, ya - h * 0.6)])
    G["four"] = g

    # 5 : one ribbon; the upright ends where the bowl leaves it
    g = p.canvas()
    x5, y5, w5 = L + 24, C * 0.583, p.tr * 1.15
    over, under = p.wave(x5, R - 10, p.wave_under(p.sill, 18.0), 18.0)
    contour(g, [
        *over, *joined(backwards(under), [(x5 + w5, top, -90), (x5 + w5, y5 - 12.0, (-90, 13), 1.03)]), (c + 16, y5, 0, 1.03), (R, C * 0.30, -90, 1.03), (c, low, 180, 1.03),
        (L + 14, 102, (136, None)), (L + 14 + h * 0.75, 124, (None, -46), 1.03), (c, low + h, 0, 1.03), (R - p.r, C * 0.30, 90, 1.03), (c + 8, y5 - h, 180, 1.03),
        (x5, y5 - h - 32.0, (207, None)),
    ])
    G["five"] = g

    y6 = C * 0.58
    yl = (low + y6) * 0.5 - 12.0  # where the ring reaches furthest to the left: there the long stroke grows out of it
    g = p.canvas()
    p.ribbon_ring(g, L, R, low, y6, p.r, h)
    p.band(
        g,
        [(L, yl, 90), (L, C * 0.72, 90), (c + 16, top, 0), (R - 14, top - 70, -38)],
        [(L + p.r, yl, 90), (L + p.r, C * 0.72, 90), (c + 14, top - h, 0), (R - 14 - h * 0.65, top - 90, -34)],
        square=1.03,
    )
    G["six"] = g
    g9 = g.copy()
    g9.scale(-1.0, -1.0, W * 0.5, C * 0.5)
    G["nine"] = g9

    # 7 : the stem hangs from the lifted end of the wave
    g = p.canvas()
    over, under = p.wave(L, R - 4, p.wave_under(p.sill, 20.0), 20.0)
    xe, ye = under[-1][:2]
    foot, mid = (c - 40, 0.0), (c + 10, C * 0.44)
    inner = joined(
        [(foot[0] - v * 0.48, 0.0, 86, 1.03), (mid[0] - v * 0.47, mid[1] + v * 0.15, 72, 1.03), (xe - v * 1.06, ye + 6.0, 62)], backwards(under),
    )
    contour(g, [
        *over, (xe, ye, (None, -118), 1.03), (mid[0] + v * 0.47, mid[1] - v * 0.15, -108, 1.03), (foot[0] + v * 0.48, 0.0, (-94, None)),
        (*inner[0][:2], (None, 86), *inner[0][3:]), *inner[1:],
    ])
    G["seven"] = g

    g = p.canvas()
    waist8 = C * 0.56
    p.ribbon_ring(g, L + 22, R - 22, waist8 - h * 0.46, top, p.r * 0.94, h * 0.96)
    p.ribbon_ring(g, L, R, low, waist8 + h * 0.46, p.r, h * 0.98)
    G["eight"] = g

    return G
