"""Technical outline health checks shared by all members (no aesthetic width/contrast handcuffs)."""

from __future__ import annotations

import pytest
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

from grandmono.builder import assemble_glyphs
from grandmono.clipping import level_crossings
from grandmono.drawing import GlyphCanvas
from grandmono.metrics import MEMBERS
from grandmono.weld import weld
from helpers import STYLE_KEYS, contours, white_areas
from qa import facet_runs

every_member = pytest.mark.parametrize("member", list(MEMBERS))
every_style = pytest.mark.parametrize("key", STYLE_KEYS)


@every_member
@every_style
def test_no_facets(request, member, key):
    f = TTFont(request.getfixturevalue(member + "_lite")[key])
    assert facet_runs(f, f.getGlyphOrder()) == []


@every_member
@every_style
def test_glyphs_stay_in_their_line(request, member, key):
    """À stays below hhea.ascent so macOS CoreText does not unexpectedly inflate terminal line height."""
    f = TTFont(request.getfixturevalue(member + "_lite")[key])
    top = f["hhea"].ascent
    assert f["glyf"]["Agrave"].yMax <= top


@every_member
@every_style
def test_no_pinholes(request, member, key):
    """Where strokes overlap no speck of white may stay open. The smallest white that is meant is the ring of Å."""
    path, px = request.getfixturevalue(member + "_lite")[key], 500
    font, found = ImageFont.truetype(str(path), px, layout_engine=ImageFont.Layout.BASIC), {}
    for cp, name in TTFont(path).getBestCmap().items():
        if 0x2500 <= cp <= 0x259F or cp >= 0xE000:
            continue
        im = Image.new("L", (px, px * 3 // 2), 0)
        ImageDraw.Draw(im).text((px // 5, px * 11 // 10), chr(cp), font=font, fill=255, anchor="ls")
        areas = [n * (1000 / px) ** 2 for n in white_areas(im.point(lambda v: 255 * (v > 127)))]
        if small := [a for a in areas if 8 < a < 400]:
            found[name] = small
    assert found == {}


@every_member
@every_style
def test_alternates(request, member, key):
    """Slashed zero as ss01, alternate zero as ss02; alternate g as ss03 in upright."""
    g = TTFont(request.getfixturevalue(member + "_lite")[key])["glyf"]
    assert g["zero"] != g["zero.ss01"] and g["zero"] != g["zero.ss02"] and g["zero.ss01"] != g["zero.ss02"]


@every_member
@every_style
def test_or_equal_keeps_a_gap(request, member, key):
    """The angle of <= and >= stays clear of the bar."""
    f = TTFont(request.getfixturevalue(member + "_lite")[key])
    for name in ("lessequal", "greaterequal", "less_equal.liga", "greater_equal.liga"):
        spans = sorted((min(y for _, y in pts), max(y for _, y in pts)) for pts, _ in contours(f, name))
        assert spans[1][0] - spans[0][1] >= 90, name


def _part(contours, advance: int = 600) -> GlyphCanvas:
    g = GlyphCanvas(advance)
    g.contours = list(contours)
    return g


def _with_mark(member, key):
    s = MEMBERS[member][key]
    glyphs, _ = assemble_glyphs(s)
    return lambda name, base: (glyphs[base], _part(glyphs[name].contours[len(glyphs[base].contours):], s.advance))


@every_member
@every_style
def test_marks_follow_their_letter(member, key):
    split = _with_mark(member, key)
    for name, base in (("Aogonek", "A"), ("aogonek", "a"), ("Eogonek", "E"), ("eogonek", "e")):
        letter, ogonek = split(name, base)
        xs_og = level_crossings(ogonek, 16.0)
        if len(xs_og) < 2:
            continue
        a, b = xs_og[:2]
        ink = level_crossings(_part(weld(letter.contours), MEMBERS[member][key].advance), 16.0)
        assert any(p - 5 <= a and b <= q + 5 for p, q in zip(ink[::2], ink[1::2])), name

