"""Punctuation, Nordic star marks, and special glyphs of Grand Mono Copenhagen."""

from __future__ import annotations

import math
from dataclasses import replace

from grandmono.clipping import level_crossings
from grandmono.copenhagen.kit import UncialKit, nordic_star, onward
from grandmono.drawing import GlyphCanvas
from grandmono.edges import chevron
from grandmono.glyphs.marks import CEILING, Marks, approx, crescents, infinity, pair, section, wave
from grandmono.glyphs.punctuation import build_punctuation as _shared, slant_punctuation
from grandmono.metrics import StyleConfig
from grandmono.nodes import Bar, arc, backwards, contour, mirrored, oval, ribbon, turned
from grandmono.paris.kit import Atelier
from grandmono.paris.punctuation import _ampersand as _paris_amp, _at as _paris_at, pi as _paris_pi

HI, LO = 808.0, -154.0


class NordicMarks(Marks):
    """The marks of Copenhagen. The rings are wide enough to keep their white at text size, and that of the Danish Å rests on the A."""

    def tuck(self, letter: str) -> float:
        return self.p.h * 0.9 + 10.0 + {"A": 18.0, "a": 19.0, "E": 26.0, "e": 34.0, "u": 19.0}[letter]

    def root(self, letter: str, base: GlyphCanvas) -> float:
        return super().root("u" if letter == "U" else letter, base)  # its U stands on a foot, like the u

    def put_on(self, glyphs: dict[str, GlyphCanvas], out: dict[str, GlyphCanvas]) -> None:
        super().put_on(glyphs, out)
        p, pick = self.p, self.p.pick
        apex, t = level_crossings(glyphs["A"], p.cap - 1.0), pick(34.0, 42.0)
        for name, base, r, w in (("Aring", "A", pick(82.0, 84.5), t), ("Uring", "U", pick(64.0, 66.0), t * 0.88), ("aring", "a", pick(75.0, 80.0), t), ("uring", "u", pick(75.0, 80.0), t)):
            g, upper = glyphs[base].copy(), base.isupper()
            y = CEILING - r if upper else p.xh + 58.0 + r
            x = (apex[0] + apex[-1]) / 2 if base == "A" else self.above(glyphs, base, upper, "ring", y)
            oval(g, x - r, x + r, y - r, y + r)
            oval(g, x - r + w * 1.10, x + r - w * 1.10, y - r + w, y + r - w, hole=True)
            out[name] = g


def _comma_nodes(p: UncialKit, x: float, y: float, k: float = 1.0) -> list[tuple]:
    """Warm fairytale teardrop comma."""
    r = p.pick(52.0, 64.0) * k
    round_ = arc(x, y, r, p.pick(-76.0, -74.0), -354.0)
    tip, t = (x - r * 0.72, y - r - p.pick(118.0, 124.0) * k), p.h * p.pick(0.76, 0.74) * k
    first, last = round_[0], round_[-1]
    return [
        (first[0], first[1], (72, first[2])), *round_[1:-1], (last[0], last[1], last[2], (0.62, 0.50)),
        (*tip, (212, None)), (tip[0] - t * 0.50, tip[1] + t * 0.86, (None, 34), (0.55, 0.55)),
    ]


def _wand(x: float, w: float, r: float, low: float, top: float) -> list[tuple]:
    """The stroke of ! and of straight quotes: it swells from half width w at its foot to r under its round head."""
    y = top - r * 1.28
    a = math.degrees(math.atan2(y - low, w - r))
    return [(x - w, low), (x - r, y, a, 1.02), (x, top, 0, 1.02), (x + r, y, -a), (x + w, low)]


def build_punctuation(s: StyleConfig) -> dict[str, GlyphCanvas]:
    G = _shared(s)
    p = UncialKit(s)
    v, h, c, W, om, cap, pick, ov = p.v, p.h, p.c, p.W, s.op_mid, p.cap, p.pick, p.ov
    L, R, line = s.left, s.right, h * 0.90
    lean = 1.06 if s.is_italic else 1.0
    y0, y1, ye = pick(77.0, 96.0), pick(461.0, 442.0), pick(208.0, 230.0)  # stars on the line and up at x-height; where the strokes of ! ? end

    dots: list[tuple[str, float, float]] = []

    def new(name: str) -> GlyphCanvas:
        G[name] = p.canvas()
        return G[name]

    # ---- Nordic star dots & marks ----
    new("period")
    new("colon")
    dots += [("period", c, y0), ("colon", c, y0), ("colon", c, y1)]
    contour(new("comma"), _comma_nodes(p, c + 12, pick(64.0, 74.0)))
    g = new("semicolon")
    contour(g, _comma_nodes(p, c + 12, pick(64.0, 74.0)))
    dots.append(("semicolon", c + 12, y1))

    # exclam: tapered storybook wand + star dot
    g = new("exclam")
    contour(g, _wand(c, h * 0.44, v * pick(0.56, 0.52), ye, cap + ov))
    dots.append(("exclam", c, y0))

    # question: sweeping open fairytale hook + star dot
    g = new("question")
    xr, xc, yr = W - pick(96.0, 84.0), c - 6.0, cap - pick(186.0, 190.0)
    n, rr, x = h * 0.46, v * pick(1.02, 0.98), c + 4.0
    contour(g, [
        (pick(94.0, 84.0), cap - 116.0, (None, 56)), (xc, cap + ov, 0, 1.02), (xr, yr, -90, 1.02),
        (pick(398.0, 404.0), pick(366.0, 370.0), -140, 1.0), (x + n, ye + 18, (-90, None)), (x + n, ye), (x - n, ye),
        (x - n, ye + 30, (None, 90), 1.02), (pick(352.0, 344.0), pick(424.0, 436.0), pick(55, 60), 1.02),
        (xr - rr, yr + 4, 90, 1.02), (xc, cap + ov - h, 180, 1.02), (pick(94.0, 84.0) + h * 0.8, cap - 138.0, (236, None)),
    ])
    dots.append(("question", x, y0))

    # quotes: crisp fairytale droplets
    drop = _wand(c, h * 0.36, pick(38.0, 48.0), cap - 180.0, HI)
    G["quotedbl"], G["quotesingle"] = p.canvas(), p.canvas()
    pair(G["quotedbl"], drop, pick(172.0, 184.0))
    contour(G["quotesingle"], drop)

    # asterisk: signature 4-point Nordic North Star!
    g = new("asterisk")
    nordic_star(g, c, cap - 170.0, pick(172.0, 184.0), pick(194.0, 206.0), pinch=0.28)

    m = Marks(p, v * pick(0.84, 0.78), h, None, 0.0)
    contour(new("grave"), mirrored(m.acute_nodes(c, cap - 118.0, 172.0), c - 6))
    for name, tip, back in (("less", L + 84, R - 26), ("greater", R - 84, L + 26)):
        chevron(new(name), (tip, om), (back, om + 206), (back, om - 206), line, upright=True)
    chevron(new("asciicircum"), (c, cap), (L + 40, cap - 222), (R - 40, cap - 222), line, upright=False)
    wave(new("asciitilde"), c, om, c - pick(58.0, 52.0), 108.0, 42.0 + line / 2, 62.0, line, h * 0.86, pick(20.0, 22.0), 69.0)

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
    shape = [(x, HI), (R - 34, HI), (R - 34, HI - h * 0.84), (x + w, HI - h * 0.84), (x + w, LO + h * 0.84), (R - 34, LO + h * 0.84), (R - 34, LO), (x, LO)]
    contour(new("bracketleft"), shape)
    contour(new("bracketright"), backwards(turned(shape, c, mid)))

    G["parenleft"], G["parenright"] = crescents(p, c - pick(92.0, 96.0), c + pick(84.0, 82.0), LO, HI, v * pick(0.84, 0.78), h * pick(0.82, 0.80))

    x, t_b, beak = c + pick(4.0, 2.0), v * pick(0.84, 0.76), c - pick(190.0, 196.0)
    for name, side in (("braceleft", 1), ("braceright", -1)):
        g = new(name)
        for up in (1, -1):
            path = [
                (c + 158, mid + up * (HI - mid - h * 0.40), 180, h * 0.82), (x, mid + up * 322, -90 * up, t_b), (x, mid + up * 158, -90 * up, t_b),
                (beak, mid, 180 + 8 * up, h * 0.82),
            ]
            if side < 0:
                path = [(2 * c - n[0], n[1], 180 - n[2], n[3]) for n in path]
            ribbon(g, path, start=90, end=90, split=3)

    # ---- $ % & @ ----
    g = p.papercut_s(pick(68.0, 56.0), W - pick(68.0, 56.0), 46.0, cap - 46.0, v * pick(0.98, 0.94), h)
    q = pick(26.0, 32.0)
    g.rect(c - q, cap - 80, c + q, cap + 72)
    g.rect(c - q, -72, c + q, 80)
    G["dollar"] = g

    g = new("percent")
    rx, H, x, t_p = pick(116.0, 122.0), pick(304.0, 306.0), pick(34.0, 28.0), pick(42.0, 48.0)
    b = Bar.between((x + 78, 0.0), (W - x - 78, cap), t_p)
    contour(g, [(b.left(0), 0), (b.right(0), 0), (b.right(cap), cap), (b.left(cap), cap)])
    for x0, y in ((x, cap + ov - H), (W - x - 2 * rx, -ov)):
        p.ring(g, x0, x0 + 2 * rx, y, y + H, v * pick(0.76, 0.66) * lean, h * 0.88 * lean)

    pa = Atelier(replace(s, h_stem=pick(58.0, 70.0)))  # the hairlines of Paris would fade beside these letters
    G["ampersand"] = _paris_amp(pa, bend=342.0 - pa.T)
    G["at"] = _paris_at(pa, lean)

    k = 0.0
    if s.is_italic:
        slant_punctuation(G, s)
        k = math.tan(math.radians(-s.italic_angle * 0.90))
    for name, x, y in dots:
        p.period_dot(G[name], x + (y - p.xh / 2) * k, y)
    return G


def germandbls(s: StyleConfig) -> GlyphCanvas:
    """The sharp s: a long s on a foot cut to the left, and two bowls of which the lower one ends in a slanting cut."""
    p = UncialKit(s)
    g, v, h, pick, low, top = p.canvas(), p.v, p.h, p.pick, -p.ov, p.asc + p.ov
    xs, waist = p.S - 10 + v, 423.0 + h / 2  # its bar lies on the eleventh row of pixels at 13 pt
    xu, xl, xc, xm, xw = p.W - pick(96.0, 82.0), p.OR + 4, pick(312.0, 318.0), pick(376.0, 384.0), pick(292.0, 304.0)
    ru, rl, yu, yl = v * 0.98, p.r, (waist + top) / 2 + 6, (waist + low) / 2
    tip, lip = (xs + pick(46.0, 34.0), low + pick(76.0, 80.0)), (xs + pick(46.0, 34.0) + h * 0.72, low + pick(76.0, 80.0) + h * 0.50)
    contour(g, [
        (xs, 0.0), *p.wedge(xs - v, xs, 0.0)[2:], (xs - v, top - pick(216.0, 214.0), 90, 1.02), (xc, top, 0, 1.01), (xu, yu, -90, 1.01),
        (xu - 64, waist + 2, (-152, -30), 1.01), (xl, yl, -90, 1.01), (xm, low, 180, 1.01), (*tip, (onward(180, (xm, low), tip), None)),
        (*lip, (None, onward(180, (xm, low + h), lip) - 180)), (xm, low + h, 0), (xl - rl, yl + 4, 90), (xw + 36, waist - h / 2, 180), (xw, waist - h / 2), (xw, waist + h / 2),
        (xw + 32, waist + h / 2, 0), (xu - ru, yu, 90), (xc, top - h, 180), (xs, top - pick(210.0, 212.0), -90),
    ])
    g.shear(s.italic_angle, pivot_y=p.xh / 2)
    return g


def pi(s: StyleConfig) -> GlyphCanvas:
    return _paris_pi(s)


def dress(p: UncialKit, glyphs: dict[str, GlyphCanvas], ext: dict[str, GlyphCanvas]) -> None:
    """Redraw shared accents, quotes, ellipsis and symbols with Copenhagen's Nordic star dots."""
    pick, c = p.pick, p.c
    NordicMarks(p, p.v * pick(0.80, 0.76), p.h, p.dot, pick(44.0, 50.0), lambda g, *a: contour(g, _comma_nodes(*a))).put_on(glyphs, ext)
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
        p.period_dot(g, c + dx, pick(60.0, 70.0), scale=0.80)
    ext["ellipsis"] = g
    pa = Atelier(p.s)
    r = pa.R * pick(0.82, 0.76)
    ext["infinity"] = infinity(p, p.v * pick(0.78, 0.70), p.h)
    ext["section"] = section(p, p.v * pick(0.88, 0.80), p.h, lambda outer, inner: pa.hang("tr", pick(112.0, 118.0) - r, p.cap + p.ov - 294.0 - pick(104.0, 112.0), outer, inner, r))
    ext["approxequal"] = approx(p, glyphs["asciitilde"], pick(196.0, 206.0))
    if p.s.is_italic:
        for name in ("infinity", "section"):
            ext[name].shear(lean, pivot_y=p.s.op_mid)
        # the neck of d leans over to the edge of the cell: let the bar of dcroat come out on its other side
        g, y, t = glyphs["d"].copy(), p.xh + 110.0, p.h * pick(0.90, 0.78)
        x0, x1 = level_crossings(g, y)[:2]
        g.rect(x0 - 104.0, y - t / 2, x1 + 34.0, y + t / 2)
        ext["dcroat"] = g
