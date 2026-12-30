"""Copenhagen letters beyond the basic alphabet: æ œ Æ Œ, the capital sharp s, and the pound sign.

Two letters share one cell here, so their heavy strokes are as slender as those of m, and the one in
the middle belongs to both of them. Bars and roofs lie in the same rows of pixels as those of the other letters.
"""

from __future__ import annotations

from dataclasses import replace

from grandmono.copenhagen.kit import UncialKit, onward
from grandmono.drawing import GlyphCanvas
from grandmono.edges import cross_lines, polar
from grandmono.glyphs.latin_ext import upside_down
from grandmono.metrics import StyleConfig
from grandmono.nodes import Bar, contour, joined

THIN = 0.80, 0.70  # the heavy strokes of æ and œ over those of the other letters, Regular and Bold


def build_latin(s: StyleConfig, glyphs: dict[str, GlyphCanvas]) -> dict[str, GlyphCanvas]:
    small = _small(UncialKit(replace(s, v_stem=s.v_stem * THIN[s.is_bold], h_stem=s.h_stem * (0.90, 0.84)[s.is_bold])))
    p = UncialKit(s)
    p.v, p.h = p.v * 1.04, p.h * 1.02  # as in the other capitals
    p.r = p.v * 1.03
    capitals = {"AE": _capital_ae(p), "OE": _capital_oe(p), "uni1E9E": _capital_sharp_s(p), "sterling": _pound(p)}
    if s.is_italic:
        for g in capitals.values():
            g.shear(s.italic_angle, s.cap_height * 0.44)
    return capitals | small | {"questiondown": upside_down(glyphs["question"], s)}


# ---- æ œ ---------------------------------------------------------------


def _small(p: UncialKit) -> dict[str, GlyphCanvas]:
    h, r, c, xh, pick, ov = p.h, p.r, p.c, p.xh, p.pick, p.ov
    yt, yb, cy = xh + ov, -ov, xh * 0.50
    left, xi, xr, right = pick(36.0, 28.0), c - r / 2, c + r / 2, p.W - pick(36.0, 28.0)

    def narrow_e(g: GlyphCanvas) -> None:
        """The e on the right: its heavy flank is the stroke in the middle."""
        m, bar, rr = (xi + right) / 2, pick(307.7 - h, 232.0), r * 0.94
        end = (right - 2 - h * 0.74, yb + 110)
        lw, tw, rw = (xr, cy, 90), (m - 2, yt - h, 0), (right - rr, bar + h, -90)
        contour(g, [
            (right, cy + 34, 90, 1.01), (m, yt, 180, 1.01), (xi, cy, -90, 1.01), (m + 8, yb, 0, 1.01), (right - 2, yb + 86, (50, None)),
            (*end, (None, onward(0, (m + 10, yb + h), end) + 180)), *joined([(m + 10, yb + h, 180), lw, tw], [(xi, bar), (right, bar)]),
        ])
        contour(g, joined([(m, bar + h), (xi, bar + h)], [lw, tw, rw])[1:], hole=True)

    G = {"ae": p.canvas(), "oe": p.canvas()}
    g, cx = G["oe"], (left + xr) / 2
    contour(g, [(cx, yt, 0, 1.01), (xr, cy, -90, 1.01), (cx, yb, 180, 1.01), (left, cy, 90, 1.01)])
    contour(g, [(cx - 10, yt - h, 0), (xi, cy + 10, -90), (cx + 10, yb + h, 180), (left + r, cy - 10, 90)], hole=True)

    g, w = G["ae"], xi - left
    m, tip = (left + xr) / 2 + 2, (left + 20.0, yt - 62.0)
    end = (tip[0] + h * 0.70, tip[1] - h * 0.52)
    contour(g, [
        (*tip, (None, 46), 1.01), (m, yt, 0, 1.01), (xr, xh - 128, -90), (xr, cy), (xi, cy),
        (xi, xh - 138, (None, 90), 1.01), (m - 6, yt - h, 180, 1.01), (*end, (onward(180, (m - 6, yt - h), end), None)),
    ])
    hang, xb = xh * 0.575, left + w * 0.52
    p.band(
        g,
        [(xi + r * 0.5, hang - 30, 154), (xb + 4, hang, 180), (left, hang * 0.48, -90), (xb, yb, 0), (xi + r * 0.80, 84, 56)],
        [(xi + r * 0.5, hang - 30 - h * 1.06, 152), (xb + 12, hang - h, 180), (left + r, hang * 0.48, -90), (xb + 12, yb + h, 0), (xi + r * 0.80 - h * 0.5, 84 + h * 0.86, 58)],
    )
    for g in G.values():
        narrow_e(g)
        if p.s.is_italic:
            g.shear(p.s.italic_angle, xh * 0.5)
    return G


# ---- capitals ----------------------------------------------------------


def _round_e(p: UncialKit, g: GlyphCanvas, x: float, end: float, v: float, m: float) -> None:
    """The E with its curved back, wide eaves and tongue, in the right half of the cell. x: how far its back reaches to the left."""
    h, top, low, cy = p.h, p.cap + p.ov, -p.ov, p.cap * 0.5
    xo, xi, tip, toe = x + (end - x) * 0.56, x + (end - x) * 0.60, (end - 6.0, top - 8.0), (end, 12.0)
    down, up = onward(0, (xo, top), tip), onward(0, (xo + 4, low), toe)
    contour(g, [
        (*tip, (None, down + 180)), (xo, top, 180, 1.02), (x, cy, -90, 1.02), (xo + 4, low, 0), (*toe, (up, None)),
        (toe[0] - 6.0, toe[1] + h * 0.96, (None, up + 180)), (xi + 4, low + h, 180, 1.01), (x + v, cy, 90, 1.01), (xi, top - h, 0), (tip[0] - 6.0, tip[1] - h * 0.96, (down, None)),
    ])
    g.polygon([(x + v * 0.45, m + h / 2), (end - 34.0, m + h / 2), (end - 46.0, m - h / 2), (x + v * 0.45, m - h / 2)])


def _capital_ae(p: UncialKit) -> GlyphCanvas:
    """The curved leg of the A leans on the curved back of the E."""
    g, pick, C, top, h = p.canvas(), p.pick, p.cap, p.cap + p.ov, p.h
    v, m, w = p.v * pick(0.88, 0.78), 381.5, p.tr * pick(0.96, 0.90)
    x, end, ax = pick(252.0, 244.0), p.W - pick(30.0, 24.0), pick(28.0, 22.0)
    knee, apex = (ax + pick(70.0, 68.0), 290.0), (pick(300.0, 296.0), top)
    heel = onward(-94, knee, (ax, 0.0)) + 180
    contour(g, [
        (ax, 0.0, (None, heel)), (*knee, 86), (*apex, (onward(86, knee, apex), None)), (x + (end - x) * 0.56, top), (x + (end - x) * 0.56, top - h * 0.6), (apex[0] + 60.0, top - h * 1.1),
        (apex[0] - 4, top - h * 1.9, (None, onward(86, (knee[0] + w, knee[1]), (apex[0] - 4, top - h * 1.9)) + 180)), (knee[0] + w, knee[1], -94), (ax + w, 0.0, (heel - 180, None)),
    ])
    p.trace(g, [(ax + 92, C * 0.310, 8, h * 0.90), (x + v * 0.5, C * 0.33, 3, h * 0.90)], square=1.0)
    _round_e(p, g, x, end, v, m)
    return g


def _capital_oe(p: UncialKit) -> GlyphCanvas:
    """An O that shares its right flank with the curved back of the E."""
    g, pick, C, top, low, h = p.canvas(), p.pick, p.cap, p.cap + p.ov, -p.ov, p.h
    v, m, cy = p.v * pick(0.86, 0.76), 381.5, C * 0.5
    left, end = pick(30.0, 24.0), p.W - pick(28.0, 22.0)
    x = p.c - v / 2 - 6
    xr, cx = x + v, (left + x + v) / 2
    contour(g, [(cx, top, 0, 1.02), (xr, cy, -90, 1.02), (cx, low, 180, 1.02), (left, cy, 90, 1.02)])
    contour(g, [(cx - 12, top - h, 0), (x, cy + 12, -90), (cx + 12, low + h, 180), (left + v, cy - 12, 90)], hole=True)
    _round_e(p, g, x, end, v, m)
    return g


def _capital_sharp_s(p: UncialKit) -> GlyphCanvas:
    """A stem that swings over into a roof; from the roof's end a stroke is cut back to the waist, where an open bowl hangs."""
    g, pick, C, h, top, low = p.canvas(), p.pick, p.cap, p.h, p.cap + p.ov, -p.ov
    v, r = p.v * pick(0.96, 0.88), p.r * pick(0.94, 0.86)
    x, corner, R = pick(78.0, 64.0), p.W - pick(66.0, 56.0), p.W - pick(46.0, 36.0)
    xs, y1 = x + v, 423.0 + h * 0.5  # the bar of the ß lies in the same row
    y0 = y1 - h
    d = Bar.between((corner - pick(36.0, 44.0), top - h * 0.5), (xs + pick(120.0, 122.0), (y0 + y1) / 2), p.v * pick(0.62, 0.58))
    xm, xn, ym = (d.left(y0) + R) / 2 - 6, (d.left(y0) + R - r) / 2 + 10, (y1 + low) / 2
    tip = (xs + pick(34.0, 24.0), low + pick(76.0, 80.0))
    lip = (tip[0] + h * 0.72, tip[1] + h * 0.50)
    contour(g, [
        (xs, 0.0), *p.wedge(x, xs, 0.0)[2:], (x, C - 190.0, 90, 1.02), (x + pick(180.0, 180.0), top, 0), (corner + 4, top), (corner - 6, top - h),
        (d.right(y1), y1), (d.right(y1) + 2, y1, (None, 0), 1.01), (R, ym, -90, 1.01), (xm, low, 180, 1.01), (*tip, (onward(180, (xm, low), tip), None)),
        (*lip, (None, onward(180, (xn, low + h), lip) - 180)), (xn, low + h, 0), (R - r, ym + 2, 90), (xn - 24, y0, (180, None)), (d.left(y0), y0),
        (d.left(top - h), top - h), (x + pick(188.0, 188.0), top - h, (None, 180)), (xs, C - 200.0, -90),
    ])
    return g


def _pound(p: UncialKit) -> GlyphCanvas:
    """The hook of the f, a papercut bar, and the foot of the L."""
    g, pick, C, h, top = p.canvas(), p.pick, p.cap, p.h, p.cap + p.ov
    x, w, end = pick(180.0, 162.0), p.v * pick(0.94, 0.88), p.W - pick(40.0, 32.0)
    xs, xh, tip = x + w, x + pick(184.0, 190.0), (pick(530.0, 540.0), C - 82.0)
    lip = (tip[0] - h * 0.66, tip[1] - h * 0.46)
    contour(g, [
        (x, C - 176, 90, 1.01), (xh, top, 0, 1.01), (*tip, (onward(0, (xh, top), tip), None)), (*lip, (None, onward(0, (xh + 2, top - h), lip) + 180)),
        (xh + 2, top - h, 180), (xs, C - 184, -90), (xs, h * 0.5), (x, h * 0.5),
    ])
    left, sole, toe = x - pick(122.0, 110.0), (xs + 60.0, 0.0), (end, 30.0)
    up = onward(0, sole, toe)
    contour(g, [
        (left, 0.0), (left - 10.0, h * 0.94), (xs, h), (sole[0], h, (None, 0)), (toe[0] - 14.0, toe[1] + h * 0.94, (up, None)), (*toe, (None, up + 180)), (*sole, (180, None)),
    ])
    p.trace(g, [(x - pick(112.0, 100.0), 308.0 + h * 0.36, 6, h * 0.94), (xs + pick(140.0, 126.0), 308.0 + h * 0.50, 1, h * 0.94)], square=1.0)
    return g
