"""The glyph modules all members share: what they take from a member's own letters, and how they join strokes."""

from __future__ import annotations

import pytest
from fontTools.ttLib import TTFont

from grandmono.builder import assemble_glyphs
from grandmono.drawing import CARVED, GlyphCanvas, pen_style
from grandmono.glyphs.latin_ext import build_latin_ext_and_symbols
from grandmono.glyphs.ligatures import build_ligatures
from grandmono.metrics import MEMBERS, PRAGUE_STYLES
from grandmono.prague.kit import Chisel
from helpers import shared_box_glyphs


def test_accented_letters_are_built_on_the_base_set():
    s = PRAGUE_STYLES["Italic"]
    base, _ = assemble_glyphs(s)
    mark_i = GlyphCanvas(600)
    mark_i.rect(250, 0, 350, 560)
    ext, cmap = build_latin_ext_and_symbols(Chisel(s), {**base, "dotlessi": mark_i})
    assert ext["iacute"].contours[0] == mark_i.contours[0] and len(ext["iacute"].contours) == 2
    # the dotless i and the sharp s come with the letters: the module only gives them their code points
    assert not {"dotlessi", "germandbls", "pi"} & set(ext)
    assert (cmap[0x0131], cmap[0x00DF], cmap[0x03C0]) == ("dotlessi", "germandbls", "pi")


def test_joined_strokes_become_one_mitred_shape_under_the_carved_pen():
    s = PRAGUE_STYLES["Regular"]
    base, _ = assemble_glyphs(s)
    with pen_style(CARVED):
        ext, _ = build_latin_ext_and_symbols(Chisel(s), base)
        liga = build_ligatures(Chisel(s), {**base, **ext})
    shapes = [ext["guillemotleft"], liga["less_greater.liga"], liga["bar_greater.liga"]]
    # two chevrons; a ring; a ring. With the soft pen: 4, 4 and 3 separate bars.
    assert [len(g.contours) for g in shapes] == [2, 2, 2]
    assert all(cmd[0] in "MLZ" for g in shapes for c in g.contours for cmd in c)


@pytest.mark.parametrize("key", ["Regular", "Italic"])
@pytest.mark.parametrize("member,by", [("budapest", 0), ("prague", 40), ("london", 40), ("paris", 40)])
def test_box_drawing_overlaps_the_neighbouring_cells(request, member, by, key):
    """Lines and blocks reach 20 units past their cell, or renderers that round cell positions show gaps.

    In Budapest they end with the cell.
    """
    b, o = TTFont(request.getfixturevalue(member + "_lite")[key])["glyf"], shared_box_glyphs(MEMBERS[member][key])
    line, post, block = b["uni2500"], b["uni2502"], b["uni2588"]
    assert (line.xMin, line.xMax, line.yMin, line.yMax) == (-by, 1200 + by, o["uni2500"].yMin, o["uni2500"].yMax)
    assert (post.yMin, post.yMax, post.xMin, post.xMax) == (-480 - by, 1760 + by, o["uni2502"].xMin, o["uni2502"].xMax)
    assert (block.xMin, block.yMin, block.xMax, block.yMax) == (-by, -480 - by, 1200 + by, 1760 + by)
    assert all(b[n].getCoordinates(b) == o[n].getCoordinates(None) for n in ("uni2571", "uni2591", "uniE0B0"))
