"""The Prague member builds, carries the right names, and behaves like the original where it must."""

from __future__ import annotations

import pytest
from fontTools.ttLib import TTFont

from grandmono.builder import ASCII_CMAP
from grandmono.features import LIGATURE_SEQUENCES, generate_fea
from grandmono.metrics import PRAGUE_STYLES
from helpers import shape

STYLE_KEYS = ["Regular", "Bold", "Italic", "BoldItalic"]


@pytest.mark.parametrize("key", STYLE_KEYS)
def test_same_glyph_set_and_cmap_as_budapest(prague_lite, budapest_lite, key):
    b, o = TTFont(prague_lite[key]), TTFont(budapest_lite[key])
    assert b.getGlyphOrder() == o.getGlyphOrder() and len(b.getGlyphOrder()) == 458
    assert b.getBestCmap() == o.getBestCmap()


@pytest.mark.parametrize("key", STYLE_KEYS)
def test_names(prague_lite, budapest_lite, key):  # Review Focus 1
    n, s = TTFont(prague_lite[key])["name"], PRAGUE_STYLES[key]
    assert [n.getDebugName(i) for i in (1, 2, 5, 6)] == [
        "Grand Mono Prague", s.style_name, "Version 0.3.1", "GrandMonoPrague-" + key,
    ]
    assert n.getDebugName(4) == ("Grand Mono Prague" if key == "Regular" else "Grand Mono Prague " + s.style_name)
    o = TTFont(budapest_lite[key])["name"]
    assert o.getDebugName(1) == "Grand Mono Budapest"
    # no family around the two: kitty on macOS would mix their styles
    assert all(names.getDebugName(i) is None for names in (n, o) for i in (16, 17, 21, 22))


@pytest.mark.parametrize("key", STYLE_KEYS)
def test_fixed_pitch_and_metrics(prague_lite, key):
    f = TTFont(prague_lite[key])
    assert f["post"].isFixedPitch == 1 and f["OS/2"].panose.bProportion == 9
    # Bit 3 (force integer ppem) must stay off. Bit 1 is recalculated by fontTools on save:
    # see test_stored_left_sidebearing_is_the_outline_edge.
    assert f["head"].flags & 0x0008 == 0 and f["OS/2"].achVendID == "BDPT"
    assert {w for w, _ in f["hmtx"].metrics.values()} == {1200}
    assert (f["hhea"].ascent, f["hhea"].descent) == (1760, -480) and f["OS/2"].fsSelection & (1 << 7)


def test_fea_labels():
    assert generate_fea() == generate_fea("budapest") and '"Art Deco Diamond Zero"' in generate_fea()
    prague = generate_fea().replace("Art Deco Diamond Zero", "Round-Dot Zero").replace("Two-Story g", "Single-Story g")
    assert generate_fea("prague") == prague


@pytest.mark.parametrize("member", ["budapest", "prague"])
@pytest.mark.parametrize("key", STYLE_KEYS)
def test_calt_and_stylistic_sets(request, member, key):  # all 38 ligatures, ss01-ss03, zero
    path = request.getfixturevalue(member + "_lite")[key]
    char = {name: chr(cp) for cp, name in ASCII_CMAP.items()}
    for seq, target in LIGATURE_SEQUENCES:
        assert shape(path, "".join(char[n] for n in seq)) == ["LIG"] * (len(seq) - 1) + [target]
    assert shape(path, "0g") == ["zero", "g"]
    assert shape(path, "0", {"ss01": True}) == ["zero.ss01"] and shape(path, "0", {"zero": True}) == ["zero.ss01"]
    assert shape(path, "0", {"ss02": True}) == ["zero.ss02"] and shape(path, "g", {"ss03": True}) == ["g.ss03"]


@pytest.mark.parametrize("key", STYLE_KEYS)
def test_stored_left_sidebearing_is_the_outline_edge(prague_lite, key):
    """A renderer shifts every glyph by (hmtx lsb - glyf xMin); for Prague that shift must be zero.

    (The original member stores the lsb of the cubic control polygon instead and is rendered with
    such shifts; it is left as shipped.)
    """
    f = TTFont(prague_lite[key])
    glyf, hmtx = f["glyf"], f["hmtx"]
    off = [n for n in f.getGlyphOrder() if glyf[n].numberOfContours > 0 and hmtx[n][1] != glyf[n].xMin]
    assert off == []
    assert f["head"].flags == 3  # with every lsb at xMin, fontTools keeps bit 1 set
