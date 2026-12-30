"""Every member builds, carries the right names, and behaves like the first one where it must."""

from __future__ import annotations

import pytest
from fontTools.ttLib import TTFont

from grandmono import __version__
from grandmono.builder import ASCII_CMAP
from grandmono.features import LIGATURE_SEQUENCES, generate_fea
from grandmono.metrics import MEMBERS
from helpers import shape

STYLE_KEYS = ["Regular", "Bold", "Italic", "BoldItalic"]
every_member = pytest.mark.parametrize("member", list(MEMBERS))


@every_member
@pytest.mark.parametrize("key", STYLE_KEYS)
def test_same_glyph_set_and_cmap_as_budapest(request, budapest_lite, member, key):
    b, o = TTFont(request.getfixturevalue(member + "_lite")[key]), TTFont(budapest_lite[key])
    assert b.getGlyphOrder() == o.getGlyphOrder() and len(b.getGlyphOrder()) == 458
    assert b.getBestCmap() == o.getBestCmap()


@every_member
@pytest.mark.parametrize("key", STYLE_KEYS)
def test_names(request, member, key):  # Review Focus 1
    n, s, city = TTFont(request.getfixturevalue(member + "_lite")[key])["name"], MEMBERS[member][key], member.title()
    assert [n.getDebugName(i) for i in (1, 2, 5, 6)] == [
        f"Grand Mono {city}", s.style_name, f"Version {__version__}", f"GrandMono{city}-{key}",
    ]
    assert n.getDebugName(4) == f"Grand Mono {city}" + ("" if key == "Regular" else " " + s.style_name)
    assert n.getDebugName(10).startswith(f"Grand Mono {city}: ")
    # no family around the members: kitty on macOS would mix their styles
    assert all(n.getDebugName(i) is None for i in (16, 17, 21, 22))


@every_member
@pytest.mark.parametrize("key", STYLE_KEYS)
def test_fixed_pitch_and_metrics(request, member, key):
    f = TTFont(request.getfixturevalue(member + "_lite")[key])
    assert f["post"].isFixedPitch == 1 and f["OS/2"].panose.bProportion == 9
    # Bit 3 (force integer ppem) must stay off. Bit 1 is recalculated by fontTools on save:
    # see test_stored_left_sidebearing_is_the_outline_edge.
    assert f["head"].flags & 0x0008 == 0 and f["OS/2"].achVendID == "BDPT"
    assert {w for w, _ in f["hmtx"].metrics.values()} == {MEMBERS[member][key].advance * 2}
    assert (f["hhea"].ascent, f["hhea"].descent) == (1760, -480) and f["OS/2"].fsSelection & (1 << 7)


def test_fea_labels():
    assert generate_fea() == generate_fea("budapest") and '"Art Deco Diamond Zero"' in generate_fea()
    for member, zero, g in (
        ("prague", "Round-Dot Zero", "Single-Story g"),
        ("london", "Round-Dot Zero", "Single-Story g"),
        ("paris", "Pearl Zero", "Single-Story g"),
        ("milan", "Willow-Petal Zero", "Single-Story g"),
        ("copenhagen", "Crescent Moon Zero", "Single-Story g"),
    ):
        assert generate_fea(member) == generate_fea().replace("Art Deco Diamond Zero", zero).replace("Two-Story g", g)


@every_member
@pytest.mark.parametrize("key", STYLE_KEYS)
def test_calt_and_stylistic_sets(request, member, key):  # all 38 ligatures, ss01-ss03, zero
    path = request.getfixturevalue(member + "_lite")[key]
    char = {name: chr(cp) for cp, name in ASCII_CMAP.items()}
    for seq, target in LIGATURE_SEQUENCES:
        assert shape(path, "".join(char[n] for n in seq)) == ["LIG"] * (len(seq) - 1) + [target]
    assert shape(path, "0g") == ["zero", "g"]
    assert shape(path, "0", {"ss01": True}) == ["zero.ss01"] and shape(path, "0", {"zero": True}) == ["zero.ss01"]
    assert shape(path, "0", {"ss02": True}) == ["zero.ss02"] and shape(path, "g", {"ss03": True}) == ["g.ss03"]


@every_member
@pytest.mark.parametrize("key", STYLE_KEYS)
def test_stored_left_sidebearing_is_the_outline_edge(request, member, key):
    """A renderer shifts every glyph by (hmtx lsb - glyf xMin); that shift must be zero."""
    f = TTFont(request.getfixturevalue(member + "_lite")[key])
    glyf, hmtx = f["glyf"], f["hmtx"]
    off = [n for n in f.getGlyphOrder() if glyf[n].numberOfContours > 0 and hmtx[n][1] != glyf[n].xMin]
    assert off == []
    assert f["head"].flags == 3  # with every lsb at xMin, fontTools keeps bit 1 set
