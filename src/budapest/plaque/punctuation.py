"""Plaque punctuation: the shared skeletons with the engraved pen, and the marks that need a shape of their own."""

from __future__ import annotations

import math
from dataclasses import replace

from budapest.drawing import GlyphCanvas
from budapest.glyphs.punctuation import build_punctuation as _shared_punctuation
from budapest.metrics import StyleConfig
from budapest.plaque.kit import Graver


def build_punctuation(s: StyleConfig, capital_s: GlyphCanvas) -> dict[str, GlyphCanvas]:
    """Call inside pen_style(ENGRAVED): the shared skeletons take their dots and stroke ends from the pen style."""
    G = _shared_punctuation(s)
    p = Graver(s)
    v, h, c, W, om, cap, pick = p.v, p.h, p.c, p.W, s.op_mid, p.cap, p.pick

    # & ~ ? : the shared shapes, set further away from the edges of the cell
    for name, left, right in (
        ("ampersand", pick(68.0, 76.0), pick(80.0, 88.0)),
        ("asciitilde", pick(80.0, 86.0), pick(80.0, 86.0)),
        ("question", pick(47.0, 54.0), pick(63.0, 70.0)),
    ):
        G[name] = _shared_punctuation(replace(s, lsb=left, rsb=right))[name]

    # $ : the S of this member, with a bar that stops at its curves
    g = capital_s.copy()
    g.scale(1.0, 0.86, c, cap / 2)
    w = v * 0.37
    g.rect(c - w, cap * 0.93 - 40, c + w, cap + 90)
    g.rect(c - w, -90, c + w, cap * 0.07 + 40)
    G["dollar"] = g

    # < > ^ : one sharp point instead of two crossing strokes
    t, side = h * 0.97, s.lsb + 26
    for name, x0, x1 in (("less", W - side, side), ("greater", side, W - side)):
        g = p.canvas()
        g.strokes([((x0, om + 205), (x1, om)), ((x0, om - 205), (x1, om))], t)
        G[name] = g
    g = p.canvas()
    x = pick(105.0, 114.0)
    g.strokes([((x, 468), (c, 708)), ((W - x, 468), (c, 708))], t)
    G["asciicircum"] = g

    # % : two small zeros
    g = p.canvas()
    x, y, r = s.lsb + 54, cap * 0.315, pick(110.0, 118.0)
    g.diag_bar(x, 0, W - x, cap, h * pick(1.02, 0.94))
    left = pick(46.0, 36.0)
    p.ring(g, left, left + 2 * r, cap + p.ov - y, cap + p.ov, v * pick(0.70, 0.60), h * pick(0.72, 0.62))
    p.ring(g, W - left - 2 * r, W - left, -p.ov, y - p.ov, v * pick(0.70, 0.60), h * pick(0.72, 0.62))
    G["percent"] = g

    # @ : a small single-storey a whose stem runs on around it
    g = p.canvas()
    x, a, b = 446.0, pick(58.0, 66.0), pick(602.0, 594.0)
    w, t = v * 0.64, h * 0.78
    p.trace(g, [
        (c + 165, 22, 198, t), (c + 28, -3, 180, t), (a, 335, 90, w), (352, 722, 0, t), (b, 352, -90, w),
        (500, 124, 180, t * 0.94), (x, 236, 90, w), (x, 480, 90, w),
    ])
    p.ring(g, 180, x + 4, 198, 480, w * 1.03, t)
    G["at"] = g

    # * : six cuts that widen outwards
    g = p.canvas()
    y, r = 545.0, pick(168.0, 180.0)
    w0, w1 = h * pick(0.30, 0.22), h * pick(0.52, 0.45)  # half the width of a cut at the middle and at its tip
    grow = (w1 - w0) / (r + 6)
    q = (w0 + 6 * grow) / (math.tan(math.radians(30)) - grow)  # where the edges of two neighbours meet
    star = []
    for k in range(6):
        a = math.radians(90 - 60 * k)
        d, n = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        star += [(c + d[0] * u + n[0] * w, y + d[1] * u + n[1] * w) for u, w in ((q, w0 + grow * (q + 6)), (r, w1), (r, -w1))]
    g.polygon(star)
    G["asterisk"] = g

    # + : as wide as the other operators of the wide cell
    g = p.canvas()
    r, t = pick(218.0, 222.0), h * 0.475
    g.rect(c - r, om - t, c + r, om + t)
    g.rect(c - t * 1.08, om - r, c + t * 1.08, om + r)
    G["plus"] = g

    # { } : close the tip, where the two strokes meet, with one upright cut
    t, x = h * 0.45, s.lsb
    G["braceleft"].rect(x, 315 - t, x + 34, 315 + t)
    G["braceright"].rect(W - x - 34, 315 - t, W - x, 315 + t)
    return G
