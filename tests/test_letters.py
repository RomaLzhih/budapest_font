"""Rules the letters of both members keep: spacing, rhythm, clean outlines, and strokes that hold at text size."""

from __future__ import annotations

import pytest
from fontTools.ttLib import TTFont

from grandmono.builder import assemble_glyphs
from grandmono.clipping import level_crossings
from grandmono.drawing import GlyphCanvas
from grandmono.metrics import MEMBERS
from helpers import STYLE_KEYS, contours, level_strokes, light_lines, sb, width
from qa import cell_overflow, facet_runs

LETTERS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
both_members = pytest.mark.parametrize("member", ["budapest", "prague"])
upright = pytest.mark.parametrize("key", ["Regular", "Bold"])
every_style = pytest.mark.parametrize("key", STYLE_KEYS)


@both_members
@upright
def test_sidebearings_and_rhythm(request, member, key):
    f, low = TTFont(request.getfixturevalue(member + "_lite")[key]), (24 if key == "Bold" else 30)
    bad = [ch for ch in LETTERS if min(sb(f, ch)) < low or abs(sb(f, ch)[0] - sb(f, ch)[1]) > 36]
    assert bad == []
    # A letter much narrower than its cell looks like a space in the middle of a word.
    assert [ch for ch in "iltfrI1" if width(f, ch) < 380] == []
    assert width(f, "j") >= {"budapest": 300, "prague": 340}[member]
    assert 0.85 <= width(f, "g") / width(f, "a") <= 1.20


@both_members
@pytest.mark.parametrize("key", ["Italic", "BoldItalic"])
def test_narrow_italic_letters_fill_their_cell(request, member, key):
    """In the first drafts of the italics "alikes" and "Slip" read as "al ikes" and "Sl ip"."""
    f = TTFont(request.getfixturevalue(member + "_lite")[key])
    assert {ch: (width(f, ch), sb(f, ch)) for ch in "ilt" if width(f, ch) < 298 or max(sb(f, ch)) > 180} == {}


@both_members
@upright
def test_ascii_stays_in_cell(request, member, key):
    f = TTFont(request.getfixturevalue(member + "_lite")[key])
    cm = f.getBestCmap()
    assert cell_overflow(f, [cm[cp] for cp in range(0x21, 0x7F)]) == []


@both_members
@every_style
def test_no_facets(request, member, key):
    f = TTFont(request.getfixturevalue(member + "_lite")[key])
    assert facet_runs(f, f.getGlyphOrder()) == []


# Pixels per em in the author's terminal: Ghostty at 10 pt on a 3840x2160 screen
# at scale 1.5 with a text-scaling factor of 1.23 (177 dpi).
AUTHOR_TERMINAL_PPEM = 24.58


@both_members
@every_style
def test_level_strokes_hold_in_the_authors_terminal(request, member, key):
    """A level stroke near 1.5 px is one solid row of pixels and one half-lit row.

    Grayscale antialiasing on a dark theme shows that as a dim, frayed stroke next to solid
    stems. Prague's first level strokes (62 units) were 1.5 px here. They must stay at 1.75 px or more.
    """
    strokes = level_strokes(request.getfixturevalue(member + "_lite")[key])
    assert {ch: t for ch, t in strokes.items() if t * AUTHOR_TERMINAL_PPEM / 1000 < 1.75} == {}


# One outline each, so nothing can come apart: hinting puts the edge of the J between two pixels,
# and dulls the tip of the white in a loop.
NOT_A_SEAM = {("Regular", "J", 56)} | {("BoldItalic", ch, 52) for ch in "bhkl"}


@both_members
@every_style
def test_no_light_line_where_a_stem_turns_into_a_curve(request, member, key):
    """A stem and the curve it turns into are one outline.

    The first Bold n and h of the calling card were an arch and a stem that only just met. FreeType's
    auto-hinter moves every edge by itself (the fonts carry no bytecode), so at 56 px a light
    line ran across the right shoulder.
    """
    found = light_lines(request.getfixturevalue(member + "_lite")[key], "abdfghjklmnpqrtuyzBCDGJOPQRSUYZ235679ńß", (44, 52, 56, 60, 68))
    assert [(ch, px) for ch, px in found if member != "budapest" or (key, ch, px) not in NOT_A_SEAM] == []


@both_members
@every_style
def test_alternates(request, member, key):
    """Slashed zero as ss01, the other zero as ss02; the other g as ss03, in the upright only."""
    g = TTFont(request.getfixturevalue(member + "_lite")[key])["glyf"]
    assert g["zero"] != g["zero.ss01"] and g["zero"] != g["zero.ss02"] and g["zero.ss01"] != g["zero.ss02"]
    assert (g["g"] == g["g.ss03"]) == ("Italic" in key)


@both_members
@every_style
def test_slash_of_the_zero_ends_inside_the_ring(member, key):
    glyphs, _ = assemble_glyphs(MEMBERS[member][key])
    straight = lambda contour: all(cmd[0] != "C" for cmd in contour)  # noqa: E731
    slash, *ring = sorted(glyphs["zero.ss01"].contours, key=straight, reverse=True)
    corners = {cmd[-1] for cmd in slash if cmd[0] != "Z"}
    assert straight(slash) and len(corners) == 4 and len(ring) == 2
    for x, y in corners:  # an odd number of edges to the left: in the ink
        assert sum(edge < x for edge in level_crossings(_part(ring), y)) % 2 == 1


@both_members
@every_style
def test_or_equal_keeps_a_gap(request, member, key):
    """The angle of <= and >= stays 48 units clear of the bar."""
    f = TTFont(request.getfixturevalue(member + "_lite")[key])
    for name in ("lessequal", "greaterequal", "less_equal.liga", "greater_equal.liga"):
        spans = sorted((min(y for _, y in pts), max(y for _, y in pts)) for pts, _ in contours(f, name))
        assert spans[1][0] - spans[0][1] >= 90, name


def _part(contours) -> GlyphCanvas:
    g = GlyphCanvas(600)
    g.contours = list(contours)
    return g


def _with_mark(member, key):
    """A function that takes an accented letter and its base: (the base, what was added to it)."""
    glyphs, _ = assemble_glyphs(MEMBERS[member][key])
    return lambda name, base: (glyphs[base], _part(glyphs[name].contours[len(glyphs[base].contours):]))


@both_members
@every_style
def test_bars_run_through_the_stem(member, key):
    """The bars of Ł ł Đ đ used to lie where the first design had its stems."""
    split = _with_mark(member, key)
    for name, base in (("Lslash", "L"), ("lslash", "l"), ("Dcroat", "D"), ("dcroat", "d")):
        letter, bar = split(name, base)
        x0, y0, x1, y1 = bar.bounds()
        left, right = level_crossings(letter, (y0 + y1) / 2)[:2]
        assert x0 <= left - 30 and x1 >= right + 15 and 0 < x0 and x1 < 600, name


@both_members
@every_style
def test_marks_follow_their_letter(member, key):
    split = _with_mark(member, key)
    # the caron of d stays clear of the ascender
    letter, caron = split("dcaron", "d")
    x0, y0, x1, y1 = caron.bounds()
    assert 0 < x0 and x1 <= level_crossings(letter, (y0 + y1) / 2)[0] - 20
    # an ogonek grows out of a foot; it does not hang between two of them
    for name, base in (("Aogonek", "A"), ("aogonek", "a"), ("Eogonek", "E"), ("eogonek", "e")):
        letter, ogonek = split(name, base)
        a, b = level_crossings(ogonek, 16.0)[:2]
        ink = [level_crossings(_part([contour]), 16.0) for contour in letter.contours]  # outline by outline: they overlap
        assert any(p - 5 <= a and b <= q + 5 for xs in ink for p, q in zip(xs[::2], xs[1::2])), name
