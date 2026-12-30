"""Budapest letters beyond the basic alphabet: æ œ Æ Œ, the capital sharp s, and the pound sign.

Two letters share one cell here, so their strokes are as thin as those of m, and the upright in the
middle belongs to both of them.
"""

from __future__ import annotations

from dataclasses import replace

from grandmono.budapest.italic import Quill
from grandmono.budapest.kit import Cutter
from grandmono.budapest.lowercase import round_e
from grandmono.budapest.uppercase import WAIST
from grandmono.drawing import GlyphCanvas
from grandmono.edges import level_width
from grandmono.glyphs.cursive import build_joined, slanted
from grandmono.glyphs.latin_ext import upside_down
from grandmono.metrics import StyleConfig

THIN = {  # how thick the strokes are where a letter shares its cell or shrinks to a sign: parts of a stem, Regular and Bold
    "ae": (0.86, 0.74), "oe": (0.86, 0.74), "AE": (0.90, 0.78), "OE": (0.92, 0.80),
    **dict.fromkeys(("onesuperior", "twosuperior", "threesuperior", "ordfeminine", "ordmasculine", "cent"), (0.70, 0.68)),
    **dict.fromkeys(("onequarter", "onehalf", "threequarters", "copyright", "registered", "paragraph"), (0.60, 0.59)),
    "trademark": (0.50, 0.46), "perthousand": (0.50, 0.46),
}


def bit(s: StyleConfig, name: str) -> float:
    """Radius of the bit that rounds a glyph: letters with thinner strokes need a finer one."""
    return s.v_stem / 2 * THIN.get(name, (1.0, 1.0))[s.is_bold]


def build_latin(s: StyleConfig, glyphs: dict[str, GlyphCanvas]) -> dict[str, GlyphCanvas]:
    p = Cutter(s)
    capitals = {"AE": _capital_ae(p), "OE": _capital_oe(p), "uni1E9E": _capital_sharp_s(p), "sterling": _pound(p)}
    if s.is_italic:
        slanted(capitals, s, s.cap_height, 10.0)
        fine = _finer(p, s.advance)
        joined = build_joined(Quill(fine), lambda g, xl, xs: _high_a(Cutter(fine), g, xl, xs))
    else:
        joined = {"ae": _ae(p), "oe": _oe(p)}
    return capitals | joined | {"questiondown": upside_down(glyphs["question"], s)}


def _finer(p: Cutter, advance: float) -> StyleConfig:
    """The style with the strokes of æ and œ, in a cell `advance` wide."""
    s = p.s
    return replace(s, advance=advance, v_stem=s.v_stem * p.pick(*THIN["ae"]), h_stem=s.h_stem * p.pick(0.94, 0.84))


def _half(p: Cutter, width: float) -> Cutter:
    """The cutter for a round letter `width` wide that shares its cell with another one."""
    return Cutter(_finer(p, width + 2 * p.round_x))


def _round_half(p: Cutter) -> tuple[Cutter, float, GlyphCanvas]:
    """The cutter of æ and œ, the left edge of both, and the e they share: its left side is the upright in the middle."""
    left = p.pick(40.0, 34.0)
    q = _half(p, 300.0)
    q = _half(p, p.c + q.v / 2 - left)
    e = round_e(q, 12.0)
    e.translate(p.c - q.v / 2 - p.round_x + 1.0, 0.0)  # a hair inside, or its edge shows in the white of the o
    return q, left, e


def _high_a(q: Cutter, g: GlyphCanvas, left: float, xi: float) -> None:
    """The a of æ: its shoulder comes down as the upright, whose left edge is xi, and its bowl runs round into it."""
    v, h, t = q.v, q.h, q.mean * 1.01
    xr, yt, yb = xi + v, q.xh + q.ov, -q.ov
    roof = q.xh * q.pick(0.578, 0.566) + h * 0.46
    c, m = (left + xr) / 2, (roof + yb) / 2
    top, shoulder = q.tip("tl", left + 30, yt, True), q.xh - 146
    q.band(
        g,
        [top[0], (xr - 128, yt, 0), (xr, shoulder, -90), (xr, m - 30, -90)],
        [top[1], (xr - 134, yt - h, 0), (xi, shoulder - 8, -90), (xi, m - 30, -90)],
        fit=[(1, 1, t)],
    )
    q.band(
        g,
        [(xi + 30, roof, 180), (c - 8, roof, 180), (left, m, -90), (c, yb, 0), (xr, m, 90), (xr, m + 30, 90)],
        [(xi + 30, roof - h, 180), (c - 4, roof - h, 180), (left + v, m, -90), (c, yb + h, 0), (xi, m, 90), (xi, m + 30, 90)],
        fit=[(1, 1, t), (2, 2, t), (3, 3, t)],
    )


def _ae(p: Cutter) -> GlyphCanvas:
    g = p.canvas()
    q, left, e = _round_half(p)
    _high_a(q, g, left, p.c - q.v / 2)
    g.merge(e)
    return g


def _oe(p: Cutter) -> GlyphCanvas:
    g = p.canvas()
    q, left, e = _round_half(p)
    p.ring(g, left, p.c + q.v / 2, -p.ov, p.xh + p.ov, q.v, q.h)
    g.merge(e)
    return g


def _arms(p: Cutter, g: GlyphCanvas, x, x0, v, h) -> None:
    """The stem of an E at x and its three arms; the outer ones start at x0."""
    C, arm, m = p.cap, p.W - 38.0, p.cap * WAIST
    p.stem(g, x, x + v, 0, C)
    p.bar(g, x0, arm, C - h, C)
    p.bar(g, x + v / 2, arm, 0, h)
    p.bar(g, x + v / 2, arm - 36, m - h * 0.47, m + h * 0.47)


def _capital_ae(p: Cutter) -> GlyphCanvas:
    """A leg, and an E whose stem is the other leg. The bar of the A lies as low as in A."""
    g, pick, C = p.canvas(), p.pick, p.cap
    v, h = p.v * 1.04 * pick(*THIN["AE"]), p.h * pick(0.97, 0.86)
    x, left, t = pick(276.0, 268.0), pick(30.0, 26.0), v * 0.95
    top = x - pick(10.0, 6.0)  # where the leg starts at the top
    w = level_width((left, 0), (top, C), t)
    g.polygon([(left, 0), (top, C), (top + w, C), (left + w, 0)])
    _arms(p, g, x, top + w / 2, v, h)
    y = C * pick(0.215, 0.200)
    p.bar(g, left + w / 2 + (top - left) * y / C, x + v / 2, y - h * 0.47, y + h * 0.47)
    return g


def _capital_oe(p: Cutter) -> GlyphCanvas:
    """The left half of an O that runs out level into the arms of an E."""
    g, pick, C = p.canvas(), p.pick, p.cap
    v, h = p.v * 1.04 * pick(*THIN["OE"]), p.h * pick(0.97, 0.86)
    left, x, t = pick(36.0, 30.0), pick(300.0, 294.0), (v + h) / 2 * 1.01
    p.band(
        g,
        [(x + v / 2, C, 180), (left + 190, C, 180), (left, C / 2, -90), (left + 190, 0, 0), (x + v / 2, 0, 0)],
        [(x + v / 2, C - h, 180), (left + 190, C - h, 180), (left + v, C / 2, -90), (left + 190, h, 0), (x + v / 2, h, 0)],
        fit=[(1, 1, t), (2, 2, t)],
    )
    _arms(p, g, x, x + v / 2, v, h)
    return g


def _capital_sharp_s(p: Cutter) -> GlyphCanvas:
    """One stroke: up, over the top, back at a slant to the waist, and round the bowl to an end that keeps clear of the stem."""
    g, pick, C, c = p.canvas(), p.pick, p.cap, p.c
    v, h = p.v * pick(1.0, 0.92), p.h * pick(1.0, 0.92)
    L, R, corner, waist = pick(50.0, 40.0), p.W - pick(42.0, 34.0), p.W - pick(66.0, 56.0), pick(422.0, 424.0)
    t, y1, xq = v * 0.95, C - h, pick(262.0, 268.0)  # xq: where the middle of the slanting stroke meets that of the bowl's roof
    w = t
    for _ in range(12):
        k = (corner - w / 2 - xq) / (y1 - (waist - h / 2))
        w = level_width((0, 0), (k, 1), t)
    right = lambda y: corner + k * (y - y1)  # noqa: E731
    low, m, mean = p.tip("bl", L + v + pick(84.0, 74.0), -p.ov, h=h), (waist - p.ov) / 2, (v + h) / 2 * 1.01
    p.band(
        g,
        [(L, 0, 90), (L, C - 176, 90), (L + 166, C, 0), (corner, C, None), (corner, y1, None), (right(waist), waist, None),
         (max(c + 60, right(waist) + 12), waist, 0), (R, m, -90), (c + 24, -p.ov, 180), low[0]],
        [(L + v, 0, 90), (L + v, C - 172, 90), (L + 174, y1, 0), (corner - w, y1, None), (right(waist - h) - w, waist - h, None),
         (c + 56, waist - h, 0), (R - v, m, -90), (c + 20, h - p.ov, 180), low[1]],
        fit=[(1, 1, mean), (6, 5, mean), (7, 6, mean)],
    )
    return g


def _pound(p: Cutter) -> GlyphCanvas:
    """The hook of the f on a level foot."""
    g, pick, C = p.canvas(), p.pick, p.cap
    v, h = p.v, p.h
    x, m, top = pick(178.0, 166.0), C * WAIST, C + p.ov
    tip = p.tip("tr", p.W - pick(70.0, 58.0), top)
    p.band(
        g,
        [(x, h / 2, 90), (x, top - 176, 90), (x + 166, top, 0), tip[0]],
        [(x + v, h / 2, 90), (x + v, top - 172, 90), (x + 174, top - h, 0), tip[1]],
        fit=[(1, 1, p.mean * 1.01)],
    )
    p.bar(g, pick(62.0, 54.0), p.W - pick(58.0, 50.0), 0, h)
    p.bar(g, pick(62.0, 54.0), x + v + pick(150.0, 136.0), m - h * 0.47, m + h * 0.47)
    return g
