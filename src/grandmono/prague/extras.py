"""Prague glyphs outside the basic alphabet, and the box-drawing bleed."""

from __future__ import annotations

from grandmono.drawing import GlyphCanvas, _transform_contour
from grandmono.edges import Cap, root
from grandmono.metrics import StyleConfig
from grandmono.prague.kit import OVAL, Chisel

BOX_BLEED = 20.0   # design units a box-drawing glyph reaches past its cell


def germandbls(s: StyleConfig) -> GlyphCanvas:
    """The sharp s: a long s with the hook of the f, and two bowls that meet the stem at its waist."""
    p = Chisel(s)
    g, v, h, pick = p.canvas(), p.v * p.pick(0.98, 0.92), p.h, p.pick
    x, xs, (d, lift) = p.S - 4, p.S - 4 + p.v, p.lean
    top, waist, low, j = p.asc + 8, 446.0, -p.ov, p.join * 0.62  # both bowls leave the stem at the waist, 2 j thick
    r1, r2 = p.OR - pick(48.0, 40.0), p.OR - 4
    # stem, hook and upper bowl are one stroke
    c1, m1 = x + (r1 - x) * 0.53, (top + waist) / 2
    joint = [(xs, waist - j, 188), (xs, waist + j, 184)]
    p.band(
        g,
        [(x, p.H, 90), (x, top - 204, 90), (c1, top, 0), (r1, m1 + lift * 0.2, -90), joint[0], root(joint[0], 1)],
        [(xs, 0, 90), (xs, top - 218, 90), (c1 - d * 0.1, top - h, 0), (r1 - v, m1 - lift * 0.3, -90), joint[1], root(joint[1], 1)],
        head=Cap.around([(x, -4), (xs, v * 0.26)] if s.is_italic else p.foot(x, xs, right=0)), square=OVAL * 1.04,
    )
    # the lower bowl runs out in a beak that keeps clear of the stem
    c2, m2 = xs + (r2 - xs) * pick(0.52, 0.54), (waist + low) / 2
    joint = [(xs, waist + j, 5), (xs, waist - j, 2)]
    tip = p.beak("bl", xs + pick(100.0, 94.0), low, size=1.22, drop=18.0)
    p.band(
        g,
        [root(joint[0]), joint[0], (r2, m2 + lift * 0.2, -90), (c2, low, 180), tip[0]],
        [root(joint[1]), joint[1], (r2 - v, m2 - lift * 0.5, -90), (c2 - d * 0.2, low + h, 180), tip[1]],
    )
    g.shear(s.italic_angle, pivot_y=p.xh / 2)
    return g


def pi(s: StyleConfig) -> GlyphCanvas:
    """A roof with a slanting end like the bar of t, a stem on a wedge foot, and a leg that runs out like the t."""
    p = Chisel(s)
    g, v, pick, xh, b = p.canvas(), p.v * 0.94, p.pick, p.xh, p.bar_h
    x0, x1 = pick(112.0, 100.0), p.W - pick(136.0, 124.0) - v
    g.polygon([(40, xh - b), (40, xh), (p.W - 40, xh), (p.W - 40 - b * 0.42, xh - b)])
    p.post(g, x0, x0 + v, p.foot(x0, x0 + v, left=pick(40, 32), right=pick(34, 26)), [(x0 + v, xh - b / 2), (x0, xh - b / 2)])
    tip = p.point("br", p.W - 40, -p.ov, 62.0, p.h * 0.60)
    p.band(
        g,
        [(x1, xh - b / 2, -90), (x1, 168, -90), (x1 + v * 0.98, -p.ov, 0), tip[0]],
        [(x1 + v, xh - b / 2, -90), (x1 + v, 156, -90), (x1 + v * 1.16, p.h - p.ov, 0), tip[1]],
        square=OVAL * 1.05,
    )
    return g


def is_bleed_target(name: str) -> bool:
    """Box-drawing and block glyphs (U+2500-259F) whose edges are pushed past the cell."""
    if not name.startswith("uni") or len(name) != 7:
        return False
    try:
        cp = int(name[3:], 16)
    except ValueError:
        return False
    if 0x2571 <= cp <= 0x2573:      # diagonals must keep their exact slope
        return False
    if 0x2591 <= cp <= 0x2593:      # shade patterns never touch the edge
        return False
    return 0x2500 <= cp <= 0x259F


def bleed_box(g: GlyphCanvas, s: StyleConfig, bleed: float = BOX_BLEED) -> None:
    """Move every point that lies on an edge of the cell `bleed` units outwards.

    Neighbouring cells then overlap a little, so renderers that round cell
    positions leave no hairline gap between box-drawing glyphs.
    """
    W = float(s.advance)
    y0 = float(s.descender)
    y1 = float(s.ascender)

    def tf(p):
        x, y = p
        if abs(x) < 1e-6:
            x = -bleed
        elif abs(x - W) < 1e-6:
            x = W + bleed
        if abs(y - y0) < 1e-6:
            y = y0 - bleed
        elif abs(y - y1) < 1e-6:
            y = y1 + bleed
        return (x, y)

    g.contours = [_transform_contour(c, tf) for c in g.contours]
