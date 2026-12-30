"""What makes Copenhagen Copenhagen: Nordic fairy-tale Half-Uncial arches and Andersen papercut
beaks, curved swan-neck d, flat-roofed closed-eye open-scroll g, wide-eaves curved E, spire-topped
curved t, doorway-curved h, double-arch castle M, and sparkling North Star dots & zero.
"""

from __future__ import annotations

import math
import string
from functools import lru_cache

import pytest
from fontTools.ttLib import TTFont

from grandmono.builder import assemble_glyphs
from grandmono.clipping import level_crossings, segments
from grandmono.drawing import GlyphCanvas, _contour_signed_area
from grandmono.metrics import COPENHAGEN_STYLES
from grandmono.weld import _at, _slope, weld
from helpers import STYLE_KEYS, contours, counters

every_style = pytest.mark.parametrize("key", STYLE_KEYS)
upright = pytest.mark.parametrize("key", ["Regular", "Bold"])


@every_style
def test_zero_has_north_star_and_ss02_has_crescent(copenhagen_lite, key):
    """Default 0 holds an 8-vertex 4-point Nordic North Star; ss02 holds a curved crescent moon."""
    f = TTFont(copenhagen_lite[key])
    star_pts, star_on = min(contours(f, "zero"), key=lambda c: max(y for _, y in c[0]) - min(y for _, y in c[0]))
    assert len(star_pts) == 8 and all(star_on), (key, len(star_pts))
    moon_pts, moon_on = min(contours(f, "zero.ss02"), key=lambda c: max(y for _, y in c[0]) - min(y for _, y in c[0]))
    assert not all(moon_on), (key, "ss02 crescent moon must be curved")


@every_style
def test_nordic_star_dots_and_asterisk(copenhagen_lite, key):
    """Dots on i, j, period, colon, ellipsis and the asterisk are 8-vertex 4-point Nordic stars."""
    f = TTFont(copenhagen_lite[key])
    for name, count in (("i", 1), ("j", 1), ("period", 1), ("colon", 2), ("ellipsis", 3), ("asterisk", 1)):
        stars = [pts for pts, on in contours(f, name) if len(pts) == 8 and all(on)]
        assert len(stars) >= count, (key, name, len(stars))


@upright
def test_uncial_double_arch_M(key):
    """Capital M has two curved Uncial castle arches flanking a central pillar (three legs at baseline)."""
    g = assemble_glyphs(COPENHAGEN_STYLES[key])[0]["M"]
    crossings = level_crossings(g, 200.0)
    assert len(crossings) == 6, (key, crossings)


@upright
def test_uncial_curved_swan_d(key):
    """Lowercase d rises into a curved Uncial swan-neck sweeping left above the bowl."""
    g = assemble_glyphs(COPENHAGEN_STYLES[key])[0]["d"]
    low_xs = level_crossings(g, 260.0)
    top_xs = level_crossings(g, 800.0)
    assert low_xs and top_xs and min(top_xs) < (low_xs[0] + low_xs[-1]) * 0.5, (key, low_xs, top_xs)


@every_style
def test_fairy_tale_g_has_closed_eye_and_open_scroll(copenhagen_lite, key):
    """Default g keeps a closed circular upper bowl (so it never reads as 5) with an open lower scroll."""
    ys = counters(copenhagen_lite[key], "g")
    assert any(y > 200 for y in ys), (key, ys)
    assert not any(y < 0 for y in ys), (key, ys)


@every_style
def test_curved_uncial_E_is_wide_open(key):
    """Capital E is a curved Uncial back with a proud horizontal center tongue."""
    from grandmono.weld import weld
    g = assemble_glyphs(COPENHAGEN_STYLES[key])[0]["E"].copy()
    g.contours = weld(g.contours)
    mid_xs = level_crossings(g, 359.0)
    assert len(mid_xs) == 2 and mid_xs[-1] - mid_xs[0] > 400, (key, mid_xs)


# ---- made for sharp screens

PIXEL = 1000 / 26  # at 13 pt on a Retina screen an em is 26 pixels
SIGNS = [ch for ch in map(chr, range(0x21, 0x7F))]


@lru_cache(maxsize=None)
def _letters(key: str) -> dict[str, GlyphCanvas]:
    """Every sign of ASCII and a few more, each with one border around its ink, as the font has it."""
    glyphs, cmap = assemble_glyphs(COPENHAGEN_STYLES[key])
    out = {}
    for ch in [*SIGNS, *"ßåÅ"]:
        out[ch] = glyphs[cmap[ord(ch)]].copy()
        out[ch].contours = weld(out[ch].contours)
    return out


def _heights(g: GlyphCanvas) -> tuple[float, float]:
    ys = [_at(seg, i / 24)[1] for c in g.contours for seg in segments(c) for i in range(25)]
    return min(ys), max(ys)


@every_style
def test_letters_fill_whole_rows_of_pixels(key):
    """538, 731 and 846 units are 14, 19 and 22 pixels, 231 below the line is 6. Flat tops and round ones end in the same row.

    In the first draft flat tops lay at 532 and 718, round ones at 546 and 732, and feet 8 to 15 units under the line:
    a dim row of pixels ran along under every word.
    """
    ends = {ch: _heights(g) for ch, g in _letters(key).items()}
    for letters, top in (("aceosvwxyz", 538), ("ABCDEGIJMOPQRSTVWXYZ0123456789", 731), ("df", 846)):
        assert {ch: ends[ch][1] for ch in letters if abs(ends[ch][1] - top) > 1} == {}
    for letters, top in (("gmnpqru", 538), ("HKLNU", 731), ("bhkl", 846)):  # the tip of a beak rises a little above the row
        assert {ch: ends[ch][1] for ch in letters if not top <= ends[ch][1] <= top + 9} == {}
    assert {ch: ends[ch][0] for ch in "iklmnrvwxzABDFHIKLMNPRTVWXYZ1247" if abs(ends[ch][0]) > 0.5} == {}
    assert {ch: ends[ch][0] for ch in "gjpqy" if abs(ends[ch][0] + 231) > 1} == {}


@every_style
def test_bars_lie_on_the_rows_of_pixels(key):
    """One edge of the bar of e and of the tongue of E runs between two rows, so that they light one row fully, not two by half."""
    for ch, x, between in (("e", 300.0, (150, 420)), ("E", 400.0, (250, 500))):
        edges = [[_at(seg, i / 40) for i in range(41)] for c in _letters(key)[ch].contours for seg in segments(c)]
        met = [a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for e in edges for a, b in zip(e, e[1:]) if (a[0] <= x) != (b[0] <= x)]
        bar = [y for y in met if between[0] < y < between[1]]
        assert len(bar) == 2 and min(abs(y - round(y / PIXEL) * PIXEL) for y in bar) < 2.5, (ch, bar)


@every_style
def test_every_letter_is_one_piece(key):
    """The tail of g ran over itself in the first draft: the shoulder broke into three pieces that only just touched."""
    pieces = {ch: sum(_contour_signed_area(c) < 0 for c in _letters(key)[ch].contours) for ch in [*string.ascii_letters, *string.digits, *"&@#$ß"]}
    assert {ch: n for ch, n in pieces.items() if n != (2 if ch in "ij0" else 1)} == {}


@every_style
def test_curves_run_on_without_an_elbow(key):
    """Where an edge goes on past a node it keeps its direction. A turn of a few degrees in one spot shows in every headline."""
    elbows = {}
    for ch, g in _letters(key).items():
        for c in g.contours:
            segs = list(segments(c))
            for a, b in zip(segs, segs[1:] + segs[:1]):
                if len(a) == len(b) == 2:
                    continue
                (x0, y0), (x1, y1) = _slope(a, 1.0), _slope(b, 0.0)
                turn = abs(math.degrees(math.atan2(x0 * y1 - y0 * x1, x0 * x1 + y0 * y1)))
                if 1.5 < turn < 12:
                    elbows.setdefault(ch, []).append((round(turn, 1), *(round(v) for v in a[-1])))
    assert elbows == {}


@every_style
def test_feet_of_m_stand_apart(key):
    """The gap between two feet is wider than a pixel. At 32 units the first two feet ran into each other at 13 pt."""
    xs = level_crossings(_letters(key)["m"], 4.0)
    gaps = [b - a for a, b in zip(xs[1::2], xs[2::2])]
    assert len(gaps) == 2 and min(gaps) > 1.3 * PIXEL, gaps


@every_style
def test_small_marks_are_large_enough(key):
    """The ring of å stays open and the star of the period stays bright at 13 pt."""
    ring = min(area for c in _letters(key)["å"].contours if (area := _contour_signed_area(c)) > 0)
    assert ring > 2.5 * PIXEL**2
    low, high = _heights(_letters(key)["."])
    assert high - low >= 4 * PIXEL - 1
