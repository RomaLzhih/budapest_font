"""Milan letters beyond the basic alphabet: æ œ Æ Œ, the capital sharp s, and the pound sign.

Two letters share one cell here, so their heavy strokes are as slender as those of m, and the one in
the middle belongs to both of them. The hairlines stay as thick as everywhere else.
"""

from __future__ import annotations

from dataclasses import replace

from grandmono.clipping import level_crossings
from grandmono.drawing import GlyphCanvas
from grandmono.glyphs.latin_ext import upside_down
from grandmono.metrics import StyleConfig
from grandmono.milan.italic import Cancellaresca, _narrowed
from grandmono.milan.kit import Scala, _angle
from grandmono.nodes import contour

THIN = 0.80, 0.70  # the heavy strokes of æ and œ over those of the other letters, Regular and Bold


def build_latin(s: StyleConfig, glyphs: dict[str, GlyphCanvas]) -> dict[str, GlyphCanvas]:
    joined = replace(s, v_stem=s.v_stem * THIN[s.is_bold])
    if s.is_italic:
        small, capitals = _cursive(Cancellaresca(joined)), _narrowed(_capitals, s)
    else:
        small, capitals = _upright(Scala(joined)), _capitals(s)
    return capitals | small | {"questiondown": upside_down(glyphs["question"], s)}


# ---- æ œ ---------------------------------------------------------------


def _high_a(p: Scala, g: GlyphCanvas, left: float, xi: float, xr: float, h: float, t: float) -> None:
    """The a of æ, two stories high in the italic too: an arm that ends razor thin, the upright in the middle, and a bowl.

    h: thickness of its level hairlines; t: of the one that rises back into the upright, which the slant makes thinner.
    """
    r, xh, ov = p.r, p.xh, p.ov
    yt, yb, cy = xh + ov, -ov, xh * 0.50
    m, tip = (left + xr) / 2 + 4, (left + 16.0, yt - 68.0)
    contour(g, [
        (*tip, (None, 52), 1.03), (m, yt, 0, 1.03), (xr, xh - 112, -90), (xr, cy), (xi, cy),
        (xi, xh - 120, (None, 90), 1.03), (m - 4, yt - h, 180, 1.03), (tip[0] + h * 0.80, tip[1] - h * 0.60, (228, None)),
    ])
    top, xb = xh * 0.545, left + (xi - left) * 0.52
    p.band(
        g,
        [(xi + r * 0.5, top - 34, 152), (xb + 4, top + ov, 180), (left, top * 0.48, -90), (xb, yb, 0), (xi + r * 0.8, 88, 58)],
        [(xi + r * 0.5, top - 34 - h * 1.10, 150), (xb + 14, top + ov - h, 180), (left + r, top * 0.49, -90), (xb + 14, yb + h, 0), (xi + r * 0.8 - t * 0.5, 88 + t * 0.86, 60)],
        square=1.03,
    )


def _upright(p: Scala) -> dict[str, GlyphCanvas]:
    h, r, c, xh, pick, ov = p.h, p.r, p.c, p.xh, p.pick, p.ov
    yt, yb, cy, bar = xh + ov, -ov, xh * 0.50, xh * 0.51
    left, xi, xr, right = pick(42.0, 34.0), c - r / 2, c + r / 2, p.W - pick(42.0, 34.0)

    def narrow_e(g: GlyphCanvas) -> None:
        """The e on the right: its heavy flank is the stroke in the middle."""
        m = (xi + right) / 2
        p.band(
            g,
            [(right, bar, 90), (right, cy + 40, 90), (m + 3, yt, 180), (xi, cy - 4, -90), (m + 8, yb, 0), (right - 2, yb + 92, 52)],
            [(right - r, bar, 90), (right - r, cy + 36, 90), (m, yt - h, 180), (xr, cy + 4, -90), (m + 10, yb + h, 0), (right - 2 - h * 0.74, yb + 114, 57)],
            square=1.03,
        )
        p.wave_bar(g, xi + r * 0.35, right, bar, amp=9.0)

    G = {"ae": p.canvas(), "oe": p.canvas()}
    g, cx = G["oe"], (left + xr) / 2
    contour(g, [(cx + 8, yt, 0, 1.03), (xr, cy + 8, -90, 1.03), (cx - 8, yb, 180, 1.03), (left, cy - 8, 90, 1.03)])
    contour(g, [(cx + 4, yt - h, 0), (xi, cy - 4, -90), (cx - 4, yb + h, 180), (left + r, cy + 4, 90)], hole=True)
    _high_a(p, G["ae"], left, xi, xr, h, h)
    for g in G.values():
        narrow_e(g)
    return G


def _cursive(p: Cancellaresca) -> dict[str, GlyphCanvas]:
    h, up, r, c, xh, pick, ov = p.h, p.up, p.r, p.c, p.xh, p.pick, p.ov
    yt, yb, cy, bar = xh + ov, -ov, xh * 0.50, xh * 0.51
    left, xi, xr, right = pick(48.0, 38.0), c - r / 2 - 6, c + r / 2 - 6, pick(550.0, 560.0)
    he = max(h, up) * 1.16

    def narrow_e(g: GlyphCanvas) -> None:
        m, rr = (xi + right) / 2, r * 0.90
        p.band(
            g,
            [(right, bar, 90), (right, cy + 48, 90), (m + 6, yt, 180), (xi, cy - 6, -90), (m + 2, yb, 0), (right - 2, yb + 86, 48)],
            [(right - rr, bar, 90), (right - rr, cy + 44, 90), (m + 5, yt - he, 180), (xr, cy + 4, -90), (m + 6, yb + he, 0), (right - 2 - up * 0.66, yb + 110, 52)],
            square=1.03,
        )
        p.wave_bar(g, xi + r * 0.36, right, bar, amp=9.0, t=he)

    G = {"ae": p.canvas(), "oe": p.canvas()}
    g, cx = G["oe"], (left + xr) / 2
    contour(g, [(cx + 8, yt, 0, 1.03), (xr, cy + 8, -90, 1.03), (cx - 8, yb, 180, 1.03), (left, cy - 8, 90, 1.03)])
    contour(g, [(cx + 4, yt - h, 0), (xi, cy - 4, -90), (cx - 4, yb + h, 180), (left + r, cy + 4, 90)], hole=True)
    _high_a(p, G["ae"], left, xi, xr, he, up * 1.24)
    for g in G.values():
        narrow_e(g)
        g.shear(p.s.italic_angle, xh * 0.5)
    return G


# ---- capitals ----------------------------------------------------------


def _capitals(s: StyleConfig) -> dict[str, GlyphCanvas]:
    p = Scala(s)
    p.v, p.h = p.v * 1.04, p.h * 1.02  # as in the other capitals
    p.r, p.bar = p.v * 1.04, p.h * 1.04
    return {"AE": _capital_ae(p), "OE": _capital_oe(p), "uni1E9E": _capital_sharp_s(p), "sterling": _pound(p)}


def _base(p: Scala, xr: float, xe: float) -> list[tuple]:
    """The silk foot of an E whose arms are short: it leaves the stem in one sweep."""
    first, *rest = p.silk_base(xr, xe, 12.0)
    return [(first[0], p.bar + (rest[0][0] - xr) * 0.08, first[2]), *rest]


def _capital_ae(p: Scala) -> GlyphCanvas:
    """The sweeping leg of the A, and an E whose silk head runs on from where the leg begins."""
    g, pick, C, top, h = p.canvas(), p.pick, p.cap, p.cap + p.ov, p.h
    v, fine = p.v * pick(0.90, 0.80), p.tr * pick(0.94, 0.90)
    x, end, foot, hip = pick(286.0, 278.0), p.W - pick(40.0, 34.0), pick(34.0, 28.0), C * 0.42
    xh = foot + pick(104.0, 102.0)
    p.band(
        g,
        [(x - 2, top - h * 0.5, -108), (xh, hip, -112), (foot, 0.0, -140)],
        [(x + fine * 0.9, top - h * 1.7, -107), (xh + fine * 1.10, hip, -112), (foot + fine * 1.60, 0.0, -136)],
        square=1.02,
    )
    ya = C * 0.293
    xa = sum(level_crossings(g, ya)) / 2
    p.wave_bar(g, xa, x + v * 0.5, ya, amp=9.0)
    contour(g, [*p.silk_head(x, x + v, end - 4, C, pick(46.0, 40.0), 13.0), *_base(p, x + v, end), *p.foot(x, 0.0, pick(42.0, 40.0))])
    p.wave_bar(g, x + v * 0.5, end - pick(46.0, 42.0), C * 0.56, amp=9.0)
    return g


def _capital_oe(p: Scala) -> GlyphCanvas:
    """The left half of an O, whose crest runs on as the silk arms of an E."""
    g, pick, C, top, h, t = p.canvas(), p.pick, p.cap, p.cap + p.ov, p.h, p.bar
    v, r, cy = p.v * pick(0.90, 0.80), p.r * pick(0.96, 0.86), C * 0.5
    left, x, end = pick(38.0, 30.0), pick(306.0, 300.0), p.W - pick(40.0, 34.0)
    xo, xe, amp = left + pick(208.0, 206.0), end - 4, 13.0
    arm = p.silk_head(x, x + v, xe, C, 30.0, amp)  # without its wing, instead of which the crest of the O comes in
    dip = next(i for i, n in enumerate(arm) if n[0] > x + v * 0.5 and n[2:] == (0,))
    contour(g, [
        (xo + 12, top, 0), *arm[dip:], *_base(p, x + v, end), (xo - 12, 0.0, 180, 1.03), (left, cy - 12, 90, 1.03),
    ])
    contour(g, [(x, top - h), (xo + 6, top - h, 180, 1.01), (left + r, cy + 6, -90, 1.01), (xo - 6, t, 0), (x, t)], hole=True)
    p.wave_bar(g, x + v * 0.5, end - pick(46.0, 42.0), C * 0.56, amp=9.0)
    return g


def _capital_sharp_s(p: Scala) -> GlyphCanvas:
    """A stem that swings over into a silk ribbon; from its lifted end a stroke runs back to the waist, where an open bowl hangs."""
    g, pick, C, h, top, low = p.canvas(), p.pick, p.cap, p.h, p.cap + p.ov, -p.ov
    v, r = p.v * pick(0.98, 0.90), p.r * pick(0.96, 0.88)
    x, corner, R = pick(84.0, 70.0), p.W - pick(76.0, 64.0), p.W - pick(50.0, 40.0)
    xs, yw, t = x + v, C * 0.575, p.bar
    xd, dip = x + pick(262.0, 262.0), top - 12.0
    a = _angle(6.0, corner - xd)
    y1, y0 = yw + h / 2, yw - h / 2
    d = p.strip((corner, top - t), (xs + pick(92.0, 88.0), y0), p.tl * pick(0.70, 0.66))
    xm, xn = (d.left(yw) + R) / 2 - 8, (d.left(yw) + R - r) / 2 + 6
    lip = (xs + pick(34.0, 26.0), low + 96.0)
    contour(g, [
        *p.foot(x, 0.0, p.plume * 0.56), (x, C - 184, 90, 1.03), (x + pick(158.0, 158.0), top, 0), (xd, dip, 0), (corner, top, (a, None)), (corner, top - t),
        (d.right(y1), y1), (d.right(y1) + 4, y1, (None, 0), 1.03), (R, (yw + low) / 2 + 6, -90, 1.03), (xm, low, 180, 1.03), (*lip, (132, None)),
        (lip[0] + h * 0.80, lip[1] + h * 0.62, (None, -45), 1.03), (xn, low + h, 0, 1.03), (R - r, (yw + low) / 2 + 2, 90, 1.03), (xn - 20, y0, (180, None)), (d.left(y0), y0),
        (d.left(dip - t), dip - t, (None, 180)), (x + pick(170.0, 170.0), top - h, 180, 1.03), (xs, C - 192, -90), (xs, 0.0),
    ])
    return g


def _pound(p: Scala) -> GlyphCanvas:
    """The hook of the f, a silk bar, and the wave of the 2 for a foot."""
    g, pick, C, h, top = p.canvas(), p.pick, p.cap, p.h, p.cap + p.ov
    x, w, end = pick(196.0, 178.0), p.v * pick(0.96, 0.90), p.W - pick(46.0, 38.0)
    xs, tip = x + w, (pick(520.0, 532.0), C - 84.0)
    contour(g, [
        (x, C - 180, 90, 1.03), (x + pick(178.0, 184.0), top, 0, 1.03), (*tip, (-48, None)),
        (tip[0] - h * 0.76, tip[1] - h * 0.62, (None, 136), 1.03), (x + pick(180.0, 186.0), top - h, 180, 1.03), (xs, C - 188, -90), (xs, h * 0.5), (x, h * 0.5),
    ])
    p.wave_bar(g, x - pick(130.0, 118.0), end, p.wave_base(16.0), amp=16.0)
    p.wave_bar(g, x - pick(116.0, 106.0), xs + pick(146.0, 134.0), C * 0.445, amp=14.0)
    return g
