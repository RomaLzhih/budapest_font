"""Digits 0-9 and zero alternates (ss01 slashed, ss02 round-dot) of Grand Mono London (Oxford Gothic)."""

from __future__ import annotations

import math

from grandmono.drawing import GlyphCanvas
from grandmono.edges import level_width
from grandmono.london.kit import Lancet
from grandmono.metrics import StyleConfig
from grandmono.nodes import Bar


def build_digits(s: StyleConfig) -> dict[str, GlyphCanvas]:
    p = Lancet(s)
    pick = p.pick
    p.v, p.h = p.v * 1.02, p.h * 1.02
    p.r, p.bar = p.v * 1.02, p.h * 1.06
    v, h, hv = p.v, p.h, p.v / 2
    W, c, C, ov, b = p.W, p.c, float(s.fig_height), p.ov, p.bar
    top, low = C + ov, -ov
    L, R = pick(46.0, 36.0), W - pick(46.0, 36.0)
    roof, yh = 138.0, h * 1.14
    G: dict[str, GlyphCanvas] = {}

    # 0 : Westminster lancet + vertical gothic diamond spire (default), slashed (ss01), round dot (ss02)
    for name in ("zero", "zero.ss01", "zero.ss02"):
        g = p.canvas()
        if name == "zero.ss01":
            # Add the 4-corner straight slash FIRST so it precedes the two straight ring contours,
            # with all 4 corners strictly inside the ink of the left and right lancet flanks!
            w_sl = h * pick(0.92, 0.84)
            x1, y1 = L + p.r * 0.48, C * 0.27
            x2, y2 = R - p.r * 0.48, C * 0.73
            ang = math.atan2(y2 - y1, x2 - x1)
            nx, ny = -math.sin(ang) * w_sl * 0.5, math.cos(ang) * w_sl * 0.5
            g.polygon([
                (x1 + nx, y1 + ny), (x2 + nx, y2 + ny),
                (x2 - nx, y2 - ny), (x1 - nx, y1 - ny),
            ])
        p.lancet_ring(g, L, R, low, top, p.r, h, roof=roof)
        if name == "zero":
            p.diamond(g, c, C / 2, pick(44, 52), pick(126, 134))
        elif name == "zero.ss02":
            g.oval(c, C / 2, pick(46, 54), pick(46, 54))
        G[name] = g

    # 1 : proud gothic pillar + angled nose + broad gothic foot bar (width >= 400, centered)
    g = p.canvas()
    x = c + 12
    foot_ext = pick(144.0, 128.0)
    p.pillar(g, x - hv, x + hv, 0.0, C, head_spur="flat", foot_spur="flat")
    g.polygon([
        (x - hv - foot_ext, 0.0), (x + hv + foot_ext, 0.0),
        (x + hv + foot_ext, b), (x + hv, b * 1.24),
        (x - hv, b * 1.24), (x - hv - foot_ext, b),
    ])
    g.polygon([
        (x + hv, C), (x - hv, C),
        (x - hv - pick(128, 114), C - 108), (x - hv - pick(98, 86), C - 160),
        (x - hv + 16, C - 96),
    ])
    g.center_x_in_cell()
    G["one"] = g

    # 2 : pointed gothic arch + crisp diagonal + broad diamond-tipped base
    g = p.canvas()
    neck = C * 0.56
    g.polygon([
        (L + 12, C - 116), (c, top), (R - 8, C - 124), (R - 8, neck),
        (L + v * 1.15 + (R - 8 - L - v * 1.15) * b * 0.6 / (neck - b * 0.4), b),
        *reversed(p.beak(R, 0.0, 1, 1, (18.0, b, 28.0, 48.0))), (L, 0.0), (L, b),
        (R - 8 - p.r, neck), (R - 8 - p.r, C - 124 - yh * 0.3),
        (c, top - yh), (L + 12 + yh * 0.55, C - 116 - yh * 0.8),
    ])
    G["two"] = g

    # 3 : flat-topped gothic 3 with angular neck & pointed lancet lower bowl (1 unified upper+lower overlap)
    g = p.canvas()
    waist = C * 0.54
    wd = level_width((R - 14, C - b), (c - 32, waist), p.tl * 0.96)
    d = Bar.from_ends((R - 10 - wd / 2, C - b / 2), (c - 22, waist - b * 0.3), wd)
    low3 = waist - b / 2
    g.polygon([
        (L + 14, C), (R - 10, C), (R - 10, C - b / 2), (d.right(low3), low3), (d.left(low3), low3), (d.left(C - b), C - b), (L + 14, C - b),
    ])
    g.polygon([
        (c - 52, waist + b * 0.5), (c + 24, waist + b * 0.5), (R, waist - 86),
        (R, 114), (c, low), (L + 12, 96), (L + 12 + yh * 0.55, 96 + yh * 0.78),
        (c, low + yh), (R - p.r, 114 + yh * 0.35), (R - p.r, waist - 86 - yh * 0.25),
        (c + 16, waist - b * 0.5), (c - 52, waist - b * 0.5),
    ])
    G["three"] = g

    # 4 : crisp architectural 4 with gothic foot
    g = p.canvas()
    fx, fy = R - pick(106, 94) - v, pick(182.0, 170.0)
    p.pillar(g, fx, fx + v, 0.0, C, head_spur="flat", foot_spur="both")
    left, apex = L, fx + v * 0.62
    w = level_width((left, fy), (apex, C), p.tr * 1.02)
    g.polygon([(left, fy + b), (fx, C), (apex + w * 0.4, C), (left + w, fy + b * 0.4), (left, fy + b * 0.4)])
    g.rect(left, fy, R + 2, fy + b)
    G["four"] = g

    # 5 : flat gothic top + vertical pillar + pointed lancet belly (deeply overlapping join)
    g = p.canvas()
    x5, y5 = L + 18, C * 0.62
    g.rect(x5, C - b, R - 12, C)
    p.pillar(g, x5, x5 + v * 0.94, C * 0.40, C, head_spur="flat", foot_spur="flat")
    g.polygon([
        (x5 + 6, y5 - 24), (c + 20, y5), (R, y5 - 90), (R, 114), (c, low),
        (L + 12, 96), (L + 12 + yh * 0.55, 96 + yh * 0.78), (c, low + yh),
        (R - p.r, 114 + yh * 0.35), (R - p.r, y5 - 90 - yh * 0.25), (c + 12, y5 - yh), (x5 + 6, y5 - 24 - yh),
    ])
    G["five"] = g

    # 6 & 9 : Westminster lancet lower bowl + peaked gothic upper hood (solid overlap into ring)
    y6 = C * 0.60
    g = p.canvas()
    p.lancet_ring(g, L, R, low, y6, p.r, h, roof=100.0)
    g.polygon([
        (L, y6 - 130), (L, C - 124), (c + 14, top), (R - 12, top - 86),
        (R - 12 - yh * 0.55, top - 86 - yh * 0.8), (c + 10, top - yh),
        (L + p.r, C - 124 - yh * 0.3), (L + p.r, y6 - 130),
    ])
    G["six"] = g

    g9 = g.copy()
    g9.scale(-1.0, -1.0, W * 0.5, C * 0.5)
    G["nine"] = g9

    # 7 : diamond-spurred gothic top bar + bold diagonal leg
    g = p.canvas()
    wd = level_width((R - 30, C - b), (c - 34, 0), p.tl * 1.02)
    d = Bar.from_ends((R - wd / 2, C - b / 2), (c - 34, 0.0), wd)
    g.polygon([
        (R, C), (R, C - b / 2), (d.right(0.0), 0.0), (d.left(0.0), 0.0), (d.left(C - b), C - b),
        *reversed(p.beak(L, C, -1, -1, (22.0, 54.0, 30.0, 54.0))),
    ])
    G["seven"] = g

    # 8 : twin stacked Westminster lancet rings
    g = p.canvas()
    waist8 = C * 0.54
    p.lancet_ring(g, L + 18, R - 18, waist8 - h * 0.45, top, p.r * 0.94, h * 0.90, roof=86.0)
    p.lancet_ring(g, L, R, low, waist8 + h * 0.45, p.r, h * 0.94, roof=96.0)
    G["eight"] = g

    return G
