"""Plaque figures 0-9, and the zeros of ss01 (slashed) and ss02 (diamond)."""

from __future__ import annotations

import math

from budapest.drawing import GlyphCanvas
from budapest.metrics import StyleConfig
from budapest.plaque.kit import SPURS, Cap, Graver, level_width, outline, reverse, slab, spur


def build_digits(s: StyleConfig) -> dict[str, GlyphCanvas]:
    p = Graver(s)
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
            g.rect(c - pick(44, 52), C / 2 - pick(92, 88), c + pick(44, 52), C / 2 + pick(92, 88))
        elif name == "zero.ss01":
            p.diagonal(g, (L + v + 6, pick(150, 172)), (R - v - 6, C - pick(150, 172)), p.h * pick(0.86, 0.78))
        else:
            g.diamond(c, C / 2, pick(62, 74), pick(88, 100))
        G[name] = g

    g = p.canvas()
    x, reach = c + 18, slab(pick(170, 152))
    p.stem(g, x - hv, x + hv, 0, C, (reach, reach))
    tip = x - hv - pick(142, 128)  # the flag
    deep = pick(186, 204)
    outline(g, (x + 6, C), [
        ("L", (x - hv, C)), ("C", (x - hv - 38, C - 60), (tip + 62, C - 99), (tip, C - 108)),
        ("L", (tip, C - deep)), ("C", (tip + 60, C - deep + 6), (x - hv - 30, C - deep + 28), (x - hv + 4, C - deep + 58)),
        ("L", (x + 6, C - deep + 58)),
    ])
    g.center_x_in_cell()
    G["one"] = g

    g = p.canvas()
    outer, inner = p.end("tl", L + 10, top - pick(123, 133), True, 1.04)
    x, foot, y = R - 8, L - 6, C * 0.712
    p.band(
        g,
        [outer, (c - 2, top, 0), (x, y, -90), (foot + v * 1.36, h * 0.62, 219)],
        [inner, (c - 8, top - h, 0), (x - v, y + 4, -90), (foot + 4, h * 0.62, 219)],
        fit=[(1, 1, t)], spur_start=2,
    )
    p.bar(g, foot, R + 4, 0, h, None, (None, spur()))
    G["two"] = g

    g = p.canvas()
    waist = C * 0.535
    a, b = waist + h * 0.47, waist - h * 0.47
    x = c - 78
    outer, inner = p.end("tl", L + 16, top - pick(113, 123), True, 1.04)
    p.band(
        g,
        [outer, (c - 8, top, 0), (R - 26, (top + b) / 2 + 6, -90), (c + 8, b, 180), (x, b, 180)],
        [inner, (c - 12, top - h, 0), (R - 26 - v, (top - h + a) / 2, -90), (c + 6, a, 180), (x, a, 180)],
        fit=[(1, 1, t), (2, 2, t)], spur_start=2,
    )
    foot = p.end("bl", L + 4, low + pick(121, 131), False, 1.04)
    p.band(
        g,
        [(x, a, 0), (c + 14, a, 0), (R, (a + low) / 2, -90), (c - 8, low, 180), foot[0]],
        [(x, b, 0), (c + 10, b, 0), (R - v, (b + low + h) / 2, -90), (c - 12, low + h, 180), foot[1]],
        fit=[(1, 1, t), (2, 2, t)], spur_end=2,
    )
    G["three"] = g

    g = p.canvas()
    x, y, bar = R - pick(102, 92) - v, pick(168.0, 156.0), h * 0.97
    p.stem(g, x, x + v, 0, C, SPURS)
    left, apex = L - 12, x + v * 0.46
    w = level_width((left, y), (apex, C), p.v * pick(0.84, 0.76))
    g.polygon([  # the diagonal, down into the bar
        (left, y + bar * 0.72), (apex + v * 0.2 - w, C), (apex + v * 0.2, C), (left + w, y + bar * 0.72),
        (left + w, y + bar * 0.4), (left, y + bar * 0.4),
    ])
    p.bar(g, left, R + 16, y, y + bar, None, SPURS)
    G["four"] = g

    g = p.canvas()
    x, w, y, join = L + 26, v * 0.94, C * 0.640, C * 0.425
    beak, beak_cmds = p._corner((R - 14, C - h), (0.0, -1.0), (-1.0, 0.0), spur())
    roof = Cap((x, join), [  # up the stem, along the bar and back down to where the bowl leaves the stem
        ("L", (x, C)), ("L", (R - 14, C)), ("L", beak), *beak_cmds, ("L", (x + w, C - h)), ("L", (x + w * 0.92, y - 65)),
    ])
    rise = math.degrees(math.atan2(y - h - join, 112))
    p.band(
        g,
        [(*roof.end, 30), (c + 16, y, 0), (R, (y + low) / 2, -90), (c - 10, low, 180), foot[0]],
        [(*roof.start, rise), (c + 4, y - h, 0), (R - v, (y + low) / 2, -90), (c - 14, low + h, 180), foot[1]],
        fit=[(1, 1, t), (2, 2, t)], head=roof, spur_end=2,
    )
    G["five"] = g

    g = p.canvas()
    y = C * 0.635
    p.ring(g, L, R, low, y, v, h)
    outer, inner = p.end("tr", R - 14, top - pick(108, 118), False, 1.04)
    p.band(
        g,
        [(L, y * 0.48, 90), (L, y * 0.48 + 28, 90), (c + 34, top, 0), outer],
        [(L + v, y * 0.48, 90), (L + v, y * 0.48 + 36, 90), (c + 40, top - h, 0), inner],
        fit=[(1, 1, t)], spur_end=2,
    )
    G["six"] = g
    g = g.copy()
    g.rotate(180, c, C / 2)
    G["nine"] = g

    g = p.canvas()
    corner, foot_x = R + 2, c - 77
    w = level_width((corner - 60, C - h), (foot_x, 0), v * 0.97)
    b, b_cmds = reverse(p._corner((L - 2, C - h), (0.0, -1.0), (1.0, 0.0), spur()))
    outline(g, (L - 2, C), [
        ("L", (corner, C)), ("L", (corner, C - h)), ("L", (foot_x + w / 2, 0.0)), ("L", (foot_x - w / 2, 0.0)),
        ("L", (corner - w, C - h)), ("L", b), *b_cmds,
    ])
    G["seven"] = g

    g = p.canvas()
    waist = C * 0.530
    p.ring(g, L + 18, R - 18, waist - h * 0.46, top, v * 0.95, h * 0.95)
    p.ring(g, L, R, low, waist + h * 0.46, v, h)
    G["eight"] = g
    return G
