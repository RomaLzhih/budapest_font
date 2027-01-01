"""Paris letters beyond the basic alphabet: æ œ Æ Œ, the capital sharp s, and the pound sign.

Two letters share one cell here, so their heavy strokes are as slender as those of m, and the one in
the middle belongs to both of them. The hairlines stay as thick as everywhere else.
"""

from __future__ import annotations

from dataclasses import replace

from grandmono.drawing import GlyphCanvas
from grandmono.glyphs.cursive import slanted
from grandmono.glyphs.latin_ext import upside_down
from grandmono.metrics import StyleConfig
from grandmono.nodes import Bar, backwards, contour
from grandmono.paris.italic import NARROW, SWING, Copperplate
from grandmono.paris.kit import OVAL, Atelier, into_pearl
from grandmono.paris.lowercase import slant, train

THIN = 0.76, 0.66  # the heavy strokes of æ and œ over those of the other letters, Regular and Bold


def build_latin(s: StyleConfig, glyphs: dict[str, GlyphCanvas]) -> dict[str, GlyphCanvas]:
    joined = replace(s, v_stem=s.v_stem * THIN[s.is_bold])
    if s.is_italic:
        small, capitals = _cursive(Copperplate(joined)), _capitals(Atelier(replace(s, v_stem=s.v_stem / NARROW)))
        for g in capitals.values():
            g.scale(NARROW, 1.0, s.cx, 0.0)
        slanted(capitals, s, s.cap_height, 2.0)
    else:
        small, capitals = _upright(Atelier(joined)), _capitals(Atelier(s))
    return capitals | small | {"questiondown": upside_down(glyphs["question"], s)}


# ---- æ œ ---------------------------------------------------------------


def _high_a(p: Atelier, g: GlyphCanvas, left: float, xi: float, xr: float, cy: float, t: float) -> None:
    """The a of æ, two stories high in the italic too: an arm that hangs from its pearl, the upright in the middle, and a bowl.

    cy: where the flank of the e is widest, and the upright ends in it; t: thickness of the hairline that rises from the foot of the bowl; the slant takes a part of it away.
    """
    h, xh, pick, yt = p.h, p.xh, p.pick, p.xh + p.ov
    m, pr = (left + xr) / 2, p.R * pick(0.74, 0.70)
    px, py = left + 16 + pr, yt - 78
    po, pi = p.pearl_join(px, py, pr, 138.0, 48.0)
    contour(g, [
        (*po[:2], (None, po[2]), 1.04), (m, yt, 0, 1.04), (xr, xh - 124, -90), (xr, cy), (xi, cy),
        (xi, xh - 130, (None, 90), 1.04), (m - 4, yt - h, 180, 1.04), (*pi[:2], (pi[2] + 180, None)),
    ])
    p.bead(g, px, py, pr)
    # the bowl of the a, with more ink in the hairline at its foot, which would run out too thin in so small a bowl
    r, yb, y1, rx, h = p.r, -p.ov, xh * 0.56, xi + p.r * 0.55, h * 1.18
    xo, xn, m = xi + (left - xi) * 0.54, xi + (left + r - xi) * 0.50, y1 * 0.53
    p.band(
        g,
        [(rx, y1 - 92, 132), (xo, y1 + p.ov, 180), (left, m, -90), (xo, yb, 0), (rx, 92, 48)],
        [(rx, y1 - 92 - h * 1.14, 126), (xn, y1 + p.ov - h, 180), (left + r, m, -90), (xn + 5.0, yb + h * 0.6 + t * 0.44, 4), (rx, 92 + t * 1.14, 54)],
        square=1.04,
    )


def _upright(p: Atelier) -> dict[str, GlyphCanvas]:
    h, r, c, xh, pick, ov = p.h, p.r, p.c, p.xh, p.pick, p.ov
    yt, yb, cy = xh + ov, -ov, xh * 0.53
    left, xi, xr, right = pick(40.0, 32.0), c - r / 2, c + r / 2, p.W - pick(40.0, 32.0)

    def narrow_e(g: GlyphCanvas) -> None:
        """The e on the right: its heavy flank is the stroke in the middle."""
        m, rr, y, t = (xi + right) / 2, r * 0.96, xh * 0.55 - 6, h * 1.02
        p.band(
            g,
            [(right, y, 90), (right, cy + 36, 90), (m, yt, 180), (xi, cy, -90), (m + 8, yb, 0), (right - 2, yb + 78, 50)],
            [(right - rr, y, 90), (right - rr, cy + 32, 90), (m, yt - h, 180), (xr, cy, -90), (m + 10, yb + h, 0), (right - 2 - h * 0.7, yb + 108, 56)],
            square=1.04,
        )
        x0, x1, end = xi + r * 0.35, right - rr * 0.35, xh * 0.55 - h * 0.72
        contour(g, [
            (x0, y - t / 2, (196, None)), (x0, y + t / 2, (None, 16)), (m, y + t / 2 + 15, 0), (x1, y + t / 2, (-16, None)),
            (right, y), (right, end, (None, 171)), (m, y - t / 2 + 12, 180),
        ])

    G = {"ae": p.canvas(), "oe": p.canvas()}
    p.blossom_ring(G["oe"], left, xr, yb, yt, r, h)
    _high_a(p, G["ae"], left, xi, xr, cy, h * 1.18)
    for g in G.values():
        narrow_e(g)
    return G


def _cursive(p: Copperplate) -> dict[str, GlyphCanvas]:
    h, r, c, xh, pick, top, low = p.h, p.r, p.c, p.xh, p.pick, p.top, p.low
    left, xi, xr, right = pick(46.0, 36.0), c - r / 2 - 4, c + r / 2 - 4, pick(546.0, 556.0)
    m = xh / 2

    def narrow_e(g: GlyphCanvas) -> None:
        """The loop of e: a hairline that leaves the flank low down, swings over and comes back as the flank."""
        xc, xe, rr, y = (xi + right) / 2, right - pick(14.0, 12.0), r * pick(0.84, 0.80), p.at(196.0, 192.0)
        tail = train(p, xc + 8, xc + 22, right + 12, pick(132.0, 134.0))
        contour(g, [(xr - 3, y, (None, 6), (0.66, 0.52)), (xe, p.at(376.0, 374.0), 90, OVAL), (xc + 4, top, 180, OVAL), (xi, m - 6, -90, OVAL), *tail, (xr - 3, y, (90, None))])
        contour(g, [(xr, y + h, (None, 90)), (xr, m + 34, 90, OVAL), (xc + 7, top - h, 0, OVAL), (xe - rr, p.at(388.0, 386.0), -90, (0.56, 0.62)), (xr, y + h, (186, None))], True)

    G = {"ae": p.canvas(), "oe": p.canvas()}
    p.ring(G["oe"], left, xr - 4, low, top)
    _high_a(p, G["ae"], left, xi, xr, m - 6, h * pick(1.62, 1.56))
    for g in G.values():
        narrow_e(g)
        g.shear(p.s.italic_angle, pivot_y=xh / 2)
    return G


# ---- capitals ----------------------------------------------------------


def _capitals(p: Atelier) -> dict[str, GlyphCanvas]:
    p.v, p.h = p.v * 1.04, p.h * 1.02  # as in the other capitals
    p.r, p.bar = p.v * 1.04, p.h * 1.04
    return {"AE": _capital_ae(p), "OE": _capital_oe(p), "uni1E9E": _capital_sharp_s(p), "sterling": _pound(p)}


def _sill(p: Atelier, g: GlyphCanvas, x: float, end: float, t: float, arch: float, r: float) -> None:
    """The arched foot of an E that stands level on the line; its pearl touches the line too."""
    px = end - r * 0.55
    contour(g, [(x, 0.0), (x, t, (None, 13)), ((x + end) / 2, t + arch, 0), (px, t * 0.92, (-10, None)), (px, 0.0)])
    p.bead(g, px, r, r)


def _capital_ae(p: Atelier) -> GlyphCanvas:
    """The curved leg of the A with its planted foot, and an E under one canopy with it."""
    g, pick, C, ov, h = p.canvas(), p.pick, p.cap, p.ov, p.h
    v, t = p.v * pick(0.84, 0.74), p.h * 1.04
    x, left, end = pick(284.0, 276.0), pick(40.0, 34.0), p.W - pick(48.0, 42.0)
    small, fine = p.R * pick(0.76, 0.68), p.tr * pick(0.80, 0.78)
    crown, hip, out = (x + 8, C - h * 0.5), (x - 101, C * 0.48), (left, 0.0)
    (x0, y0, a0, k0), (x1, y1, a1) = p.hair(crown, hip, -104, -109, OVAL, t0=fine, t1=fine)
    inner = backwards([(x0, y0, a0, k0), (x1, y1, a1)])
    contour(g, [
        (*crown, (None, -104), OVAL), (*hip, -109, OVAL), (*out, (-117, None)), (left + p.tr * 1.08, 0.0, (None, 63), OVAL),
        (*inner[0][:2], 71, inner[0][3]), inner[1],
    ])
    g.rect(left - pick(14.0, 12.0), 0.0, left + p.tr + pick(50.0, 46.0), h * 0.96)
    p.corset_stem(g, x, x + v, 0.0, C - h * 0.5, bot_l=pick(46.0, 40.0))
    p.arched_bar(g, x - pick(26.0, 22.0), end, C + ov - 26.0 - t / 2, arch=26.0, t=t, right=(end - pick(24.0, 28.0), C - 67, small))
    p.arched_bar(g, x + v * 0.5, end - pick(48.0, 44.0), C * 0.585, arch=14.0, t=h)
    _sill(p, g, x + v * 0.5, end, t, 14.0, small)
    y = C * 0.27
    at = lambda y: hip[0] + (out[0] - hip[0]) * (1 - y / hip[1])  # noqa: E731
    p.arched_bar(g, at(y) + fine * 0.5, x + v * 0.5, y, arch=15.0, t=h * 1.02)
    return g


def _capital_oe(p: Atelier) -> GlyphCanvas:
    """The left half of a blossom, whose crest sweeps on over the arms of an E."""
    g, pick, C, ov, h = p.canvas(), p.pick, p.cap, p.ov, p.h
    v, r, t = p.v * pick(0.84, 0.74), p.r * pick(0.94, 0.82), p.h * 1.04
    left, x, end, cy = pick(38.0, 30.0), pick(306.0, 300.0), p.W - pick(48.0, 42.0), C * 0.53
    small, xm, xo = p.R * pick(0.76, 0.68), x + v / 2, left + pick(214.0, 210.0)
    contour(g, [
        (xm, C + ov), (xo, C + ov, (None, 180), 1.04), (left, cy, -90, 1.04), (xo, 0.0, (0, None)), (xm, 0.0),
        (xm, t), (xo, h, (None, 180), 1.02), (left + r, C * 0.515, 90, 1.02), (xo, C + ov - h, (0, None)), (xm, C + ov - t),
    ])
    p.corset_stem(g, x, x + v, h * 0.5, C)
    # the right half of a canopy
    hi, pearl = C + ov - 28.0, (end - pick(24.0, 28.0), C - 67, small)
    run = into_pearl((xm, C + ov, 0), (end, hi, -18.0), pearl)
    p.bead(g, *pearl)
    contour(g, [(xm, C + ov, (None, 0)), *run, (end, hi - t, (None, 162)), (xm, C + ov - t, (180, None))])
    p.arched_bar(g, xm, end - pick(48.0, 44.0), C * 0.585, arch=14.0, t=h)
    _sill(p, g, xm, end, t, 14.0, small)
    return g


def _capital_sharp_s(p: Atelier) -> GlyphCanvas:
    """A corset stem that swings over into a roof; the roof breaks back to the waist, and a blossom hangs below, with a pearl."""
    g, pick, C, h, top, low = p.canvas(), p.pick, p.cap, p.h, p.cap + p.ov, -p.ov
    v, r = p.v * pick(0.96, 0.86), p.r * pick(0.92, 0.82)
    x, corner, R = pick(82.0, 68.0), p.W - pick(72.0, 60.0), p.W - pick(46.0, 36.0)
    xs, yw, rp = x + v, C * 0.580, p.R * pick(0.80, 0.70)
    st = p.corset(x, xs, C * 0.42)
    d = Bar.between((corner - pick(40.0, 48.0), C - 34.0), (xs + pick(118.0, 118.0), yw), v * pick(0.60, 0.58))
    xm = (d.left(yw) + R) / 2 - 8
    xn = (d.left(yw) + R - r) / 2 + 4  # the middle of the counter
    pearl = p.hang("bl", xs + pick(28.0, 20.0) + rp, low + rp + pick(34.0, 34.0), (xm, low), (xn, low + h), rp)
    y1, y0 = yw + h / 2, yw - h / 2
    contour(g, [
        *st.foot(0.0, p.flare), *st.up(1.0), (x, C - 196, 90, 1.03), (x + 184, top, 0), (corner, top - 16.0, (-14, None)), (corner, top - 16.0 - h * 1.1),
        (d.right(y1), y1), (d.right(y1) + 4, y1, (None, 0), 1.03), (R, (yw + low) / 2 + 6, -90, OVAL), (xm, low, 180, OVAL), *pearl,
        (xn, low + h, 0, OVAL), (R - r, (yw + low) / 2 + 4, 90, 1.02), (xn - 24, y0, (180, None)), (d.left(y0), y0),
        (d.left(top - h - 8), top - h - 8, (None, 176)), (x + 192, top - h, 180, 1.03), (xs, C - 204, -90), *st.down(1.0),
    ])
    return g


def _pound(p: Atelier) -> GlyphCanvas:
    """The stem and the pearl of the f on an arched foot."""
    g, pick, C, h, top = p.canvas(), p.pick, p.cap, p.h, p.cap + p.ov
    x, w, end, t = pick(182.0, 164.0), p.v * pick(0.94, 0.88), p.W - pick(54.0, 46.0), p.h * 1.06
    xs, pr = x + w, p.R * pick(0.88, 0.80)
    px, py = p.W - pick(74.0, 64.0) - pr, top - 86
    po, pi = p.pearl_join(px, py, pr, 42.0, -48.0)
    st = p.corset(x, xs, C * 0.44)
    contour(g, [
        *st.up(1.0), (x, top - 190, 90, 1.04), (x + 176, top, 0, 1.04), (*po[:2], (po[2], None)),
        (*pi[:2], (None, pi[2] + 180), 1.04), (x + 180, top - h, 180, 1.04), (xs, top - 198, -90, 1.0), *st.down(1.04), *st.foot(h * 0.5),
    ])
    p.bead(g, px, py, pr)
    _sill(p, g, x - pick(118.0, 104.0), end, t, 20.0, p.R * pick(0.72, 0.64))
    p.arched_bar(g, x - pick(108.0, 96.0), xs + pick(140.0, 124.0), C * 0.455, arch=20.0, t=h * 1.04)
    return g
