"""Punctuation, marks, and special glyphs of Grand Mono Milan (willow-petal dots, silk crescents, sturdy operators)."""

from __future__ import annotations

import math
from dataclasses import replace

from grandmono.clipping import level_crossings
from grandmono.drawing import GlyphCanvas
from grandmono.edges import chevron
from grandmono.glyphs.marks import Marks, approx, crescents, infinity, pair, section, wave
from grandmono.glyphs.punctuation import build_punctuation as _shared, slant_punctuation
from grandmono.metrics import StyleConfig
from grandmono.milan.kit import Scala, milan_s, petal_dot
from grandmono.nodes import Bar, arc, backwards, contour, mirrored, ribbon, turned
from grandmono.paris.punctuation import _ampersand as _paris_amp, _at as _paris_at, germandbls as _paris_ss, pi as _paris_pi
from grandmono.paris.kit import Atelier

HI, LO = 808.0, -154.0


def sturdy(s: StyleConfig) -> StyleConfig:
    """Operators and arrows stay bright on dark themes (58 / 68 vs Milan's airy 34 / 42 crossbars)."""
    return replace(s, h_stem=68.0 if s.is_bold else 58.0)


def _comma_nodes(p: Scala, x: float, y: float, k: float = 1.0) -> list[tuple]:
    """Slender Italian teardrop comma tapering cleanly to a fine silk tip."""
    r = p.pick(50.0, 62.0) * k
    round_ = arc(x, y, r, p.pick(-76.0, -74.0), -354.0)
    tip, t = (x - r * 0.72, y - r - p.pick(118.0, 124.0) * k), p.h * p.pick(0.96, 0.94) * k
    first, last = round_[0], round_[-1]
    return [
        (first[0], first[1], (72, first[2])), *round_[1:-1], (last[0], last[1], last[2], (0.62, 0.50)),
        (*tip, (212, None)), (tip[0] - t * 0.50, tip[1] + t * 0.86, (None, 34), (0.55, 0.55)),
    ]


def build_punctuation(s: StyleConfig) -> dict[str, GlyphCanvas]:
    G = _shared(sturdy(s))
    p = Scala(s)
    v, h, c, W, om, cap, pick, ov = p.v, p.h, p.c, p.W, s.op_mid, p.cap, p.pick, p.ov
    L, R, line = s.left, s.right, sturdy(s).h_stem * 0.95
    lean = 1.06 if s.is_italic else 1.0
    y0, y1 = pick(60.0, 70.0), p.xh - pick(52.0, 61.0)

    dots: list[tuple[str, float, float]] = []

    def new(name: str) -> GlyphCanvas:
        G[name] = p.canvas()
        return G[name]

    # ---- willow-petal dots & tapered marks ----
    new("period")
    new("colon")
    dots += [("period", c, y0), ("colon", c, y0), ("colon", c, y1)]
    contour(new("comma"), _comma_nodes(p, c + 12, y0))
    g = new("semicolon")
    contour(g, _comma_nodes(p, c + 12, y0))
    dots.append(("semicolon", c + 12, y1))

    # exclam: slender Milanese stiletto drop
    g = new("exclam")
    a, b = v * pick(0.56, 0.52), h * 0.48
    contour(g, [(c - b, 196), (c - a, cap - a * 1.2, (92, 90), 1.02), (c, cap + 6, 0, 1.02), (c + a, cap - a * 1.2, (-90, -92)), (c + b, 196)])
    dots.append(("exclam", c, y0))

    # question: sweeping open couture hook (zero pearl!) + willow-petal dot
    g = new("question")
    xr, xc, yr = W - pick(96.0, 84.0), c - 6.0, cap - pick(186.0, 190.0)
    n, rr, x = h * 0.52, v * pick(1.04, 1.00), c + 4.0
    contour(g, [
        (pick(94.0, 84.0), cap - 116.0, (None, 56)), (xc, cap + ov, 0, 1.02), (xr, yr, -90, 1.02),
        (pick(398.0, 404.0), pick(366.0, 370.0), -140, 1.0), (x + n, 214, (-90, None)), (x + n, 192), (x - n, 192),
        (x - n, 226, (None, 90), 1.02), (pick(352.0, 344.0), pick(424.0, 436.0), pick(55, 60), 1.02),
        (xr - rr, yr + 4, 90, 1.02), (xc, cap + ov - h, 180, 1.02), (pick(94.0, 84.0) + h * 0.8, cap - 138.0, (236, None)),
    ])
    dots.append(("question", x, y0))

    # quotes: slender Italian stiletto drops
    q, top, low = pick(36.0, 46.0), 808.0, cap - 180.0
    drop = [(c - h * 0.40, low), (c - q, top - q * 1.2, (92, 90), 1.02), (c, top, 0, 1.02), (c + q, top - q * 1.2, (-90, -92)), (c + h * 0.40, low)]
    G["quotedbl"], G["quotesingle"] = p.canvas(), p.canvas()
    pair(G["quotedbl"], drop, pick(172.0, 184.0))
    contour(G["quotesingle"], drop)

    # asterisk: 6-ray slender Milanese silk starburst; every ray is cut square, so that the level one is as strong as the others
    g = new("asterisk")
    ay, t = cap - 172.0, pick(19.0, 24.0)
    for deg in (102.0, 42.0, -18.0):
        a = math.radians(deg)
        dx, dy = math.cos(a), math.sin(a)
        ex, ey = dx * pick(176.0, 186.0), dy * pick(196.0, 206.0)
        k = t / math.hypot(ex, ey)
        nx, ny = -ey * k, ex * k
        contour(g, [(c - ex + nx, ay - ey + ny), (c + ex + nx, ay + ey + ny), (c + ex - nx, ay + ey - ny), (c - ex - nx, ay - ey - ny)])

    m = Marks(p, v * pick(0.88, 0.82), h, None, 0.0)
    contour(new("grave"), mirrored(m.acute_nodes(c, cap - 118.0, 172.0), c - 6))
    for name, tip, back in (("less", L + 84, R - 26), ("greater", R - 84, L + 26)):
        chevron(new(name), (tip, om), (back, om + 206), (back, om - 206), line, upright=True)
    chevron(new("asciicircum"), (c, cap), (L + 40, cap - 222), (R - 40, cap - 222), line, upright=False)
    wave(new("asciitilde"), c, om, c - pick(58.0, 52.0), 108.0, 42.0 + line / 2, 62.0, line, h * 0.90, pick(20.0, 22.0), 69.0)

    # ---- lines & brackets ----
    g, a = new("numbersign"), v * pick(0.62, 0.56)
    for dx in (-1, 1):
        g.diag_bar(c + dx * 90 - 34, 0, c + dx * 90 + 34, cap, a)
    for y in (cap * 0.655, cap * 0.335):
        g.rect(L - 12, y - line * 0.46, R + 12, y + line * 0.46)
    t = v * pick(0.64, 0.58)
    new("slash").diag_bar(L + 40, -116, R - 40, 808, t)
    new("backslash").diag_bar(L + 40, 808, R - 40, -116, t)
    new("bar").rect(c - t * 0.46, -192, c + t * 0.46, 846)

    mid = (HI + LO) / 2
    x, w = c - pick(66.0, 72.0), v * pick(0.76, 0.68)
    shape = [(x, HI), (R - 34, HI), (R - 34, HI - h), (x + w, HI - h), (x + w, LO + h), (R - 34, LO + h), (R - 34, LO), (x, LO)]
    contour(new("bracketleft"), shape)
    contour(new("bracketright"), backwards(turned(shape, c, mid)))

    G["parenleft"], G["parenright"] = crescents(p, c - pick(92.0, 96.0), c + pick(84.0, 82.0), LO, HI, v * pick(0.84, 0.78), h * pick(0.88, 0.86))

    x, t_b, beak = c + pick(4.0, 2.0), v * pick(0.84, 0.76), c - pick(190.0, 196.0)
    for name, side in (("braceleft", 1), ("braceright", -1)):
        g = new(name)
        for up in (1, -1):
            path = [
                (c + 158, mid + up * (HI - mid - h * 0.42), 180, h * 0.88), (x, mid + up * 322, -90 * up, t_b), (x, mid + up * 158, -90 * up, t_b),
                (beak, mid, 180 + 8 * up, h * 0.88),
            ]
            if side < 0:
                path = [(2 * c - n[0], n[1], 180 - n[2], n[3]) for n in path]
            ribbon(g, path, start=90, end=90, split=3)

    # ---- $ % & @ ----
    g = milan_s(p, pick(68.0, 56.0), W - pick(68.0, 56.0), 46.0, cap - 46.0, v * pick(0.98, 0.94), h, -28.0)
    q = pick(26.0, 32.0)
    g.rect(c - q, cap - 46.0 - h * 0.5, c + q, cap + 72)
    g.rect(c - q, -72, c + q, 46.0 + h * 0.5)
    G["dollar"] = g

    g = new("percent")
    rx, H, x, t_p = pick(116.0, 122.0), pick(304.0, 306.0), pick(34.0, 28.0), pick(42.0, 48.0)
    b = Bar.between((x + 78, 0.0), (W - x - 78, cap), t_p)
    contour(g, [(b.left(0), 0), (b.right(0), 0), (b.right(cap), cap), (b.left(cap), cap)])
    for x0, y in ((x, cap + ov - H), (W - x - 2 * rx, -ov)):
        p.ribbon_ring(g, x0, x0 + 2 * rx, y, y + H, v * pick(0.76, 0.66) * lean, h * 0.96 * lean)

    pa = Atelier(s)
    G["ampersand"] = _paris_amp(pa)
    G["at"] = _paris_at(pa, lean)

    k = 0.0
    if s.is_italic:
        slant_punctuation(G, s)
        k = math.tan(math.radians(-s.italic_angle * 0.90))
    for name, x, y in dots:
        p.period_dot(G[name], x + (y - p.xh / 2) * k, y)
    return G


def germandbls(s: StyleConfig) -> GlyphCanvas:
    return _paris_ss(s)


def pi(s: StyleConfig) -> GlyphCanvas:
    return _paris_pi(s)


class SilkMarks(Marks):
    """The marks of Milan. What hangs below a letter grows out of the part of it that stands on the line, not out of silk that lifts off."""

    def cedilla(self, g: GlyphCanvas, x: float) -> None:
        w, foot = self.thin * 0.60, level_crossings(g, 4.0)
        super().cedilla(g, min(max(x, foot[0] + w * 0.45), foot[-1] - w * 0.61))

    def ogonek(self, g: GlyphCanvas, letter: str, base: GlyphCanvas) -> None:
        hook = self.p.canvas()
        super().ogonek(hook, letter, base)
        hook.translate(min(0.0, level_crossings(base, 16.0)[-1] - 4.0 - level_crossings(hook, 16.0)[-1]), 0.0)
        g.merge(hook)


def milan_marks(p: Scala) -> Marks:
    return SilkMarks(p, p.v * p.pick(0.82, 0.76), p.h * p.pick(1.42, 1.38), p.dot, p.pick(46.0, 54.0), lambda g, *a: contour(g, _comma_nodes(*a)))


def dress(p: Scala, glyphs: dict[str, GlyphCanvas], ext: dict[str, GlyphCanvas]) -> None:
    """Redraw the marks and symbols of the shared module with Milanese willow-petal dots & tapered quotes."""
    pick, c = p.pick, p.c
    milan_marks(p).put_on(glyphs, ext)
    k, lean = pick(0.94, 0.90), p.s.italic_angle * 0.7
    right = _comma_nodes(p, c + 12, p.cap - 6, k)
    left = turned(right, c + 8, p.cap - pick(62.0, 66.0))
    for name, nodes in (("quoteright", right), ("quoteleft", left)):
        g = p.canvas()
        contour(g, nodes)
        ext[name] = g
        g = p.canvas()
        pair(g, nodes, pick(166.0, 186.0))
        ext[name.replace("quote", "quotedbl")] = g
    if p.s.is_italic:
        for name in ("quoteright", "quoteleft", "quotedblright", "quotedblleft"):
            ext[name].shear(lean, pivot_y=p.xh / 2)
    g = p.canvas()
    for dx in (-186, 0, 186):
        p.period_dot(g, c + dx, pick(54.0, 62.0), scale=0.88)
    ext["ellipsis"] = g
    pa = Atelier(p.s)
    r = pa.R * pick(0.82, 0.76)
    ext["infinity"] = infinity(p, p.v * pick(0.78, 0.70), p.h * 1.18)
    ext["section"] = section(p, p.v * pick(0.88, 0.80), p.h, lambda outer, inner: pa.hang("tr", pick(112.0, 118.0) - r, p.cap + p.ov - 294.0 - pick(104.0, 112.0), outer, inner, r))
    ext["approxequal"] = approx(p, glyphs["asciitilde"], pick(196.0, 206.0))
    if p.s.is_italic:
        for name in ("infinity", "section"):
            ext[name].shear(lean, pivot_y=p.s.op_mid)
