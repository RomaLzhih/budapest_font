"""Beitie upright punctuation.

The shared punctuation skeletons are drawn with the carved pen (flat stroke
ends, lozenge dots), then the marks that need a shape of their own are redrawn:
sharp-mitred < > ^, a six-cut asterisk, wedge quotes and a one-cut grave.

The italic styles do not use this module: their punctuation stays soft and
pen-like (glyphs.italic_upper.build_italic_punctuation).
"""

from __future__ import annotations

import math

from budapest.beitie.kit import chevron
from fontTools.pens.boundsPen import BoundsPen

from budapest.drawing import GlyphCanvas
from budapest.glyphs.punctuation import build_punctuation as _shared_punctuation
from budapest.metrics import StyleConfig


def build_punctuation(s: StyleConfig) -> dict[str, GlyphCanvas]:
    """Call inside pen_style(CARVED): the shared skeletons take their stroke ends from the pen style."""
    G = _shared_punctuation(s)

    v, h = s.v_stem, s.h_stem
    W = s.advance
    L, R, cx, om = s.left, s.right, s.cx, s.op_mid
    t = h * 1.04 if not s.is_bold else h * 1.0

    # < > ^ : sharp mitre, flat-cut ends
    g = GlyphCanvas(W)
    chevron(g, (L + 88, om), (R - 30, om + 205), (R - 30, om - 205), t, "x")
    G["less"] = g
    g = GlyphCanvas(W)
    chevron(g, (R - 88, om), (L + 30, om + 205), (L + 30, om - 205), t, "x")
    G["greater"] = g
    g = GlyphCanvas(W)
    chevron(g, (cx, 700), (L + 34, 480), (R - 34, 480), t, "y")
    G["asciicircum"] = g

    # * : six tapered cuts
    g = GlyphCanvas(W)
    acy, ar = 555.0, 162.0
    w0, w1 = h * 1.02, h * 0.62
    for k in range(6):
        a = math.radians(90 + 60 * k)
        dx, dy = math.cos(a), math.sin(a)
        nx, ny = -dy, dx
        tip = (cx + dx * ar, acy + dy * ar)
        base = (cx - dx * 10, acy - dy * 10)
        g.polygon([(base[0] + nx * w0 * 0.5, base[1] + ny * w0 * 0.5), (tip[0] + nx * w1 * 0.5, tip[1] + ny * w1 * 0.5),
                   (tip[0] - nx * w1 * 0.5, tip[1] - ny * w1 * 0.5), (base[0] - nx * w0 * 0.5, base[1] - ny * w0 * 0.5)])
    G["asterisk"] = g

    # " ' : wedge ticks
    g = GlyphCanvas(W)
    qw = v * 0.50
    for qx in (cx - 88, cx + 88):
        g.polygon([(qx - qw, 748), (qx + qw, 748), (qx + qw * 0.36, 512), (qx - qw * 0.36, 512)])
    G["quotedbl"] = g
    g = GlyphCanvas(W)
    qw = v * 0.54
    g.polygon([(cx - qw, 748), (cx + qw, 748), (cx + qw * 0.36, 512), (cx - qw * 0.36, 512)])
    G["quotesingle"] = g

    # ` : one cut
    g = GlyphCanvas(W)
    g.polygon([(cx - 112, 750), (cx - 14, 750), (cx + 84, 580), (cx + 46, 580)])
    G["grave"] = g

    for g in G.values():
        _fit_in_cell(g, s)
    return G


def _fit_in_cell(g: GlyphCanvas, s: StyleConfig, margin: float = 4.0) -> None:
    """Squeeze a glyph sideways, about the middle of the cell, until it is `margin` inside the cell.

    The side that sticks out most lands exactly on the limit. Only a few bold marks need it
    ($ & @ ~): their shared skeletons are a little wider than the cell at the bold weight.
    """
    pen = BoundsPen(None)
    g.draw_to_pen(pen)
    if pen.bounds is None:
        return
    x0, _, x1, _ = pen.bounds
    lo, hi = margin, s.advance - margin
    if x0 >= lo and x1 <= hi:
        return
    sx = (s.cx - lo) / (s.cx - x0) if lo - x0 >= x1 - hi else (hi - s.cx) / (x1 - s.cx)
    g.scale(sx, 1.0, s.cx, 0.0)
