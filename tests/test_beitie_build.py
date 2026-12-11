"""The Beitie member builds, carries the right names, and behaves like the original where it must."""

from __future__ import annotations

import pytest
from fontTools.ttLib import TTFont

import budapest.beitie.italic
import budapest.glyphs.italic_lower
from budapest.builder import ASCII_CMAP
from budapest.drawing import CARVED_ITALIC, pen_style
from budapest.features import LIGATURE_SEQUENCES, generate_fea
from budapest.metrics import BEITIE_STYLES
from helpers import shape

STYLE_KEYS = ["Regular", "Bold", "Italic", "BoldItalic"]


@pytest.mark.parametrize("key", STYLE_KEYS)
def test_same_glyph_set_and_cmap_as_original(beitie_lite, original_lite, key):
    b, o = TTFont(beitie_lite[key]), TTFont(original_lite[key])
    assert b.getGlyphOrder() == o.getGlyphOrder() and len(b.getGlyphOrder()) == 458
    assert b.getBestCmap() == o.getBestCmap()


@pytest.mark.parametrize("key", STYLE_KEYS)
def test_names(beitie_lite, original_lite, key):  # Review Focus 1
    n, s = TTFont(beitie_lite[key])["name"], BEITIE_STYLES[key]
    assert [n.getDebugName(i) for i in (1, 2, 5, 6)] == [
        "Budapest Mono Beitie", s.style_name, "Version 0.3.1", "BudapestMonoBeitie-" + key,
    ]
    assert n.getDebugName(4) == ("Budapest Mono Beitie" if key == "Regular" else "Budapest Mono Beitie " + s.style_name)
    assert all(n.getDebugName(i) is None for i in (16, 17, 21, 22))
    assert TTFont(original_lite[key])["name"].getDebugName(1) == "Budapest Mono Plaque"


@pytest.mark.parametrize("key", STYLE_KEYS)
def test_fixed_pitch_and_metrics(beitie_lite, key):
    f = TTFont(beitie_lite[key])
    assert f["post"].isFixedPitch == 1 and f["OS/2"].panose.bProportion == 9
    # Bit 3 (force integer ppem) must stay off. Bit 1 is recalculated by fontTools on save:
    # see test_stored_left_sidebearing_is_the_outline_edge.
    assert f["head"].flags & 0x0008 == 0 and f["OS/2"].achVendID == "BDPT"
    assert {w for w, _ in f["hmtx"].metrics.values()} == {1200}
    assert (f["hhea"].ascent, f["hhea"].descent) == (1760, -480) and f["OS/2"].fsSelection & (1 << 7)


def test_fea_labels():
    assert generate_fea() == generate_fea("plaque") and '"Art Deco Diamond Zero"' in generate_fea()
    assert generate_fea("beitie") == generate_fea().replace("Art Deco Diamond Zero", "Round-Dot Zero")


@pytest.mark.parametrize("member", ["plaque", "beitie"])
@pytest.mark.parametrize("key", STYLE_KEYS)
def test_calt_and_stylistic_sets(request, member, key):  # all 38 ligatures, ss01-ss03, zero
    path = request.getfixturevalue(member + "_lite")[key]
    char = {name: chr(cp) for cp, name in ASCII_CMAP.items()}
    for seq, target in LIGATURE_SEQUENCES:
        assert shape(path, "".join(char[n] for n in seq)) == ["LIG"] * (len(seq) - 1) + [target]
    assert shape(path, "0g") == ["zero", "g"]
    assert shape(path, "0", {"ss01": True}) == ["zero.ss01"] and shape(path, "0", {"zero": True}) == ["zero.ss01"]
    assert shape(path, "0", {"ss02": True}) == ["zero.ss02"] and shape(path, "g", {"ss03": True}) == ["g.ss03"]


def test_box_and_powerline_identical_to_original(beitie_lite, original_lite):
    b, o = TTFont(beitie_lite["Regular"])["glyf"], TTFont(original_lite["Regular"])["glyf"]
    assert all(b[n] == o[n] for n in ("uni2571", "uni2591", "uniE0B0"))


@pytest.mark.parametrize("key", ["Italic", "BoldItalic"])
def test_italic_lowercase_overrides_exactly_bhkl(key):
    s = BEITIE_STYLES[key]
    with pen_style(CARVED_ITALIC):
        mine = budapest.beitie.italic.build_italic_lowercase(s)
        base = budapest.glyphs.italic_lower.build_italic_lowercase(s)
    assert set(mine) == set(base)
    assert {n for n in base if mine[n].contours != base[n].contours} == {"b", "h", "k", "l"}


@pytest.mark.parametrize("key", ["Italic", "BoldItalic"])
def test_italic_dots_are_lozenges(beitie_lite, key):
    glyf = TTFont(beitie_lite[key])["glyf"]
    for name in ("i", "j", "period", "colon"):
        coords, ends, flags = glyf[name].getCoordinates(glyf)
        starts = [0] + [e + 1 for e in ends[:-1]]
        # a four-point polygon
        assert any(e - s == 3 and all(flags[k] & 1 for k in range(s, e + 1)) for s, e in zip(starts, ends)), name


@pytest.mark.parametrize("key", STYLE_KEYS)
def test_stored_left_sidebearing_is_the_outline_edge(beitie_lite, key):
    """A renderer shifts every glyph by (hmtx lsb - glyf xMin); for Beitie that shift must be zero.

    (The original member stores the lsb of the cubic control polygon instead and is rendered with
    such shifts; it is left as shipped.)
    """
    f = TTFont(beitie_lite[key])
    glyf, hmtx = f["glyf"], f["hmtx"]
    off = [n for n in f.getGlyphOrder() if glyf[n].numberOfContours > 0 and hmtx[n][1] != glyf[n].xMin]
    assert off == []
    assert f["head"].flags == 3  # with every lsb at xMin, fontTools keeps bit 1 set
