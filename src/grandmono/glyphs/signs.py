"""Signs that every member puts together from its own letters and figures: ¹ ² ³ ¼ ½ ¾ ª º, © ® ™, † ‡ ¶, ‰, ¢ ¥, the quotes on
the line, single guillemets, the marks that stand alone, and the letters whose mark needs room made for it.

What gets smaller is drawn heavier first, so that its strokes keep their thickness.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass, replace

from grandmono.clipping import level_crossings
from grandmono.drawing import GlyphCanvas
from grandmono.edges import Tool
from grandmono.glyphs.latin_ext import DIACRITIC_SPECS, looped, upside_down
from grandmono.metrics import StyleConfig
from grandmono.nodes import contour
from grandmono.weld import weld

# No mark may rise above the ascender line, or macOS spreads the lines. One unit is left for the bit of Budapest, which rounds a little outwards.
ROOF = 875.0
# Letters that are older than this rule and stay as they are. In the Bold styles of Prague and Copenhagen their marks reach up to 886.
LOFTY = frozenset(
    "Abreve Acircumflex Adieresis Aring Atilde Ccaron Dcaron Ecaron Ecircumflex Edieresis Gbreve Icircumflex Idieresis Idotaccent Ncaron Ntilde "
    "Ocircumflex Odieresis Otilde Rcaron Scaron Tcaron Ucircumflex Udieresis Uring Ydieresis Zcaron Zdotaccent".split()
)
Build = Callable[[StyleConfig], dict[str, GlyphCanvas]]

SIGNS: dict[int, str] = {
    0x00A1: "exclamdown", 0x00A2: "cent", 0x00A4: "currency", 0x00A5: "yen", 0x00A6: "brokenbar", 0x00A9: "copyright", 0x00AA: "ordfeminine",
    0x00AC: "logicalnot", 0x00AE: "registered", 0x00B2: "twosuperior", 0x00B3: "threesuperior", 0x00B6: "paragraph", 0x00B9: "onesuperior",
    0x00BA: "ordmasculine", 0x00BC: "onequarter", 0x00BD: "onehalf", 0x00BE: "threequarters", 0x201A: "quotesinglbase", 0x201E: "quotedblbase",
    0x2020: "dagger", 0x2021: "daggerdbl", 0x2030: "perthousand", 0x2039: "guilsinglleft", 0x203A: "guilsinglright", 0x2122: "trademark",
    0x00A8: "dieresis", 0x00AF: "macron", 0x00B4: "acute", 0x00B8: "cedilla",
    0x013A: "lacute", 0x01D6: "uni01D6", 0x01D8: "uni01D8", 0x01DA: "uni01DA", 0x01DC: "uni01DC",
    0x00AD: "hyphen", 0x2010: "hyphen", 0x2011: "hyphen", 0x2012: "endash", 0x2015: "emdash",
}


@dataclass(frozen=True)
class Cross:
    """The strokes of † and ‡: how wide the stem is at its head, where it crosses the bar and at its foot, and how thick the bar is there and at its ends."""

    head: float
    stem: float
    foot: float
    bar: float
    end: float
    bent: bool = False  # do the strokes flare out in curves?


class Signs:
    def __init__(self, p: Tool, s: StyleConfig, glyphs: dict[str, GlyphCanvas], lower: Build, upper: Build, figures: Build, italic: Build, ring, line: float, cross: Cross):
        """lower, upper, figures: the upright of the member. italic: the lowercase of its italic. ring(g, xl, xr, y0, y1, v, h): its rounds.

        line: thickness of a level stroke that stands alone.
        """
        self.p, self.s, self.glyphs, self.ring, self.line, self.cross = p, s, glyphs, ring, line, cross
        self.own = italic if s.is_italic else lower
        self.level = s.h_stem * 0.30 + 24.0  # a level stroke in a small letter or figure
        self.build = {"lower": lower, "upper": upper, "figures": figures}
        self.kept: dict[tuple, dict[str, GlyphCanvas]] = {}
        self.cap, self.c, self.W, self.k = float(p.s.cap_height), p.s.cx, float(p.s.advance), p.s.advance / 600.0

    # ---- parts -------------------------------------------------------------

    def small(self, kind: str, name: str, kx: float, ky: float, v: float, h: float) -> GlyphCanvas:
        """An upright letter or figure shrunk by kx and ky, whose strokes are v and h thick afterwards."""
        key = (kind, v / kx, h / ky)
        if key not in self.kept:
            self.kept[key] = self.build[kind](replace(self.s, v_stem=v / kx, h_stem=h / ky, is_italic=False, italic_angle=0.0))
        g = self.kept[key][name].copy()
        g.scale(kx, ky)
        return g

    def put(self, g: GlyphCanvas, part: GlyphCanvas, y: float, left: float | None = None, right: float | None = None, middle: float | None = None) -> None:
        """Merge a part whose baseline lies at y, placed by one of its sides or by its middle."""
        x0, _, x1, _ = part.bounds()
        g.merge(part, dx=left - x0 if left is not None else right - x1 if right is not None else middle - (x0 + x1) / 2, dy=y)

    def ringlet(self, g: GlyphCanvas, xl: float, xr: float, y0: float, y1: float, v: float, h: float) -> None:
        """A small round, drawn as wide as an O and then shrunk, so that its white leans no more than there."""
        part, wide = self.p.canvas(), 500.0 * self.k
        k = (xr - xl) / wide
        self.ring(part, 0.0, wide, 0.0, (y1 - y0) / k, v / k, h / k)
        part.scale(k, k)
        g.merge(part, dx=xl, dy=y0)

    def lean(self, g: GlyphCanvas, y: float) -> GlyphCanvas:
        """Slant a sign of the italic about the height y."""
        if self.s.is_italic:
            g.shear(self.s.italic_angle, y)
        return g

    # ---- small figures and letters -------------------------------------------

    def superior(self, kind: str, name: str) -> GlyphCanvas:
        """A small figure or letter that hangs from the height of the capitals."""
        g = self.p.canvas()
        part = self.small(kind, name, 0.60 * self.k, 0.57 if kind == "figures" else 0.62, self.s.v_stem * 0.66 + 4.0, self.level + 5.0)
        self.put(g, part, self.cap - part.bounds()[3], middle=self.c)
        return self.lean(g, self.cap / 2)

    def ordinal(self, name: str) -> GlyphCanvas:
        """ª or º: a small letter over a bar, which tells º from the degree sign."""
        g = self.p.canvas()
        v, t = self.s.v_stem * 0.66 + 4.0, self.level + 5.0
        part = self.small("lower", name, 0.62 * self.k, 0.62, v, t)
        y1 = self.cap - (part.bounds()[3] - part.bounds()[1]) - 52.0
        self.put(g, part, self.cap - part.bounds()[3], middle=self.c)
        g.rect(self.c - 150 * self.k, y1 - t, self.c + 150 * self.k, y1)
        return self.lean(g, self.cap / 2)

    def fraction(self, over: str, under: str) -> GlyphCanvas:
        g, W, cap = self.p.canvas(), self.W, self.cap
        v, h = self.s.v_stem * 0.56 + 4.0, self.level
        upper, lower = (self.small("figures", n, 0.48 * self.k, 0.46, v, h) for n in (over, under))
        self.put(g, upper, cap - upper.bounds()[3], left=self.p.pick(14.0, 10.0))
        self.put(g, lower, -lower.bounds()[1], right=W - self.p.pick(14.0, 10.0))
        g.diag_bar(W * 0.20, 0.0, W * 0.80, cap, max(h, 40.0))
        return self.lean(g, cap / 2)

    # ---- in a ring -------------------------------------------------------------

    def in_ring(self, letter: str) -> GlyphCanvas:
        """© or ®. The letter stands as far from the ring on its left as on its right."""
        g, y, r = self.p.canvas(), self.cap / 2, 278.0 * self.k
        self.ring(g, self.c - r, self.c + r, y - 290.0, y + 290.0, self.s.v_stem * 0.34 + 16.0, self.level)
        part = self.small("upper", letter, 0.48 * self.k, 0.48, self.s.v_stem * 0.44 + 7.0, min(self.level, max(self.s.h_stem * 0.69, 30.0)))
        x0, y0, x1, y1 = part.bounds()
        part.translate(self.c - (x0 + x1) / 2, y - (y0 + y1) / 2)
        levels = [y + (i - 11.5) / 24 * (y1 - y0) for i in range(24)]
        room = [(xs[0] - rim[1], rim[-2] - xs[-1]) for xs, rim in ((level_crossings(part, q), level_crossings(g, q)) for q in levels)]
        left, right = (min(side) for side in zip(*room))
        g.merge(part, dx=(right - left) / 2)
        return g

    def trademark(self) -> GlyphCanvas:
        g, cap, k, pick = self.p.canvas(), self.cap, self.k, self.p.pick
        v, h, low = pick(48.0, 62.0), pick(44.0, 54.0), self.cap - 300.0
        g.rect(12 * k, cap - h, 262 * k, cap)
        g.rect(137 * k - v / 2, low, 137 * k + v / 2, cap - h / 2)
        x0, x1, xm, dip = 300 * k, 588 * k, 444 * k, pick(150.0, 138.0)
        d = h * 0.86 * math.hypot(1.0, dip / (xm - x0 - v))  # the slanted strokes, measured upright
        g.polygon([
            (x0, low), (x0, cap), (x0 + v, cap), (xm, cap - dip), (x1 - v, cap), (x1, cap),
            (x1, low), (x1 - v, low), (x1 - v, cap - d), (xm, cap - dip - d), (x0 + v, cap - d), (x0 + v, low),
        ])
        return g

    # ---- crosses and the pilcrow --------------------------------------------------

    def arms(self, x: float, y: float) -> list[tuple]:
        """The right arm of a cross and the corners beside it, from the upper one to the lower one."""
        q, xr = self.cross, x
        w, t, e = q.stem / 2, q.bar / 2, q.end / 2
        if q.bent:
            return [(self.c + w, y + t, (-90, 0)), (xr, y + e, (24, None)), (xr, y - e, (None, 156)), (self.c + w, y - t, (180, -90))]
        return [(self.c + w, y + t), (xr, y + e), (xr, y - e), (self.c + w, y - t)]

    def dagger(self, double: bool) -> GlyphCanvas:
        g, q, c, top, low = self.p.canvas(), self.cross, self.c, self.cap + 12.0, -112.0
        bars = (self.cap * 0.70, top + low - self.cap * 0.70) if double else (self.cap * 0.68,)
        head, foot, xr, bent = q.head / 2, (q.head if double else q.foot) / 2, c + 176.0 * self.k, q.bent
        right = [(c + head, top, (None, -112) if bent else (None, None))]
        for y in bars:
            right += self.arms(xr, y)
        right.append((c + foot, low, (-68 if double else -92, None) if bent else (None, None)))
        left = [(2 * c - n[0], n[1], tuple(None if a is None else 180 - a - 180 for a in reversed(n[2])) if len(n) > 2 else (None, None)) for n in reversed(right)]
        contour(g, [n if len(n) > 2 else (*n, (None, None)) for n in right] + left)
        return g

    def paragraph(self) -> GlyphCanvas:
        """¶: a filled bowl and two stems."""
        g, cap, k, low = self.p.canvas(), self.cap, self.k, -112.0
        v, t, waist = self.s.v_stem * 0.62, max(self.line * 0.86, 44.0), self.cap * 0.40
        x1, x2, xl = 356.0 * k, 530.0 * k, 62.0 * k
        disc = self.p.canvas()
        self.ringlet(disc, xl, x1 - 12.0, waist, cap, self.s.v_stem * 0.5, self.s.h_stem * 0.5)
        disc.contours = [max(disc.contours, key=lambda c: _width(c))]
        g.merge(disc)
        ends = [cmd[-1] for cmd in disc.contours[0] if len(cmd) > 1]
        top, bottom = max(ends, key=lambda q: (round(q[1], 3), q[0])), min(ends, key=lambda q: (round(q[1], 3), -q[0]))
        g.polygon([bottom, top, (x1 - v / 2, cap), (x1 - v / 2, waist)])
        g.rect(x1 - v, cap - t, x2, cap)
        for x in (x1, x2):
            g.rect(x - v, low, x, cap)
        return g

    # ---- others -----------------------------------------------------------------------

    def perthousand(self) -> GlyphCanvas:
        g, cap, k, pick = self.p.canvas(), self.cap, self.k, self.p.pick
        H, w, gap, v, h = cap * 0.44, pick(178.0, 186.0) * k, pick(24.0, 18.0) * k, self.s.v_stem * 0.34 + 14.0, self.level
        g.diag_bar(self.W * 0.09, 0.0, self.W * 0.64, cap, max(h, 40.0))
        ov = self.s.overshoot
        for x, y in ((6.0 * k, cap + ov - H), (self.W - 2 * w - gap - 4.0 * k, -ov), (self.W - w - 4.0 * k, -ov)):
            self.ringlet(g, x, x + w, y, y + H, v, h)
        return self.lean(g, cap / 2)

    def cent(self) -> GlyphCanvas:
        """A c with a stroke that stops at its curves, like that of the dollar."""
        g, xh, w = self.p.canvas(), float(self.s.x_height), self.s.v_stem * 0.32 + 2.0
        g.rect(self.c - w, xh - self.s.h_stem * 0.6, self.c + w, xh + 90.0)
        g.rect(self.c - w, -90.0, self.c + w, self.s.h_stem * 0.6)
        self.lean(g, xh / 2)
        out = self.glyphs["c"].copy()
        out.merge(g)
        return out

    def yen(self) -> GlyphCanvas:
        """A Y with two bars, whose edges keep clear of the corners where its arms join and where its foot begins."""
        g = self.glyphs["Y"].copy()
        corners = [cmd[-1][1] for c in weld(g.contours) for cmd in c if len(cmd) > 1]
        for part in (0.430, 0.252):
            heights = [self.cap * (part + d) for d in (0.0, 0.008, -0.008, 0.016, -0.016, 0.024, -0.024)]
            y = max(heights, key=lambda y: min(12.0, *(abs(abs(y - q) - self.line / 2) for q in corners)))
            xs = level_crossings(g, y)
            x = (xs[0] + xs[-1]) / 2
            g.rect(x - 164 * self.k, y - self.line / 2, x + 164 * self.k, y + self.line / 2)
        return g

    def currency(self) -> GlyphCanvas:
        """¤: a ring with four rays."""
        g, y, t = self.p.canvas(), self.cap / 2, self.line
        r, reach = 150.0 * self.k, 218.0 * self.k
        for sx in (-1, 1):
            for sy in (-1, 1):
                g.capsule((self.c + sx * r * 0.74, y + sy * r * 0.74), (self.c + sx * reach, y + sy * reach), t, cap="soft")
        self.ringlet(g, self.c - r - t / 2, self.c + r + t / 2, y - r - t / 2, y + r + t / 2, t, t)
        return g

    def guillemet(self, sign: int) -> GlyphCanvas:
        g, y, half = self.p.canvas(), self.s.op_mid, 66.0 * self.k
        tip, back = self.c + sign * half, self.c - sign * half
        g.strokes([((back, y + 140), (tip, y)), ((back, y - 140), (tip, y))], self.p.h * 0.90)
        return g

    def on_the_line(self, name: str) -> GlyphCanvas:
        """The quote where the comma stands."""
        g, comma = self.glyphs[name].copy(), self.glyphs["comma"].bounds()
        x0, y0, x1, _ = g.bounds()
        g.translate((comma[0] + comma[2] - x0 - x1) / 2, comma[1] - y0)
        return g

    def logicalnot(self) -> GlyphCanvas:
        g, y, t = self.p.canvas(), self.s.op_mid + 40.0, self.line
        g.rect(self.s.left + 18.0, y - t / 2, self.s.right - 18.0, y + t / 2)
        g.rect(self.s.right - 18.0 - t * 1.04, y - 170.0, self.s.right - 18.0, y + t / 2)
        return g

    def brokenbar(self) -> GlyphCanvas:
        x0, y0, x1, y1 = self.glyphs["bar"].bounds()
        g, y = self.p.canvas(), (y0 + y1) / 2
        g.rect(x0, y0, x1, y - 62.0)
        g.rect(x0, y + 62.0, x1, y1)
        return g

    # ---- marks ---------------------------------------------------------------------------

    def mark(self, name: str, base: str) -> GlyphCanvas:
        """The mark of an accented letter, without the letter."""
        g = self.p.canvas()
        g.contours = self.glyphs[name].copy().contours[len(self.glyphs[base].contours):]
        return g

    def alone(self, name: str, base: str) -> GlyphCanvas:
        g = self.mark(name, base)
        x0, _, x1, _ = g.bounds()
        g.translate(self.c - (x0 + x1) / 2, 0.0)
        return g

    def under_the_roof(self, mark: GlyphCanvas, low: float) -> GlyphCanvas:
        """A mark pushed up under the highest line a mark may reach, and flattened if it would come down below `low`."""
        _, y0, _, y1 = mark.bounds()
        k = min(1.0, (ROOF - low) / (y1 - y0))
        mark.scale(1.0, k)
        mark.translate(0.0, ROOF - y1 * k)
        return mark

    def taller(self, name: str, dy: float) -> GlyphCanvas:
        """A letter that is one straight stem, with the stem made longer by dy."""
        g, half, dx = self.glyphs[name].copy(), self.s.x_height / 2, dy * self.s.slant_tan
        move = lambda q: (q[0] + dx, q[1] + dy) if q[1] > half else q  # noqa: E731
        g.contours = [[(cmd[0], *map(move, cmd[1:])) for cmd in k] for k in g.contours]
        return g

    def lacute(self) -> GlyphCanvas:
        """ĺ : an l short enough for an acute to stand on it. A loop would close, so there it is an i of that height."""
        s, l, top = self.s, self.glyphs["l"], self.cap + 6.0
        if looped(s, l):
            g = self.taller("dotlessi", top - self.glyphs["dotlessi"].bounds()[3])
            g.translate(l.bounds()[0] - g.bounds()[0] + 14.0, 0.0)
        else:
            g = self.own(replace(s, asc_height=round(top - (l.bounds()[3] - s.asc_height))))["l"]
        y = g.bounds()[3]
        mark = self.under_the_roof(self.mark("iacute", "dotlessi"), y + 34.0)
        xs, (x0, y0, x1, _) = level_crossings(g, y - 60.0), mark.bounds()
        slant = self.s.slant_tan * (y0 + 40.0 - y + 60.0)
        mark.translate((xs[0] + xs[-1]) / 2 + slant - (x0 + x1) / 2 + 12.0, 0.0)
        g.merge(mark)
        return g

    def toned(self, tone: str, base: str) -> GlyphCanvas:
        """ü with one of the tones of Pinyin over its dots."""
        g, dots = self.glyphs["udieresis"].copy(), self.mark("udieresis", "u")
        x0, _, x1, y1 = dots.bounds()
        mark = self.under_the_roof(self.mark(tone, base), y1 + 30.0)
        a0, a1, b0, _ = mark.bounds()
        g.merge(mark, dx=(x0 + x1) / 2 - (a0 + b0) / 2 + self.s.slant_tan * (a1 - y1 + 80.0))
        return g

    def fitted(self) -> dict[str, GlyphCanvas]:
        """The accented capitals whose mark would rise above the roof or all but touch the letter. It is made to fit in between."""
        out = {}
        for _, name, base, _, upper in DIACRITIC_SPECS:
            if name not in LOFTY and upper:
                mark, low = self.mark(name, base), self.glyphs[base].bounds()[3] + 16.0
                _, y0, _, y1 = mark.bounds()
                if y1 > ROOF + 1.0 or self.cap < y0 < low:
                    out[name] = self.glyphs[base].copy()
                    out[name].merge(self.under_the_roof(mark, low))
        return out

    def all(self) -> dict[str, GlyphCanvas]:
        return {
            **self.fitted(),
            "exclamdown": upside_down(self.glyphs["exclam"], self.s), "cent": self.cent(), "currency": self.currency(), "yen": self.yen(),
            "brokenbar": self.brokenbar(), "copyright": self.in_ring("C"), "registered": self.in_ring("R"), "trademark": self.trademark(),
            "ordfeminine": self.ordinal("a"), "ordmasculine": self.ordinal("o"), "logicalnot": self.logicalnot(),
            "onesuperior": self.superior("figures", "one"), "twosuperior": self.superior("figures", "two"), "threesuperior": self.superior("figures", "three"),
            "onequarter": self.fraction("one", "four"), "onehalf": self.fraction("one", "two"), "threequarters": self.fraction("three", "four"),
            "quotesinglbase": self.on_the_line("quoteright"), "quotedblbase": self.on_the_line("quotedblright"),
            "dagger": self.dagger(False), "daggerdbl": self.dagger(True), "paragraph": self.paragraph(), "perthousand": self.perthousand(),
            "guilsinglleft": self.guillemet(-1), "guilsinglright": self.guillemet(1),
            "dieresis": self.alone("odieresis", "o"), "macron": self.alone("omacron", "o"), "acute": self.alone("oacute", "o"), "cedilla": self.alone("ccedilla", "c"),
            "lacute": self.lacute(), "uni01D6": self.toned("umacron", "u"), "uni01D8": self.toned("uacute", "u"),
            "uni01DA": self.toned("uni01D4", "u"), "uni01DC": self.toned("ugrave", "u"),
        }


def _width(c: list) -> float:
    xs = [q[0] for cmd in c for q in cmd[1:]]
    return max(xs) - min(xs)
