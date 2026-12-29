"""Glyphs the shared modules cannot draw for this member: its marks, the sharp s, <= >= and ~>, the section sign, pi, and the pairs && and ??."""

from __future__ import annotations

from budapest.drawing import GlyphCanvas
from budapest.glyphs.latin_ext import DIACRITIC_SPECS
from budapest.metrics import StyleConfig
from budapest.plaque.kit import SPURS, Graver, level_width, spur


# Where the marks below a letter are rooted in its foot: x in the upright, x in the italic.
_CEDILLA = {"C": (314, 262), "S": (304, 254), "T": (300, 188), "c": (326, 286), "s": (300, 246), "t": (377, 279)}
_OGONEK = {"A": (506, 510), "E": (502, 456), "a": (498, 455), "e": (387, 342)}


def _lean(g: GlyphCanvas, s: StyleConfig, pivot_y: float) -> GlyphCanvas:
    if s.is_italic:
        g.shear(s.italic_angle, pivot_y=pivot_y)
    return g


def _mark(p: Graver, kind: str, base: str, upper: bool) -> GlyphCanvas:
    """caron, circumflex and ring above the letter; the cedilla and the ogonek below it, rooted inside its foot."""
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
    # the shift of the shared marks in the italic: letters lean, so their tops stand further right
    c = p.c + (0.0 if not s.is_italic else 34.0 if upper else 24.0)
    low = (p.cap if upper else p.xh) + 40.0
    if kind == "ring":
        r, t = pick(68.0, 72.0) if upper else pick(76.0, 82.0), p.h * pick(0.44, 0.40)
        g.ring(c, low - 8 + r, r, r, t, t, k=0.58)
        return g
    dx, dy, t = 104.0, 54.0 if upper else 76.0, p.h * pick(0.72, 0.66)
    half = level_width((0, 0), (dy, dx), t) / 2  # half the thickness of the slanted strokes, measured upright
    ends, tip = (low + half + dy, low + half) if kind == "caron" else (low + half, low + half + dy)
    g.strokes([((c - dx, ends), (c, tip)), ((c + dx, ends), (c, tip))], t)
    return _lean(g, s, low + half + dy / 2)


def build_marked_letters(s: StyleConfig, base: dict[str, GlyphCanvas]) -> dict[str, GlyphCanvas]:
    p = Graver(s)
    out: dict[str, GlyphCanvas] = {}
    for _, name, letter, kind, upper in DIACRITIC_SPECS:
        if kind in ("caron", "circumflex", "ring", "cedilla", "ogonek"):
            g = base[letter].copy()
            g.merge(_mark(p, kind, letter, upper))
            out[name] = g

    # t with caron: a stroke beside the stem, as Czech typography writes it
    g = base["t"].copy()
    x = p.c + (82.0 if not s.is_italic else 124.0)
    g.polygon([(x, 604), (x + 40, 604), (x + p.pick(92, 104), 788), (x + 6, 788)])
    out["tcaron"] = g
    return out


def pair(g: GlyphCanvas, gap: float = 44.0) -> GlyphCanvas:
    """&& and ??: two copies `gap` apart across two cells. These glyphs fill their cell, so they cannot move as close as the shared pairs do."""
    adv, (x0, _, x1, _) = g.width, g.bounds()
    dx = max(0.0, (adv - (x1 - x0) - gap) / 2)
    out = GlyphCanvas(adv)
    out.merge(g, dx=dx - adv)
    out.merge(g, dx=-dx)
    return out


def sharp_s(s: StyleConfig) -> GlyphCanvas:
    """A long s and two bowls that meet at the waist."""
    p = Graver(s)
    g, pick, c = p.canvas(), p.pick, p.c
    v, h = p.v * 0.98, p.h * 0.98
    x, r1, r2 = p.stem_x + 8 + v / 2, pick(486.0, 500.0) - v / 2, pick(548.0, 557.0) - v / 2
    top, waist, end, bar = p.asc + 8 - h / 2, 428.0, pick(c - 56, c - 30), h * 0.92
    p.trace(g, [
        (x, 0, 90, v), (x, 572, 90, v), (c - 24, top, 0, h), (r1, 604, -90, v), (c + 13, waist, 180, bar), (end, waist, 180, bar),
    ], head=SPURS)
    y0, y1, t = waist - bar / 2, waist + bar / 2, (v + h) / 2 * 1.02
    tip = p.end("bl", pick(c - 80, c - 56), pick(54.0, 66.0), False, 0.94)
    p.band(
        g,
        [(end, y1, 0), (c + 31, y1, 0), (r2 + v / 2, 208, -90), (c + 20, -p.ov, 180), tip[0]],
        [(end, y0, 0), (c + 27, y0, 0), (r2 - v / 2, 206, -90), (c + 18, h - p.ov, 180), tip[1]],
        fit=[(1, 1, t), (2, 2, t)], spur_end=2,
    )
    return _lean(g, s, p.xh / 2)


def or_equal(s: StyleConfig, cells: int = 1) -> tuple[GlyphCanvas, GlyphCanvas]:
    """Less-or-equal and greater-or-equal, or the ligatures <= and >= if two cells wide.

    The shared ones let the angle run into its bar. Here a gap stays open between them.
    """
    p = Graver(s)
    W, t, bar, gap = p.W * cells, p.h * 0.96, p.h * 0.95, 48.0
    half = (p.W / 2 - s.lsb - 24) if cells == 1 else 270.0 * p.W / 600
    low, high = s.op_mid - p.pick(280.0, 300.0), s.op_mid + p.pick(280.0, 300.0)
    middle, rise = (low + bar + gap + high) / 2, 170.0
    for _ in range(6):  # half the height between the middles of the strokes; how thick they are upright depends on their slope
        rise = high - middle - level_width((0, 0), (rise, 2 * half), t) / 2
    out = []
    for side in (-1, 1):  # the side the tip points to
        g, x, tip = p.canvas(), W / 2 - side * half, W / 2 + side * half
        g.strokes([((x, middle + rise), (tip, middle)), ((x, middle - rise), (tip, middle))], t)
        g.rect(W / 2 - half, low, W / 2 + half, low + bar)
        g.translate(p.W - W, 0.0)
        out.append(g)
    return out[0], out[1]


def wave_arrow(s: StyleConfig) -> GlyphCanvas:
    """The ligature ~>: a wave from crest to crest that runs into the head of the other arrows."""
    p = Graver(s)
    g, om, W, t, size = p.canvas(), s.op_mid, 2 * p.W, p.h * 0.93, 198.0
    x, tip = s.lsb + 8, W - s.lsb - 14
    span = tip - 46 - x
    p.trace(g, [
        (x, om - 34, 46, t), (x + span * 0.150, om + 32, 0, t), (x + span * 0.465, om - 30, 0, t),
        (x + span * 0.780, om + 32, 0, t), (x + span, om, -14, t),
    ], square=1.0)
    g.strokes([((tip - size * 1.05, om + size), (tip, om)), ((tip - size * 1.05, om - size), (tip, om))], p.h * 0.98)
    g.translate(p.W - W, 0.0)
    return g


def section(s: StyleConfig) -> GlyphCanvas:
    """Two S's hooked into each other: one stroke, and the same stroke turned upside down."""
    p = Graver(s)
    g, c, w, t = p.canvas(), p.c, p.v * p.pick(0.80, 0.70), p.h * p.pick(0.82, 0.70)
    p.trace(g, [
        (c + 153, 636, 152, t), (c + 5, 734 - t / 2, 180, t), (c - 162, 590, -90, w), (c, 456, -20, w),
        (c + 162, 322, -90, w), (c, 164, 160, w),
    ], cut_start=True)
    turned = g.copy()
    turned.rotate(180, c, 310)
    g.merge(turned)
    return g


def pi(s: StyleConfig) -> GlyphCanvas:
    p = Graver(s)
    g, v, h, xh = p.canvas(), p.v * 0.94, p.h * 0.98, p.xh
    p.bar(g, 47, p.W - 47, xh - h, xh, (spur(), None))
    p.stem(g, 128, 128 + v, 0, xh - h / 2, (spur(), spur()))
    x, tip = p.W - 128 - v, p.end("br", p.W - 42, p.pick(54.0, 62.0), False)
    p.band(
        g,
        [(x, xh - h / 2, -90), (x, 140, -90), (x + v + 3, -p.ov, 0), tip[0]],
        [(x + v, xh - h / 2, -90), (x + v, 134, -90), (x + v + 20, h - p.ov, 0), tip[1]],
        spur_end=2,
    )
    return g
