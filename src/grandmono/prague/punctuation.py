"""Prague punctuation.

The shared skeletons are drawn with the carved pen (flat stroke ends, lozenge
dots). The marks that need a shape of their own are redrawn: sharp-mitred
< > ^, a six-cut asterisk, wedge quotes, a one-cut grave, and the marks that
swell and thin out like the letters. The italic slants all of them.
"""

from __future__ import annotations

import math

from fontTools.pens.boundsPen import BoundsPen

from grandmono.drawing import GlyphCanvas
from grandmono.edges import edge, outline, polar
from grandmono.glyphs.punctuation import build_punctuation as _shared_punctuation
from grandmono.metrics import StyleConfig
from grandmono.prague.kit import Chisel, chevron


def build_punctuation(s: StyleConfig, capital_s: GlyphCanvas) -> dict[str, GlyphCanvas]:
    """Call inside pen_style(CARVED): the shared skeletons take their stroke ends from the pen style."""
    G = _shared_punctuation(s)

    v, h = s.v_stem, s.h_stem
    W = s.advance
    L, R, cx, om = s.left, s.right, s.cx, s.op_mid
    t = h * (1.0 if s.is_bold else 1.04)

    # < > ^ : sharp mitre, flat-cut ends
    g = GlyphCanvas(W)
    chevron(g, (L + 88, om), (R - 30, om + 205), (R - 30, om - 205), t, upright=True)
    G["less"] = g
    g = GlyphCanvas(W)
    chevron(g, (R - 88, om), (L + 30, om + 205), (L + 30, om - 205), t, upright=True)
    G["greater"] = g
    g = GlyphCanvas(W)
    chevron(g, (cx, 700), (L + 34, 480), (R - 34, 480), t, upright=False)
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

    _written(s, G, capital_s)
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


def _sides(nodes) -> tuple[list, list]:
    """The two edges (left, right) of a stroke given by its middle line: (x, y, direction, thickness)."""
    left, right = [], []
    for x, y, a, w in nodes:
        n = polar(a + 90, w / 2)
        left.append((x + n[0], y + n[1], a))
        right.append((x - n[0], y - n[1], a))
    return left, right


def _written(s: StyleConfig, G: dict[str, GlyphCanvas], capital_s: GlyphCanvas) -> None:
    """The marks that swell and thin out like the letters: ( ) { } & $ % ? @ , ; ~"""
    p = Chisel(s)
    v, h, c, W, om, cap, pick, ov = p.v, p.h, p.c, p.W, s.op_mid, p.cap, p.pick, p.ov
    mirror = lambda g: g.scale(-1.0, 1.0, c, 0.0)  # noqa: E731

    dot = (pick(64.0, 76.0) * 1.16, pick(64.0, 76.0) * 1.30)  # the lozenge of the full stop

    # ( ) : a crescent, heavy in the middle
    x, mid, t = c + 84, v * pick(0.94, 0.86), pick(58.0, 66.0)
    n = polar(-52, t)
    for name in ("parenleft", "parenright"):
        g = p.canvas()
        xl = c - pick(112, 116)
        p.band(
            g,
            [(x, 772, 218), (xl, 315, -90), (x, -142, -38)],
            [(x + n[0], 772 + n[1], 218), (xl + mid, 315, -90), (x + n[0], -142 - n[1], -38)],
            square=1.0,
        )
        if name == "parenright":
            mirror(g)
        G[name] = g

    # { } : one outline that swells in its stems and thins out towards the tip and the arms
    x1, x0, w, tip, t, k = W - 98, c - pick(66, 76), v * pick(0.88, 0.80), pick(64.0, 58.0), h * 0.86, pick(27.0, 31.0)
    for name in ("braceleft", "braceright"):
        g = p.canvas()
        out = edge([(x1, 770, 180), (x0, 628, -90), (x0, 446, -90), (tip, 315 + k, 201)], 1.08)
        out += [("L", (tip, 315 - k))] + edge([(tip, 315 - k, -21), (x0, 184, -90), (x0, 2, -90), (x1, -140, 0)], 1.08)
        back = edge([(x1, -140 + t, 180), (x0 + w, 14, 90), (x0 + w, 186, 90), (x0 + 10, 315, 128)], 1.08)
        back += edge([(x0 + 10, 315, 52), (x0 + w, 444, 90), (x0 + w, 616, 90), (x1, 770 - t, 0)], 1.08)
        outline(g, (x1, 770), out + [("L", (x1, -140 + t))] + back)
        if name == "braceright":
            mirror(g)
        G[name] = g

    # & : a thin stroke up, a heavy one down
    g = p.canvas()
    thick, fine = v * pick(1.0, 0.92), pick(62.0, 74.0)
    left, right = _sides([
        (W - pick(86, 84), 356, -98, fine), (c + 8, h * 0.5 - ov, 180, h), (pick(74, 66) + thick / 2, 176, 90, thick),
        (c + 6, 424, 40, fine), (c + pick(108, 112), 574, 90, thick * 0.84), (c - 8, cap + ov - h * 0.5, 180, h * 0.98),
        (c - pick(120, 122), 566, -90, thick * 0.88), (W - pick(92, 94), 18, -48, thick * 1.02),
    ])
    x, half = W - pick(80, 82), thick * 0.51 / math.sin(math.radians(48))  # the leg stands on the line with a level cut
    left[-1], right[-1] = (x + half, 0.0, -48), (x - half, 0.0, -48)
    p.band(g, left, right, square=1.02)
    x, y, r = W - pick(92, 90), 372.0, pick(64, 70)
    g.polygon([(x - r, y - 24), (x - r, y), (x + r, y), (x + r, y - 24), (x + fine * 0.42, y - 60), (x - fine * 0.60, y - 60)])
    G["ampersand"] = g

    # $ : the S with a bar that stops at its curves
    g = capital_s.copy()
    g.scale(1.0, 0.86, c, cap / 2)
    q = v * 0.36
    g.polygon([(c - q, cap * 0.93 - 40), (c - q, cap + 84), (c + q, cap + 96), (c + q, cap * 0.93 - 40)])
    g.polygon([(c - q, -96), (c - q, cap * 0.07 + 40), (c + q, cap * 0.07 + 40), (c + q, -84)])
    G["dollar"] = g

    # % : two small leaning zeros
    g = p.canvas()
    x, r, left_, y = s.lsb + 50, pick(108.0, 118.0), pick(40.0, 32.0), cap * 0.326
    lift = pick(1.12, 1.16) if s.is_italic else 1.0  # the slant takes a tenth off a slanting stroke
    g.diag_bar(x, 0, W - x, cap, h * pick(0.92, 0.88))
    for x0, y0 in ((left_, cap + ov - y), (W - left_ - 2 * r, -ov)):
        p.leaning(g, x0, x0 + 2 * r, y0, y0 + y, v * pick(0.72, 0.62) * lift, h * pick(0.78, 0.68) * lift, 0.32)
    G["percent"] = g

    # ? : a beak, a heavy shoulder, and a thin way back to the middle
    g = p.canvas()
    first = p.beak("tl", pick(84.0, 74.0), cap + ov, True, size=1.62, drop=38.0)
    xr = W - pick(84.0, 76.0)
    left, right = _sides([(xr - v * 0.52, cap * 0.730, -90, v * 1.04), (c + 66, cap * 0.520, 218, pick(80, 96)), (c + 2, 232, -90, pick(78, 98))])
    p.band(g, [first[0], (c + 2, cap + ov, 0), *left], [first[1], (c - 12, cap + ov - h, 0), *right], square=1.04)
    g.diamond(c + 2, pick(66.0, 76.0), *dot)
    G["question"] = g

    # , ; : a lozenge that runs out into a tail
    a, b = dot
    for name in ("comma", "semicolon"):
        g = p.canvas()
        x, y = c + 10, pick(68.0, 78.0)
        tip = (x - pick(66, 74), -pick(158, 172))
        tail = edge([(x + a, y, -84), (tip[0] + 12, tip[1], 212)], 1.0) + [("L", (tip[0] - 14, tip[1] + 34))]
        tail += edge([(tip[0] - 14, tip[1] + 34, 34), (x + 6, y - b * 0.92, 84)], 1.0)
        outline(g, (x - a, y), [("L", (x, y + b)), ("L", (x + a, y)), *tail])
        if name == "semicolon":
            g.diamond(c + 4, 452.0, a, b)
        G[name] = g

    # ~ : up thin, down heavy
    g = p.canvas()
    x, t = pick(64.0, 58.0), pick(60.0, 72.0)
    p.trace(g, [
        (x + 14, om - 46, 54, t), (x + 122, om + 40, 0, h * 0.92), (c, om, -30, v * pick(0.98, 0.90)), (W - x - 122, om - 40, 0, h * 0.92), (W - x - 14, om + 46, 54, t),
    ], square=1.0)
    G["asciitilde"] = g

    # @ : a small leaning a, and a stroke that swings around it
    g = p.canvas()
    x, a, b = 404.0, pick(56.0, 62.0), pick(544.0, 538.0)
    w, t = v * pick(0.62, 0.56) * lift, h * pick(0.80, 0.72) * lift
    p.trace(g, [
        (c + 152, 26, 202, t), (c + 25, -5, 180, t), (a, 335, 90, w * 1.08), (312, 724, 0, t), (b, 356, -90, w * 0.92),
        (pick(462.0, 461.0), 124, 180, t * 0.90), (x, 236, 90, w), (x, 488, 90, w),
    ], square=1.04)
    p.leaning(g, 160, x + 4, 196, 484, w * 1.08, t, 0.42)
    G["at"] = g
