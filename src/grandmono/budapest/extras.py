"""Budapest glyphs outside the basic alphabet: the marks of its accented letters, the sharp s and pi."""

from __future__ import annotations

from grandmono.budapest.kit import Cutter
from grandmono.drawing import GlyphCanvas
from grandmono.edges import level_width
from grandmono.glyphs.latin_ext import DIACRITIC_SPECS, caron_center, mark_center, over_the_arch
from grandmono.metrics import StyleConfig


# Where the marks below a letter are rooted in its foot: x in the upright, x in the italic.
_CEDILLA = {"C": (314, 262), "S": (304, 254), "T": (300, 188), "c": (326, 286), "s": (300, 246), "t": (377, 279)}
_OGONEK = {"A": (492, 510), "E": (502, 456), "I": (308, 258), "U": (326, 262), "a": (498, 455), "e": (387, 342), "i": (392, 330), "u": (488, 446)}


def _lean(g: GlyphCanvas, s: StyleConfig, pivot_y: float) -> GlyphCanvas:
    if s.is_italic:
        g.shear(s.italic_angle, pivot_y=pivot_y)
    return g


def _mark(p: Cutter, kind: str, base: str, upper: bool, c: float, wide: float = 1.0) -> GlyphCanvas:
    """A mark above the letter with its middle at c, or a cedilla or an ogonek below it, rooted inside its foot."""
    s, g, pick = p.s, p.canvas(), p.pick
    if kind == "ogonek":
        x, w = _OGONEK[base][s.is_italic], p.mean * 0.74
        p.trace(g, [(x + 2, 40, -100, w), (x - 26, -92, -90, w), (x + 58, -168, 8, w * 0.92)], cut_end=True)
        return g
    if kind == "cedilla":
        x, w = _CEDILLA[base][s.is_italic], p.mean * 0.70
        p.trace(g, [
            (x, 40, -90, w), (x, -26, -90, w), (x + 28, -66, -38, w), (x + 62, -124, -90, w),
            (x - 14, -192, 180, w * 0.92), (x - 78, -178, 164, w * 0.92),
        ], cut_end=True)
        return g
    low = (p.cap if upper else p.xh) + 40.0
    if kind == "ring":
        r, t = pick(68.0, 72.0) if upper else pick(76.0, 82.0), p.h * pick(0.44, 0.40)
        g.ring(c, low - 8 + r, r, r, t, t, k=0.58)
        return g
    if kind in ("breve", "tilde"):
        t, dy = p.h * pick(0.70, 0.62), 50.0 if upper else 66.0
        y0, y1 = low + t / 2, low + t / 2 + dy
        if kind == "breve":
            y1 += 10
            p.trace(g, [(c - 100, y1, -86, t), (c, y0, 0, t), (c + 100, y1, 86, t)], square=1.16)
        else:
            p.trace(g, [(c - 122, y0, 60, t), (c - 60, y1, 0, t), (c + 60, y0, 0, t), (c + 122, y1, 60, t)], square=1.0)
        return _lean(g, s, (y0 + y1) / 2)
    dx, dy, t = 104.0 * wide, 54.0 if upper else 76.0, p.h * pick(0.72, 0.66)
    if wide < 1.0:  # beside a loop: steeper and finer, or it closes to a blot
        dy, t = 90.0, t * 0.74
    half = level_width((0, 0), (dy, dx), t) / 2  # half the thickness of the slanted strokes, measured upright
    ends, tip = (low + half + dy, low + half) if kind == "caron" else (low + half, low + half + dy)
    g.strokes([((c - dx, ends), (c, tip)), ((c + dx, ends), (c, tip))], t)
    return _lean(g, s, low + half + dy / 2)


def build_marked_letters(s: StyleConfig, base: dict[str, GlyphCanvas]) -> dict[str, GlyphCanvas]:
    p = Cutter(s)
    out: dict[str, GlyphCanvas] = {}
    for _, name, letter, kind, upper in DIACRITIC_SPECS:
        if kind in ("caron", "circumflex", "ring", "breve", "tilde", "cedilla", "ogonek") and name != "tcaron":
            g = base[letter].copy()
            if name == "hcircumflex":
                g.merge(over_the_arch(s, base[letter], lambda x, wide: _mark(p, kind, letter, upper, x, wide)))
            else:
                g.merge(_mark(p, kind, letter, upper, caron_center(s, g) if name == "dcaron" else mark_center(s, upper)))
            out[name] = g
    return out


def sharp_s(s: StyleConfig) -> GlyphCanvas:
    """A long s and two bowls that meet at the waist."""
    p = Cutter(s)
    g, pick, c = p.canvas(), p.pick, p.c
    v, h = p.v * 0.98, p.h * 0.98
    x, r1, r2 = p.stem_x + 8 + v / 2, pick(486.0, 500.0) - v / 2, pick(548.0, 557.0) - v / 2
    top, waist, end, bar = p.asc + 8 - h / 2, 428.0, pick(c - 56, c - 30), h * 0.92
    p.trace(g, [
        (x, 0, 90, v), (x, 572, 90, v), (c - 24, top, 0, h), (r1, 604, -90, v), (c + 13, waist, 180, bar), (end, waist, 180, bar),
    ])
    y0, y1, t = waist - bar / 2, waist + bar / 2, (v + h) / 2 * 1.02
    tip = p.end("bl", pick(c - 80, c - 56), pick(54.0, 66.0), False, 0.94)
    p.band(
        g,
        [(end, y1, 0), (c + 31, y1, 0), (r2 + v / 2, 208, -90), (c + 20, -p.ov, 180), tip[0]],
        [(end, y0, 0), (c + 27, y0, 0), (r2 - v / 2, 206, -90), (c + 18, h - p.ov, 180), tip[1]],
        fit=[(1, 1, t), (2, 2, t)],
    )
    return _lean(g, s, p.xh / 2)


def pi(s: StyleConfig) -> GlyphCanvas:
    p = Cutter(s)
    g, v, h, xh = p.canvas(), p.v * 0.94, p.h * 0.98, p.xh
    p.bar(g, 47, p.W - 47, xh - h, xh)
    p.stem(g, 128, 128 + v, 0, xh - h / 2)
    x, tip = p.W - 128 - v, p.end("br", p.W - 42, p.pick(54.0, 62.0), False)
    p.band(
        g,
        [(x, xh - h / 2, -90), (x, 140, -90), (x + v + 3, -p.ov, 0), tip[0]],
        [(x + v, xh - h / 2, -90), (x + v, 134, -90), (x + v + 20, h - p.ov, 0), tip[1]],
    )
    return g
