"""The letters and signs that Danish, French, German, English, Spanish, Icelandic, Romanian and their neighbours need:
every member draws them all, in every style, in its own hand."""

from __future__ import annotations

from functools import lru_cache

import pytest
from fontTools.ttLib import TTFont

from grandmono.builder import assemble_glyphs
from grandmono.clipping import level_crossings, segments
from grandmono.drawing import GlyphCanvas, _contour_signed_area
from grandmono.glyphs.latin_ext import DIACRITIC_SPECS
from grandmono.glyphs.signs import LOFTY
from grandmono.metrics import MEMBERS
from grandmono.weld import _at, weld
from helpers import STYLE_KEYS

every_member = pytest.mark.parametrize("member", list(MEMBERS))
every_style = pytest.mark.parametrize("key", STYLE_KEYS)

# Danish and Norwegian, French, German, English, Spanish, Icelandic, Romanian
NEEDED = "ÆæØøÅåŒœẞß„‚£¡¿ÐðÞþȘșȚț"
# How many pieces of ink each new letter and sign is made of. A stroke that misses its letter would be one more.
PIECES = {
    1: "ÆæŒœẞÐÞðþŊŋĦħŦŧĮŲųȷµ£¢¥¤¬¯´¸¶†‡‹›‚•¹²³",
    2: "¡¿„¦¨ªº©®™įĴĵĶķĹĺĻļĽľŅņŖŗȘșȚțĈĉĊċĔĕĖėĜĝĠġĢģĤĥĨĩĬĭŎŏŜŝŨũŬŭŴŵŶŷǍǎǏǐǑǒǓǔǸǹḾḿẀẁẂẃỲỳ",
    3: "¼½¾Ẅẅ",
    4: "‰ǖǘǚǜ",
}
SHRUNK = "¹²³¼½¾ªº©®™‰"  # put together from letters and figures made smaller, with all their corners
NEW_LETTERS = "".join(ch for chars in PIECES.values() for ch in chars if ch not in SHRUNK)


@lru_cache(maxsize=None)
def _glyphs(member: str, key: str) -> dict[str, GlyphCanvas]:
    """Every character of one style as the ink it leaves: overlapping strokes melted into one border."""
    glyphs, cmap = assemble_glyphs(MEMBERS[member][key])
    out = {}
    for ch in {*NEEDED, *"".join(PIECES.values())}:
        g = out[ch] = GlyphCanvas(MEMBERS[member][key].advance)
        g.contours = weld(glyphs[cmap[ord(ch)]].contours)
    return out


def _whites(g: GlyphCanvas) -> list:
    return [c for c in g.contours if _contour_signed_area(c) > 0]


def _heights(c) -> list[float]:
    return [_at(seg, i / 24)[1] for seg in segments(c) for i in range(25)]


@every_member
@every_style
def test_every_style_has_them_all(request, member, key):
    f = TTFont(request.getfixturevalue(member + "_lite")[key])
    cmap, glyf, cell = f.getBestCmap(), f["glyf"], MEMBERS[member][key].advance * 2
    for ch in {*NEEDED, *"".join(PIECES.values())}:
        assert ord(ch) in cmap, f"{ch} is missing"
        name = cmap[ord(ch)]
        assert glyf[name].numberOfContours > 0 and f["hmtx"][name][0] == cell, ch
    # signs that are typed as one of their neighbours
    assert all(cmap[a] == cmap[b] for a, b in ((0x03BC, 0xB5), (0x0110, 0xD0), (0x2010, 0x2D), (0x2011, 0x2D), (0xAD, 0x2D), (0x2012, 0x2013), (0x2015, 0x2014)))


@every_member
@every_style
def test_each_letter_is_in_the_right_number_of_pieces(member, key):
    glyphs = _glyphs(member, key)
    wrong = {ch: k for n, chars in PIECES.items() for ch in chars if (k := len(glyphs[ch].contours) - len(_whites(glyphs[ch]))) != n}
    assert wrong == {}


@every_member
@every_style
def test_marks_stay_under_the_ceiling_and_clear_of_their_letter(request, member, key):
    """No new letter rises above 876: macOS spreads the lines of a font whose accents leave the ascender line (880)."""
    f = TTFont(request.getfixturevalue(member + "_lite")[key])
    cmap, glyf = f.getBestCmap(), f["glyf"]
    boxes = {ch: glyf[cmap[ord(ch)]] for chars in PIECES.values() for ch in chars}
    assert {ch: b.yMax / 2 for ch, b in boxes.items() if b.yMax > 2 * 876.5} == {}
    assert {ch: b.yMin / 2 for ch, b in boxes.items() if b.yMin < f["hhea"].descent - 2 * MEMBERS[member][key].overshoot} == {}
    glyphs, _ = assemble_glyphs(MEMBERS[member][key])
    for cp, name, base, kind, upper in DIACRITIC_SPECS:
        if upper and name not in LOFTY and kind not in ("cedilla", "ogonek", "commaaccent", "beside"):
            mark = min(y for c in glyphs[name].contours[len(glyphs[base].contours):] for y in _heights(c))
            assert base == "L" or mark - max(y for c in glyphs[base].contours for y in _heights(c)) > 12, chr(cp)


@every_member
@pytest.mark.parametrize("key", ["Regular", "Bold"])
def test_upright_letters_stay_in_their_cell(member, key):
    for ch, g in _glyphs(member, key).items():
        x0, _, x1, _ = g.bounds()
        assert 0 <= x0 and x1 <= MEMBERS[member][key].advance, ch


@every_member
@every_style
def test_two_letters_share_one_cell(member, key):
    """æ and œ have a bowl beside the eye of an e, Æ the white of an A beside its arms and Œ the one of an O."""
    s, glyphs = MEMBERS[member][key], _glyphs(member, key)
    assert [len(_whites(glyphs[ch])) for ch in "æœÆŒ"] == [2, 2, 1, 1]
    # the æ of the italic has the a with two stories too: its bowl stays low, and an arm bends over it
    bowl, eye = sorted((min(ys), max(ys)) for ys in map(_heights, _whites(glyphs["æ"])))
    assert bowl[1] < s.x_height * 0.72 < eye[1]
    assert len(level_crossings(glyphs["æ"], s.x_height * 0.72)) >= 4


@every_member
@every_style
def test_look_alikes_stay_apart(member, key):
    s, glyphs = MEMBERS[member][key], _glyphs(member, key)
    assert _whites(glyphs["ẞ"]) == []  # a B encloses two whites, the capital sharp s none
    (bowl,) = _whites(glyphs["Þ"])  # half way up, where a P has its bowl at the top and a D is all bowl
    assert min(_heights(bowl)) > s.cap_height * 0.18 and max(_heights(bowl)) < s.cap_height * 0.84
    top = {ch: max(y for c in glyphs[ch].contours for y in _heights(c)) for ch in "ðþµŋ"}
    assert top["ð"] > s.x_height + 150 and top["þ"] > s.x_height + 150 and top["µ"] < s.x_height + 60 and top["ŋ"] < s.x_height + 60
