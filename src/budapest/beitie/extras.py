"""Beitie glyphs outside the basic alphabet, and the box-drawing bleed."""

from __future__ import annotations

from budapest.beitie.kit import Proportions, ctrl_for, stroke, wedge
from budapest.drawing import GlyphCanvas, _transform_contour
from budapest.metrics import StyleConfig

JT = 0.58          # how thin a curve gets where it runs into / leaves a stem (as in the lowercase)
BOX_BLEED = 20.0   # design units a box-drawing glyph reaches past its cell


def germandbls(s: StyleConfig) -> GlyphCanvas:
    """The upright sharp s: a long s with the hook of the f, and two bowls that meet the stem at its waist."""
    p = Proportions(s)
    v, h, ov = p.v, p.h, p.ov
    g = GlyphCanvas(p.W)
    sx = p.SL + p.hv                              # centre of the stem; its outer edge stands on SL
    right = p.W - (52.0 if not s.is_bold else 40.0)
    low_x = right - v * 0.5                        # centre line of the lower bowl at its widest
    up_x = low_x - 34.0                            # the upper bowl is narrower
    waist_x, waist_y = p.SL + v - 6.0, 440.0       # both bowls run into the stem here

    # stem, hook and upper bowl in one stroke; it thins as it runs back into the stem
    turn_y = 640.0                                 # where the hook hands over to the upper bowl
    y_top = ctrl_for(610, turn_y, p.asc + ov * 0.4 - h * 0.5, "max")
    stroke(g, [((sx, 0), (sx, 250), (sx, 480), (sx, 610)),
               ((sx, 610), (sx, y_top), (up_x, y_top), (up_x, turn_y)),
               ((up_x, turn_y), (up_x, turn_y - 108), (waist_x + 76, waist_y + 30), (waist_x, waist_y + 12))],
           v, h, te=JT, span=0.085, flare=p.flare)

    # lower bowl: leaves the stem thin, ends in a flat cut above the baseline
    end_x = p.SL + v + (52.0 if not s.is_bold else 68.0)   # the bold end keeps clear of the stem
    y_bot = ctrl_for(235, 78, -ov * 0.6 + h * 0.5, "min")
    stroke(g, [((waist_x, waist_y - 12), (waist_x + 96, waist_y), (low_x, 400), (low_x, 235)),
               ((low_x, 235), (low_x, y_bot), (end_x + 110, y_bot), (end_x, 78))],
           v * 0.98, h * 0.98, ts=JT, te=1.12, span=0.12, flare=p.flare)

    wedge(g, p.SL, p.SL + v, 0, p.e, 0.0, p.H, p.T, d=1)   # half a wedge foot, on the left only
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
