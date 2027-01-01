"""Accents, quotes and dots of London, Paris, Milan and Copenhagen. The shared module says which letter
takes which mark (DIACRITIC_SPECS); the shapes are drawn here, and every member cuts its own dots.

No mark may rise above the ascender line (880): macOS makes every line of a font higher as soon
as its À does.
"""

from __future__ import annotations

import math
from copy import copy

from grandmono.clipping import level_crossings
from grandmono.drawing import GlyphCanvas
from grandmono.edges import Tool, polar
from grandmono.glyphs.latin_ext import COMMA_LOW, DIACRITIC_SPECS, caron_center, close_by, over_the_arch, over_the_stem, small_comma, under
from grandmono.nodes import backwards, beside, contour, mirrored, moved, oval, turned

CEILING = 876.0


class Marks:
    """The marks of one style. thick, thin: the weights of its accents. dot, comma: how the member draws them."""

    def __init__(self, p: Tool, thick: float, thin: float, dot, dot_r: float, comma=None, neck: float = 8.0):
        """neck: how high above the line a cedilla starts inside its letter."""
        self.p, self.thick, self.thin, self.dot, self.dot_r, self.comma, self.neck = p, thick, thin, dot, dot_r, comma, neck

    def heights(self, upper: bool) -> tuple[float, float]:
        """Where a mark begins above the letter, and how high it is."""
        if upper:
            y = self.p.cap + self.p.pick(42.0, 40.0)
            return y, CEILING - y
        return self.p.xh + self.p.pick(66.0, 62.0), 134.0

    # ---- shapes ---------------------------------------------------------

    def acute_nodes(self, x: float, y: float, H: float, size: float = 1.0) -> list[tuple]:
        """A wedge that leans to the right: thin where it points to the letter, heavy at its head."""
        t, run = self.thick * size, H * 0.62
        return [(x - run * 0.62, y), (x - run * 0.62 + self.thin * 0.62, y), (x + run * 0.52 + t * 0.62, y + H * 0.82), (x + run * 0.52 + t * 0.30, y + H), (x + run * 0.52 - t * 0.36, y + H)]

    def acute(self, g, x, y, H) -> None:
        contour(g, self.acute_nodes(x, y, H))

    def grave(self, g, x, y, H) -> None:
        contour(g, mirrored(self.acute_nodes(x, y, H), x))

    def hungarumlaut(self, g, x, y, H) -> None:
        for dx in (-66.0, 62.0):
            contour(g, self.acute_nodes(x + dx, y, H, 0.80))

    def dieresis(self, g, x, y, H) -> None:
        d = max(self.dot_r + 40.0, 100.0)
        for dx in (-d, d):
            self._dot(g, x + dx, y, H, self.dot_r, 4.0)

    def dotaccent(self, g, x, y, H) -> None:
        self._dot(g, x, y, H, self.dot_r * 1.08, 2.0)

    def _dot(self, g, x, y, H, r, lift) -> None:
        """A dot over a letter. Over a capital it stays under the ceiling."""
        r = min(r, H / 2 + 1.0)
        self.dot(g, x, min(y + r + lift, y + H - r), r)

    def _roof(self, x, y, H, up: bool, half: float = 112.0) -> list[tuple]:
        """A chevron whose arms thin out to their ends."""
        t, w = self.thick * 0.78, self.thin * 0.66
        k = [(x - half, y), (x - t * 0.30, y + H), (x + t * 0.30, y + H), (x + half, y), (x + half - w, y), (x, y + H - t), (x - half + w, y)]
        return k if up else [(n[0], 2 * y + H - n[1]) for n in k]

    def circumflex(self, g, x, y, H, half: float = 112.0) -> None:
        contour(g, self._roof(x, y, H, True, half))

    def hat(self, x: float, wide: float) -> GlyphCanvas:
        """The circumflex over h."""
        g = self.p.canvas()
        self.circumflex(g, x, *self.heights(False), 112.0 * wide)
        return g

    def caron(self, g, x, y, H, half: float = 112.0) -> None:
        contour(g, self._roof(x, y, H, False, half))

    def macron(self, g, x, y, H) -> None:
        t = self.thin * 1.05
        g.rect(x - 122, y + H * 0.42 - t / 2, x + 122, y + H * 0.42 + t / 2)

    def breve(self, g, x, y, H) -> None:
        t, w, r, top = self.thick * 0.72, self.thin * 0.56, 106.0, y + H * 0.92
        contour(g, [
            (x - r, top, (None, -88)), (x, y, 0, 1.03), (x + r, top, (88, None)), (x + r - w, top, (None, -92)), (x, y + t, 180, 1.03), (x - r + w, top, (92, None)),
        ])

    def tilde(self, g, x, y, H) -> None:
        a = min(H * 0.30, 34.0)
        wave(g, x, y + H * 0.46, 130.0, 53.0, a * 0.72 + self.thick * 0.30, a * 1.04, self.thick * 0.56, min(self.thin * 0.62, 36.0), 9.0, 70.0)

    def ring(self, g, x, y, H) -> None:
        r, t = min(H / 2 + 2.0, 68.0), min(self.thin * 0.56, H * 0.375)  # thinner where room is short, or the white closes
        oval(g, x - r, x + r, y - 4.0, y - 4.0 + 2 * r)
        oval(g, x - r + t * 1.10, x + r - t * 1.10, y - 4.0 + t, y - 4.0 + 2 * r - t, hole=True)

    def cedilla(self, g, x) -> None:
        w, t = self.thin * 0.60, self.thick * 0.62
        contour(g, [
            (x - w * 0.42, self.neck), (x + w * 0.58, self.neck), (x + w * 0.44, -46, (None, -4)), (x + 68, -112, -90), (x - 4, -182, 180), (x - 76, -164, (160, None)),
            (x - 66, -164 + w * 1.05, (None, -20)), (x - 12, -182 + w * 1.02, 0), (x + 68 - t, -113, 90), (x + 2, -84, 180), (x - w * 0.70, -86),
        ])

    def small(self, x: float, low: float, turned: bool = False) -> GlyphCanvas:
        """The small comma. A thin tail is drawn heavier, or it would fade."""
        p, g = copy(self.p), self.p.canvas()
        p.h = max(p.h, min(p.h * 1.40, 62.0))
        self.comma(g, p, 0.0, 0.0, 1.0)
        g.shear(p.s.italic_angle)
        return small_comma(p.s, g, x, low, turned)

    def tuck(self, letter: str) -> float:
        """How far inside the right end of its letter an ogonek starts."""
        return {"A": 76.0, "a": 80.0, "E": 84.0, "e": 92.0, "u": 88.0}[letter]

    def root(self, letter: str, base: GlyphCanvas) -> float:
        """Where an ogonek starts: inside the right end of its letter, or under the only stem, or under the bowl of U."""
        if letter in "Ii":
            return sum(level_crossings(base, 100.0)[:2]) / 2 - 80.0 * self.p.s.slant_tan - 22.0
        feet = level_crossings(base, 24.0)
        return (feet[0] + feet[-1]) / 2 - 25.0 if letter == "U" else feet[-1] - self.tuck(letter)

    def ogonek(self, g, letter: str, base: GlyphCanvas) -> None:
        x = self.root(letter, base)
        w, t = self.thin * 0.60, self.thick * 0.60
        contour(g, [
            (x + 10, 20, (None, -128)), (x - 44, -90, -90), (x + 24, -174, 0), (x + 78, -154, (26, None)), (x + 68, -154 + w * 1.05, (None, 206)), (x + 34, -174 + w * 1.02, 180),
            (x - 44 + t, -92, 90), (x + 10 + w * 1.5, 20, (54, None)),
        ])

    def t_caron(self, g, base: GlyphCanvas, close: bool = False) -> None:
        x = level_crossings(base, 640.0)[-1] + (74.0 if not self.p.s.is_italic else 60.0)
        t, mark = self.thick, self.p.canvas()
        contour(mark, [(x, 610), (x + self.thin * 0.66, 610), (x + t * 0.66 + 40, 800), (x + 6, 800)])
        g.merge(close_by(self.p.s, base, mark) if close else mark)

    # ---- all of them -----------------------------------------------------

    def put_on(self, glyphs: dict[str, GlyphCanvas], out: dict[str, GlyphCanvas]) -> None:
        """Rebuild every accented letter in `out`, which keeps its order, from the letters in `glyphs`."""
        s = self.p.s
        for _, name, base_name, kind, upper in DIACRITIC_SPECS:
            base = glyphs[base_name]
            g = base.copy()
            if name == "tcaron" or kind == "beside":
                self.t_caron(g, base, name == "lcaron")
            elif kind == "ogonek":
                self.ogonek(g, base_name, base)
            elif kind == "cedilla":
                self.cedilla(g, self.below())
            elif kind == "commaaccent":
                g.merge(self.small(under(s, base), COMMA_LOW))
            elif kind == "commaturned":
                g.merge(self.small(self.above(glyphs, base_name, upper, kind, self.p.xh + 128.0), self.p.xh + 48.0, turned=True))
            elif name == "hcircumflex":
                g.merge(over_the_arch(s, base, self.hat))
            else:
                y, H = self.heights(upper)
                x = caron_center(s, base) if name == "dcaron" else self.above(glyphs, base_name, upper, kind, y + H / 2)
                if name == "dcaron":
                    self.caron(g, x - 16.0, self.p.xh + 80.0, 120.0, 90.0)
                else:
                    getattr(self, kind)(g, x, y, H)
            out[name] = g

    def above(self, glyphs: dict[str, GlyphCanvas], base_name: str, upper: bool, kind: str, y: float) -> float:
        """The middle of a mark at the height y. In the italic it follows the letter, whose top leans to the right."""
        s = self.p.s
        if base_name == "L":
            return over_the_stem(s, glyphs["L"])
        if not s.is_italic:
            return self.p.c
        k, line = math.tan(math.radians(-s.italic_angle)), (self.p.cap if upper else self.p.xh) - 30.0
        if base_name == "dotlessi":  # over the stem, where the dot stands
            x = sum(level_crossings(glyphs["i"], self.p.xh + 160.0)[:2]) / 2
        else:
            across = level_crossings(glyphs[base_name], line)
            x = 0.7 * (across[0] + across[-1]) / 2 + 0.3 * (self.p.c + k * (line - self.p.xh / 2)) + 0.4 * k * (y - line)
        half = max(self.dot_r + 40.0, 100.0) + self.dot_r if kind == "dieresis" else 124.0
        return min(x, self.p.W - 4.0 - half)

    def below(self) -> float:
        """The middle of a cedilla."""
        return self.p.c - (26.0 if self.p.s.is_italic else 0.0)


def pair(g: GlyphCanvas, nodes: list[tuple], gap: float) -> None:
    """The same outline twice, side by side."""
    contour(g, moved(nodes, -gap / 2))
    contour(g, moved(nodes, gap / 2))


def crescents(p: Tool, x0: float, x1: float, lo: float, hi: float, v: float, tip: float) -> tuple[GlyphCanvas, GlyphCanvas]:
    """Round brackets, cut like the moon: heavy in the middle, thinning out to both ends.

    x0: how far the left one comes to the left, x1: where the outer edge of its ends lies.
    """
    mid, rise = (hi + lo) / 2, (hi - lo) / 2 * 0.56
    a, b = (math.degrees(math.atan2(rise, dx)) for dx in (x1 - x0, x1 + tip - x0 - v))
    moon = [
        (x1, lo, (None, 180 - a)), (x0, mid, 90), (x1, hi, (a, None)), (x1 + tip, hi, (None, 180 + b)), (x0 + v, mid, -90), (x1 + tip, lo, (-b, None)),
    ]
    left, right = p.canvas(), p.canvas()
    contour(left, moon)
    contour(right, backwards(mirrored(moon, p.c)))
    return left, right


def wave(g: GlyphCanvas, x: float, y: float, half: float, crest: float, rise: float, foot: float, thin: float, tip: float, slip: float, steep: float = 72.0) -> None:
    """A tilde about (x, y): thin over its crests, heavy in between.

    half: half its width. crest: how far a crest lies from the middle, rise: how high. foot: how far the ends
    lie on the other side. tip: how wide they are. slip: how far the outer edge of a crest runs on towards
    the middle, which is what makes the stroke heavy there.
    """
    top = [
        (x - half, y - foot, (None, steep), 1.0), (x - crest + slip, y + rise, 0, (0.47, 0.47)), (x + crest + slip, y - rise + thin, 0, (0.76, 0.50)),
        (x + half - tip, y + foot, (steep - 3.0, None)),
    ]
    contour(g, top + turned(top, x, y))


def infinity(p: Tool, v: float, h: float) -> GlyphCanvas:
    """One stroke that runs round twice: thin where it crosses, heavy where it turns."""
    g, c, m, a, b = p.canvas(), p.c, p.s.op_mid, p.pick(146.0, 148.0), p.pick(124.0, 128.0)
    x1 = p.W / 2 - p.pick(26.0, 22.0)
    turn = math.degrees(math.atan2(b - h * 0.72, a * 0.56))
    x, y = h * 0.5 / math.sin(math.radians(turn)), h * 0.5 / math.cos(math.radians(turn))
    (_, _, _, k), (xa, ya, _) = beside((0.0, y), (a, b), turn, 0.0, None, h, h, -1)
    contour(g, moved([
        (0, y, (-turn, turn)), (a, b, 0, 1.02), (x1, 0, -90, 1.02), (a, -b, 180),
        (0, -y, (180 - turn, 180 + turn)), (-a, -b, 180, 1.02), (-x1, 0, 90, 1.02), (-a, b, 0),
    ], c, m))
    eye = [(x, 0, (180 - turn, turn), k), (xa, ya, 0, 1.02), (x1 - v, 0, -90, 1.02), (xa, -ya, 180, (k[1], k[0]))]
    contour(g, moved(eye, c, m), True)
    contour(g, moved(turned(eye, 0.0, 0.0), c, m), True)
    return g


def section(p: Tool, v: float, h: float, tip) -> GlyphCanvas:
    """Two hooks, one the other turned round, each of which ends in the back of the other.

    tip(outer, inner): the end of the upper hook, from its outer edge around to its inner one, given
    the points where the two edges run level.
    """
    g, c, m, pick = p.canvas(), p.c, 294.0, p.pick
    top, w, x1, phi = p.cap + p.ov - m, pick(126.0, 132.0), pick(150.0, 158.0), -39.0
    n = polar(phi + 90.0, v * 0.5)
    back, low = (2.0 - n[0], 152.0 - n[1]), (2.0 + n[0], 152.0 + n[1])
    hook = [
        (6, top, 180, 1.02), (-w, top - pick(126.0, 130.0), -90, (0.60, 0.62)), (*back, phi, (0.60, 0.60)), (x1 - v, pick(4.0, 2.0), -90, 1.02), (-10, -132, (-138, None)),
        (4, -158, (None, 28), 1.02), (x1, pick(16.0, 16.0), 90, (0.60, 0.62)), (*low, phi + 180, (0.60, 0.60)), (v - w, top - pick(104.0, 108.0), 90, 1.02), (12, top - h, 0, 1.02),
        *backwards(tip((6.0, top), (12.0, top - h))),
    ]
    contour(g, moved(hook, c, m))
    contour(g, moved(turned(hook, 0.0, 0.0), c, m))
    return g


def approx(p: Tool, tilde: GlyphCanvas, gap: float) -> GlyphCanvas:
    """Two tildes, one above the other."""
    g = p.canvas()
    for dy in (gap / 2, -gap / 2):
        one = tilde.copy()
        one.translate(0.0, dy)
        g.contours += one.contours
    return g
