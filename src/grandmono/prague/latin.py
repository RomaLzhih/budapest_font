"""Prague letters beyond the basic alphabet: æ œ Æ Œ, the capital sharp s, and the pound sign.

Two letters share one cell here, so their strokes are as thin as those of m, and the upright in the
middle belongs to both of them.
"""

from __future__ import annotations

from dataclasses import replace

from grandmono.drawing import GlyphCanvas
from grandmono.edges import Cap, edge, level_width, outline, root
from grandmono.glyphs.cursive import build_joined, slanted
from grandmono.glyphs.latin_ext import upside_down
from grandmono.metrics import StyleConfig
from grandmono.prague.italic import Reed
from grandmono.prague.kit import OVAL, SHOULDER, Chisel

THIN = 0.84, 0.74  # the strokes of æ and œ over those of the other letters, Regular and Bold


def build_latin(s: StyleConfig, glyphs: dict[str, GlyphCanvas]) -> dict[str, GlyphCanvas]:
    p = Chisel(s)
    joined = replace(s, v_stem=s.v_stem * p.pick(*THIN), h_stem=s.h_stem * p.pick(0.96, 0.88))
    if s.is_italic:
        pen = Reed(joined)
        small = build_joined(pen, lambda g, xl, xs: _high_a(Chisel(joined), g, xl, xs, pen.end("tl", xl + 20.0, s.x_height - p.pick(84.0, 92.0), True)))
    else:
        q = Chisel(joined)
        small = {"ae": _ae(q), "oe": _oe(q)}
    p.v, p.h = p.v * 1.04, p.h * 1.02  # as in the capitals
    p.tl, p.tr, p.H = p.tl * 1.03, p.tr * 1.02, p.H * 1.04
    capitals = {"AE": _capital_ae(p), "OE": _capital_oe(p), "uni1E9E": _capital_sharp_s(p), "sterling": _pound(p)}
    if s.is_italic:
        slanted(capitals, s, s.cap_height, 10.0)
    return capitals | small | {"questiondown": upside_down(glyphs["question"], s)}


# ---- æ œ ---------------------------------------------------------------


def _edges(p: Chisel) -> tuple[float, float, float]:
    """The left edge of æ and œ, and both edges of the upright in the middle."""
    return p.pick(38.0, 32.0), p.c - p.v / 2, p.c + p.v / 2


def _narrow_e(p: Chisel, g: GlyphCanvas) -> None:
    """The e on the right: its left side is the upright in the middle."""
    v, h, xh, pick, (d, lift) = p.v, p.h, p.xh, p.pick, p.lean
    edge_, left, _ = _edges(p)
    right = p.W - edge_ - 2
    c, m, yt, yb = (left + right) / 2, xh / 2, xh + p.ov, -p.ov
    bar, vr = p.bar_h * pick(0.98, 0.92), v * pick(0.96, 0.92)
    b0 = xh * pick(0.505, 0.515) - bar / 2
    b1 = b0 + bar
    low = p.point("br", right, yb, 60.0, h * 0.72, a=(48.0, 34.0))
    p.band(
        g,
        [(right, b0, 90), (right, m + 24, 90), (c - 2, yt, 180), (left, m - 4, -90), (c + 14, yb, 0), low[0]],
        [(left + v, b0, -90), (left + v, m - 12, -90), (c + 24, yb + h, 0), low[1]],
    )
    eye = [(right - vr, b1, 90), (right - vr, m + 20, 90), (c - 6, yt - h, 180), (left + v, m + lift * 0.6, -90), (left + v, b1, -90)]
    outline(g, (left + v, b1), [("L", (right - vr, b1))] + edge(eye, OVAL), hole=True)


def _high_a(p: Chisel, g: GlyphCanvas, left: float, xi: float, tip) -> None:
    """The a of æ: its shoulder comes from `tip`, turns hard and goes down as the upright, whose left edge is xi."""
    v, h, xh, pick = p.v, p.h, p.xh, p.pick
    xr = xi + v
    c, m, yt, yb = (left + xr) / 2, xh / 2 - 4, xh + p.ov, -p.ov
    p.band(
        g,
        [tip[0], (c + 24, yt, 0, SHOULDER), (xr, xh - 160, -90), (xr, m, -90)],
        [tip[1], (c + 8, yt - h, 0, 1.0), (xi, xh - 186, -90), (xi, m, -90)],
    )
    roof = xh * pick(0.594, 0.578)
    p.band(
        g,
        [(xi + 30, roof + 3, 180), (c + 4, roof - 6, 188), (left, 146, -90), (c - 44, yb, 0), (xi + 44, 62, 52), root((xi + 44, 62, 52), 1)],
        [(xi + 30, roof - h + 3, 180), (c + 10, roof - h - 6, 188), (left + v, 156, -90), (c - 26, yb + h, 0),
         (xi + 16, 62 + p.join * 1.24, 66), root((xi + 16, 62 + p.join * 1.24, 66), 1)],
    )


def _ae(p: Chisel) -> GlyphCanvas:
    g = p.canvas()
    left, xi, _ = _edges(p)
    _high_a(p, g, left, xi, p.beak("tl", left + 22, p.xh + p.ov, True, size=1.50, drop=30.0))
    _narrow_e(p, g)
    return g


def _oe(p: Chisel) -> GlyphCanvas:
    g = p.canvas()
    left, _, xr = _edges(p)
    p.leaning(g, left, xr, -p.ov, p.xh + p.ov, k=0.60)
    _narrow_e(p, g)
    return g


# ---- capitals ----------------------------------------------------------


def _arms(p: Chisel, g: GlyphCanvas, x0, x1, b, m) -> None:
    """The three arms of an E, with the beaks of its own arms a little smaller."""
    C, pick, size = p.cap, p.pick, p.pick(104.0, 110.0)

    def beak(x, y, up, reach, size):
        k = 1 if up else -1
        g.polygon([(x - reach, y), (x - 1, y), (x + 7, y + k * size), (x + 7 - pick(15, 19), y + k * size), (x - reach, y + k * b * 0.5)])

    g.rect(x0, C - b, x1 - 8, C)
    beak(x1 - 7, C, False, pick(58, 52), size + 22)
    g.rect(x0, 0, x1 + 2, b)
    beak(x1 + 3, 0, True, pick(64, 56), size + 34)
    x, k = x1 - pick(62.0, 56.0), pick(30.0, 24.0)
    g.rect(x0, m - b / 2, x, m + b / 2)
    g.polygon([(x - 28, m - b / 2), (x - 28, m + b / 2), (x, m + b / 2 + k), (x, m - b / 2 - k)])


def _capital_ae(p: Chisel) -> GlyphCanvas:
    """The thin leg of the A, and an E whose stem is the heavy one."""
    g, pick, C = p.canvas(), p.pick, p.cap
    v, b = p.v * pick(0.92, 0.80), p.bar_h * pick(0.97, 0.90)
    x, left, t = pick(278.0, 270.0), pick(30.0, 26.0), p.tr * pick(0.92, 0.88)
    top = x + pick(14.0, 10.0)  # the middle of the leg, where it starts at the top
    low = left + pick(34.0, 28.0) + t * 0.55
    w = level_width((low, 0), (top, C), t)
    g.polygon(p.slope((top, C), (low, 0.0), w))
    p.foot_on(g, (low, 0.0), (top, C), w, pick(34, 26), pick(30, 22))
    k = pick(24.0, 18.0)  # a small flag, as on the apex of A
    g.polygon([(top - w / 2 - k, C), (top + w / 2, C), (top + w / 2, C - 60), (top - w / 2 - 10, C - 48), (top - w / 2 - k, C - p.T)])
    g.polygon([(x, 0.0), (x + v, 0.0), (x + v, C), (x, C)])
    y = (x - 8.0 - low - w / 2) * C / (top - low)  # the white between leg and stem ends 8 wide, not in the point of a needle
    g.polygon([(x - 12.0, y), (x + 4.0, y), (x + 4.0, y + 40.0), (x, y + 40.0)])
    _arms(p, g, x + v / 2, p.W - 44.0, b, C * 0.520)
    y = C * pick(0.285, 0.265)
    g.rect(low + (top - low) * y / C, y - b / 2, x + v / 2, y + b / 2)
    return g


def _capital_oe(p: Chisel) -> GlyphCanvas:
    """The left half of an O that runs out level into the arms of an E."""
    g, pick, C, (d, lift) = p.canvas(), p.pick, p.cap, p.lean
    v, b = p.v * pick(0.93, 0.80), p.bar_h * pick(0.97, 0.90)
    left, x = pick(34.0, 28.0), pick(300.0, 294.0)
    p.band(
        g,
        [(x + v / 2, C, 180), (left + 204, C, 180), (left, C / 2 - 4, -90), (left + 212, 0, 0), (x + v / 2, 0, 0)],
        [(x + v / 2, C - b, 180), (left + 192, C - b, 180), (left + v * 1.03, C / 2 + lift, -90), (left + 228, b, 0), (x + v / 2, b, 0)],
        square=OVAL * 1.03,
    )
    g.polygon([(x, b / 2), (x + v, b / 2), (x + v, C - b / 2), (x, C - b / 2)])
    _arms(p, g, x + v / 2, p.W - 44.0, b, C * 0.520)
    return g


def _capital_sharp_s(p: Chisel) -> GlyphCanvas:
    """The stem of the ß on its wedge, a level roof, and a diagonal that breaks back into an open bowl, as in 3."""
    g, pick, C, low = p.canvas(), p.pick, p.cap, -p.ov
    v, h, b = p.v * pick(0.98, 0.86), p.h * pick(1.0, 0.96), p.bar_h * pick(1.0, 0.96)
    x, corner, R = pick(76.0, 62.0), p.W - pick(64.0, 54.0), p.W - pick(44.0, 36.0)
    xs, y = x + v, C * 0.590
    p.band(
        g,
        [(x, p.H, 90), (x, C - 196, 90), (x + 186, C, 0), (corner, C, None)],
        [(xs, 0, 90), (xs, C - 206, 90), (x + 200, C - b, 0), (corner, C - b, None)],
        head=Cap.around(p.foot(x, xs, right=0)), square=OVAL * 1.04,
    )
    foot = (xs + pick(84.0, 72.0), y)
    w = level_width((corner, C - b), (foot[0] + p.tr / 2, y), p.tr)
    g.polygon([(corner, C - b), (corner, C - b * 0.5), (corner - w, C - b * 0.5), (corner - w, C - b), foot, (foot[0] + w * 0.92, y)])
    c = (foot[0] + R) / 2
    tip = p.beak("bl", xs + pick(70.0, 60.0), low, size=1.22, drop=20.0)
    p.band(
        g,
        [(foot[0], y - 20, 26), (c + 20, y - 2 + h * 0.36, 0), (R, C * 0.278, -90), (c, low, 180), tip[0]],
        [(foot[0], y - 17 - h * 0.72, 33), (foot[0] + (R - v - foot[0]) * 0.42, y - 2 - h * 0.62, 0), (R - v * 1.02, C * 0.264, -90), (c - 16, low + h, 180), tip[1]],
        square=OVAL * 1.02,
    )
    g.polygon([foot, (foot[0] + w * 0.92, y), (foot[0] + w * 0.92, y - 14), (foot[0], y - 40)])
    return g


def _pound(p: Chisel) -> GlyphCanvas:
    """The stem of the f with its beak, on the foot of an L."""
    g, pick, C = p.canvas(), p.pick, p.cap
    v, b, top = p.v * pick(0.98, 0.92), p.bar_h, C + p.ov
    x, arm = pick(180.0, 166.0), p.W - pick(58.0, 50.0)
    tip = p.beak("tr", p.W - pick(62.0, 52.0), top, size=1.70, drop=32.0)
    p.band(
        g,
        [(x, b / 2, 90), (x, C - 196, 90), (x + 172, top, 0), tip[0]],
        [(x + v, b / 2, 90), (x + v, C - 208, 90), (x + 194, top - p.h, 0), tip[1]],
        square=OVAL * 1.03,
    )
    g.polygon([*p.foot(x, x + v, 0.0, pick(114.0, 100.0), 0, T=p.blade), (x + v, p.H), (x, p.H)])
    g.rect(x + v / 2, 0, arm - 2, b)
    size = pick(118.0, 122.0)
    g.polygon([(arm - pick(77, 67), 0), (arm - 2, 0), (arm + 6, size + 26), (arm + 6 - pick(15, 19), size + 26), (arm - pick(77, 67), b * 0.5)])
    y = C * 0.500
    g.polygon([(x - pick(106, 94), y - b), (x - pick(106, 94), y), (x + v + pick(150, 132), y), (x + v + pick(150, 132) - b * 0.42, y - b)])
    return g
