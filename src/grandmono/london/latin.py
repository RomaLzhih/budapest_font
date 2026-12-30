"""London letters beyond the basic alphabet: æ œ Æ Œ, the capital sharp s, and the pound sign.

Two letters share one cell here, so their strokes are as thin as those of m, and the pillar in the
middle belongs to both of them.
"""

from __future__ import annotations

from dataclasses import replace

from grandmono.drawing import GlyphCanvas
from grandmono.edges import level_width
from grandmono.glyphs.latin_ext import upside_down
from grandmono.london.italic import Bastarda
from grandmono.london.kit import Lancet
from grandmono.metrics import StyleConfig
from grandmono.nodes import Bar, contour

THIN = 0.80, 0.68  # the pillars of æ and œ over those of the other letters, Regular and Bold


def build_latin(s: StyleConfig, glyphs: dict[str, GlyphCanvas]) -> dict[str, GlyphCanvas]:
    p = Lancet(s)
    joined = replace(s, v_stem=s.v_stem * p.pick(*THIN), h_stem=s.h_stem * p.pick(0.96, 0.90))
    small = _cursive(Bastarda(joined)) if s.is_italic else _upright(Lancet(joined))
    p.v, p.h = p.v * 1.04, p.h * 1.02  # as in the capitals
    p.r, p.bar = p.v * 1.02, p.h * 1.06
    capitals = {"AE": _capital_ae(p), "OE": _capital_oe(p), "uni1E9E": _capital_sharp_s(p), "sterling": _pound(p)}
    if s.is_italic:
        for g in capitals.values():
            g.scale(0.94, 1.0, s.cx, 0.0)
            g.shear(s.italic_angle, pivot_y=s.cap_height * 0.44)
    return capitals | small | {"questiondown": upside_down(glyphs["question"], s)}


# ---- æ œ ---------------------------------------------------------------


def _upright(p: Lancet) -> dict[str, GlyphCanvas]:
    v, h, c, xh, pick = p.v, p.h, p.c, p.xh, p.pick
    yt, yb, yh = xh + p.ov, -p.ov, h * 1.14
    left, xi, xr, right = pick(36.0, 30.0), c - v / 2, c + v / 2, p.W - pick(36.0, 30.0)
    roof = 92.0

    def narrow_e(g: GlyphCanvas) -> None:
        """The e on the right: its left flank is the pillar in the middle."""
        m, vr = (xi + right) / 2, v * 0.96
        under = lambda x: xh * 0.40 - p.bar * 0.5 + 0.257 * (x - xi)  # noqa: E731
        g.polygon([
            (right, under(right)), (right, yt - roof), (m, yt), (xi, yt - roof),
            (xi, yb + roof), (m + 8, yb), (right - 4, yb + roof * 0.86),
            (right - 4 - yh * 0.58, yb + roof * 0.86 + yh * 0.66),
            (m + 5, yb + yh), (xr, yb + roof + yh * 0.30),
            (xr, yt - roof - yh * 0.30), (m, yt - yh),
            (right - vr, yt - roof - yh * 0.30), (right - vr, under(right - vr)),
        ])
        x0 = xi + v * 0.35
        g.polygon([(x0, under(x0)), (right, under(right)), (right, under(right) + p.bar), (x0, under(x0) + p.bar)])

    G = {"ae": p.canvas(), "oe": p.canvas()}
    p.lancet_ring(G["oe"], left, xr, yb, yt, v, h, roof=roof)

    g, m = G["ae"], (left + xr) / 2 - 2
    g.polygon([
        (left + 12, yt - roof), (m, yt), (xr, yt - roof),
        (xr, yt - 200), (xi, yt - 200),
        (xi, yt - roof - yh * 0.30), (m - 3, yt - yh), (left + 12 + yh * 0.56, yt - roof - yh * 0.70),
    ])
    p.lancet_bowl(g, xi, left, yb + p.ov, xh * 0.592)
    for g in G.values():
        narrow_e(g)
    return G


def _cursive(b: Bastarda) -> dict[str, GlyphCanvas]:
    v, h, c, xh, up, pick = b.v, b.h, b.c, b.xh, b.up, b.pick
    yt, yb, yh, cy = xh + b.ov, -b.ov, h * 1.12, xh * 0.50
    left, xi, xr, right = pick(40.0, 32.0), c - v / 2, c + v / 2, b.W - pick(44.0, 36.0)

    def narrow_e(g: GlyphCanvas) -> None:
        m, vr = (xi + right) / 2, v * 0.94
        under = lambda x: xh * 0.37 - b.bar * 0.48 + 0.34 * (x - xi)  # noqa: E731
        top, low = (m + 16, yt), (m - 6, yb)
        one = [(right, under(right), 90), (right, cy + 78, 90), (*top, 200), (xi, cy + 10, -90), (*low, -14), (right, 92, 46)]
        two = [(right - vr, under(right - vr), 90), (right - vr, cy + 74, 90), (top[0] - 5, yt - yh, 204), (xi + b.r, cy + 10, -90), (low[0] + 5, yb + yh, -16), (right - up * 0.56, 92 + up * 0.68, 46)]
        b.band(g, one, two, square=0.96)
        x0, x1 = xi + v * 0.4, right - v * 0.45
        g.polygon([(x0, under(x0)), (x1, under(x1)), (x1, under(x1) + b.bar * 0.96), (x0, under(x0) + b.bar * 0.96)])

    G = {"ae": b.canvas(), "oe": b.canvas()}
    b.almond(G["oe"], left, xr, yb, yt, tilt=16.0)

    # the a, two stories high as in the upright: a broken arm that comes down as the stem, and a small almond
    g, w, k = G["ae"], xi - left, 0.96
    m, tip = left + (xr - left) * 0.52, (left + 14.0, yt - pick(100.0, 104.0))
    contour(g, [
        (*tip, (None, 47), k), (m, yt, (27, -26), k), (xr, yt - pick(134.0, 138.0), -90, k), (xr, cy), (xi, cy),
        (xi, yt - pick(148.0, 152.0), (None, 90), k), (m - 5, yt - yh, (152, 208), k), (tip[0] + up * 0.60, tip[1] - up * 0.62, (227, None)),
    ])
    hang, mt, mb, rise = xh * 0.592 + b.ov, left + w * 0.62, left + w * 0.44, pick(92.0, 88.0)
    contour(g, [
        (xi + v * 0.5, hang - 88, (None, 129), k), (mt, hang, (160, 206), k), (left, hang * 0.45, -90, k), (mb, yb, (-26, 26), k), (xi + v * 0.5, yb + rise + 24, (46, None)),
    ])
    contour(g, [
        (xi, hang - 66 - yh * 1.10, (None, 120), k), (mt - 4, hang - yh, (156, 210), k), (left + b.r, hang * 0.45, -90, k), (mb + 6, yb + yh, (-32, 30), k), (xi, yb + rise - 10 + up * 1.26, (43, None)),
    ], hole=True)
    for g in G.values():
        narrow_e(g)
        g.shear(b.s.italic_angle, pivot_y=xh * 0.48)
    return G


# ---- capitals ----------------------------------------------------------


def _arms(p: Lancet, g: GlyphCanvas, x: float, b: float) -> None:
    """The three arms of an E that start at x."""
    end, m, keep = p.W - p.pick(46.0, 38.0), p.cap * 0.535, p.bar
    p.bar = b
    p.arm(g, x, end, p.cap, -1, right=(14.0, b * 1.1, 28.0, 50.0))
    p.spear(g, x, end - p.pick(34.0, 30.0), m)
    p.arm(g, x, end + 4, 0.0, 1, right=(14.0, b * 1.1, 28.0, 50.0))
    p.bar = keep


def _capital_ae(p: Lancet) -> GlyphCanvas:
    """The thin leg of the A with its rising bar, and an E whose pillar is the other leg."""
    g, pick, C = p.canvas(), p.pick, p.cap
    v, b = p.v * pick(0.88, 0.76), p.bar * pick(0.98, 0.90)
    x, left = pick(282.0, 274.0), pick(28.0, 24.0)
    w = level_width((left, 0.0), (x, C), p.tr * pick(0.94, 0.86))
    leg = Bar(left, left + w, (x - 8.0 - left) / C)  # the apex hides the head of the pillar
    g.polygon([(leg.left(C), C), (leg.right(C), C), (leg.right(0.0), 0.0), (leg.left(0.0), 0.0)])
    p.pillar(g, x, x + v, 0.0, C, head_spur="flat", foot_spur="left", spur_scale=pick(0.90, 0.80))
    _arms(p, g, x + v / 2, b)
    y, x0, x1 = C * 0.225, leg.left(C * 0.225) + w / 2, x + v / 2
    g.polygon([(x0, y), (x1, y + (x1 - x0) * 0.36), (x1, y + (x1 - x0) * 0.36 - b), (x0, y - b)])
    return g


def _capital_oe(p: Lancet) -> GlyphCanvas:
    """The left half of a lancet whose roof and floor end in the arms of an E."""
    g, pick, C = p.canvas(), p.pick, p.cap
    v, b = p.v * pick(0.90, 0.78), p.bar * pick(0.98, 0.90)
    left, x, roof, yh = pick(34.0, 28.0), pick(306.0, 300.0), 132.0, b * 1.08
    xm, r = x + v / 2, v * 1.02
    g.polygon([
        (xm, C), (left, C - roof), (left, roof), (xm, 0.0),
        (xm, yh), (left + r, roof + yh * 0.40), (left + r, C - roof - yh * 0.40), (xm, C - yh),
    ])
    g.rect(x, b / 2, x + v, C - b / 2)
    _arms(p, g, xm, b)
    return g


def _capital_sharp_s(p: Lancet) -> GlyphCanvas:
    """The pillar and the hood of ß; the roof ends in a corner, breaks back to the waist, and a lancet hangs below."""
    g, pick, C, low = p.canvas(), p.pick, p.cap, -p.ov
    v, h, b = p.v * pick(0.98, 0.88), p.h, p.bar
    xl, corner, R = pick(76.0, 62.0), p.W - pick(66.0, 56.0), p.W - pick(44.0, 36.0)
    xs, r, yh, yw = xl + v, v * 1.02, h * 1.12, C * 0.590
    wd = level_width((corner, C - b), (xs + 90, yw), p.tl * pick(0.90, 0.80))
    d = Bar.from_ends((corner - wd / 2, C - b / 2), (xs + pick(66.0, 56.0) + wd / 2, yw - b), wd)
    m = (d.left(yw) + R) / 2
    p.pillar(g, xl, xs, 0.0, C - 116, head_spur="flat", foot_spur="left")
    g.polygon([
        (xl, C - 144), (xl, C - 112), (xl + 164, C), (corner, C), (corner, C - b / 2), (d.right(yw), yw),
        (R, yw - 92), (R, 106), (m + 8, low), (xs + 62, 58),
        (xs + 62 + yh * 0.45, 58 + yh * 0.80), (m + 4, low + yh), (R - r, 106 + yh * 0.30), (R - r, yw - 92 - yh * 0.25),
        (min(d.right(yw) - 6, R - r - 18), yw - b), (d.left(yw - b), yw - b), (d.left(C - b), C - b),
        (xl + 172, C - b), (xs, C - 112 - yh * 0.36), (xs, C - 144),
    ])
    return g


def _pound(p: Lancet) -> GlyphCanvas:
    """The hook and the slanting bar of the f on a level foot."""
    g, pick, C, b = p.canvas(), p.pick, p.cap, p.bar
    x, w, yh, top, end = pick(178.0, 162.0), p.v * pick(0.96, 0.92), p.h * 1.14, C + p.ov, p.W - pick(58.0, 48.0)
    xs, tip = x + w, p.W - pick(66.0, 56.0)
    g.polygon([
        (x, b / 2), (x, top - 112), (x + 160, top), (tip, top - 100),
        (tip - yh * 0.52, top - 100 - yh * 0.80), (x + 158, top - yh), (xs, top - 112 - yh * 0.44), (xs, b / 2),
    ])
    p.arm(g, x + w / 2, end, 0.0, 1, right=(14.0, b * 1.1, 30.0, 54.0))
    g.polygon([(x - pick(108.0, 94.0), 0.0), (xs, 0.0), (xs, b * 1.24), (x, b * 1.24), (x - pick(108.0, 94.0), b)])
    y, x0, x1 = C * 0.490, x - pick(108.0, 94.0), xs + pick(140.0, 122.0)
    g.polygon([(x0, y - b), (x1, y - b * 0.6), (x1, y + b * 0.4), (x0, y)])
    return g
