"""Spacing, rhythm, joints and signature forms of the Plaque member."""

from __future__ import annotations

import pytest
from fontTools.ttLib import TTFont

from helpers import light_lines, sb, width
from qa import cell_overflow, facet_runs

STYLES = ["Regular", "Bold", "Italic", "BoldItalic"]
LETTERS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"


@pytest.mark.parametrize("key", ["Regular", "Bold"])
def test_sidebearings_and_rhythm(plaque_lite, key):
    f, low = TTFont(plaque_lite[key]), (24 if key == "Bold" else 30)
    bad = [ch for ch in LETTERS if min(sb(f, ch)) < low or abs(sb(f, ch)[0] - sb(f, ch)[1]) > 36]
    assert bad == []
    # A letter much narrower than its cell looks like a space in the middle of a word.
    assert all(width(f, ch) >= 380 for ch in "iltfrI1") and width(f, "j") >= 300
    assert 0.85 <= width(f, "g") / width(f, "a") <= 1.20


@pytest.mark.parametrize("key", ["Regular", "Bold"])
def test_ascii_stays_in_cell(plaque_lite, key):
    f = TTFont(plaque_lite[key])
    cm = f.getBestCmap()
    assert cell_overflow(f, [cm[cp] for cp in range(0x21, 0x7F)]) == []


@pytest.mark.parametrize("key", STYLES)
def test_no_facets(plaque_lite, key):
    f = TTFont(plaque_lite[key])
    assert facet_runs(f, f.getGlyphOrder()) == []


@pytest.mark.parametrize("key", STYLES)
def test_no_light_line_where_a_stem_turns_into_a_curve(plaque_lite, key):
    """A stem and the curve it turns into are one outline.

    The first Bold n and h of this design were an arch and a stem that only just met. FreeType's
    auto-hinter moves every edge by itself (the fonts carry no bytecode), so at 56 px a light
    line ran across the right shoulder.
    """
    assert light_lines(plaque_lite[key], "abdfghjkmnpqrtuyzJRUYZ2457ńß", (44, 52, 56, 60, 68)) == []


def contours(font, name):
    """[(points, on-curve flags)] of a glyph."""
    coords, ends, flags = font["glyf"][name].getCoordinates(font["glyf"])
    starts = [0] + [e + 1 for e in ends[:-1]]
    return [(list(coords[a:e + 1]), [flags[k] & 1 for k in range(a, e + 1)]) for a, e in zip(starts, ends)]


@pytest.mark.parametrize("key", STYLES)
def test_five_is_one_outline(plaque_lite, key):
    """Its stem and its bowl used to be two, and a small tooth stuck out at the foot of the stem."""
    assert len(contours(TTFont(plaque_lite[key]), "five")) == 1


@pytest.mark.parametrize("key", STYLES)
def test_or_equal_keeps_a_gap(plaque_lite, key):
    """The angle of <= and >= stays 48 units clear of the bar; in the shared drawing they touch."""
    f = TTFont(plaque_lite[key])
    for name in ("lessequal", "greaterequal", "less_equal.liga", "greater_equal.liga"):
        spans = sorted((min(y for _, y in pts), max(y for _, y in pts)) for pts, _ in contours(f, name))
        assert spans[1][0] - spans[0][1] >= 90, name


@pytest.mark.parametrize("key", STYLES)
def test_dots_are_square(plaque_lite, key):
    f = TTFont(plaque_lite[key])
    for name in ("period", "colon", "i", "j", "odieresis"):
        assert any(len(pts) == 4 and all(on) for pts, on in contours(f, name)), name


@pytest.mark.parametrize("key", STYLES)
def test_alternates(plaque_lite, key):
    """Bar zero by default, slashed as ss01, lozenge as ss02; two-story g as ss03, in the upright only."""
    g = TTFont(plaque_lite[key])["glyf"]
    assert g["zero"] != g["zero.ss01"] and g["zero"] != g["zero.ss02"] and g["zero.ss01"] != g["zero.ss02"]
    assert (g["g"] == g["g.ss03"]) == ("Italic" in key)
