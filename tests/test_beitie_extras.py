"""Extended Latin, symbols, ligatures and box drawing of the Beitie member."""

from __future__ import annotations

import pytest
from fontTools.ttLib import TTFont

from budapest.features import LIGATURE_SEQUENCES
from budapest.metrics import BEITIE_STYLES
from helpers import sb, shared_box_glyphs
from qa import facet_runs


def _coords(glyf, name):
    return list(glyf[name].getCoordinates(glyf)[0])


@pytest.mark.parametrize("key", ["Regular", "Bold"])
def test_accented_i_is_built_on_the_beitie_dotless_i(beitie_lite, key):
    glyf = TTFont(beitie_lite[key])["glyf"]
    base = _coords(glyf, "dotlessi")
    for name in ("igrave", "iacute", "icircumflex", "idieresis", "imacron"):
        assert _coords(glyf, name)[:len(base)] == base
    i = _coords(glyf, "i")
    assert i[:len(base)] == base and len(i) == len(base) + 4                 # i is the dotless i plus one lozenge


@pytest.mark.parametrize("key", ["Regular", "Bold"])
def test_sharp_s_and_whole_font(beitie_lite, key):
    f, low = TTFont(beitie_lite[key]), (24 if key == "Bold" else 30)
    assert min(sb(f, "ß")) >= low and min(sb(f, "ı")) >= low
    stem_edge = 80 if key == "Bold" else 98
    assert abs(sb(f, "ß")[0] - (stem_edge - (44 if key == "Bold" else 56))) <= 2        # stem at SL, half a wedge foot to its left
    assert facet_runs(f, f.getGlyphOrder()) == []


def test_upright_arrow_is_all_straight_edges_and_italic_is_not(beitie_lite):
    up = TTFont(beitie_lite["Regular"])["glyf"]["hyphen_greater.liga"]
    it = TTFont(beitie_lite["Italic"])["glyf"]["hyphen_greater.liga"]
    assert all(flag & 1 for flag in up.flags) and not all(flag & 1 for flag in it.flags)
    f = TTFont(beitie_lite["Regular"])
    assert all(f["hmtx"][target][0] == 1200 for _, target in LIGATURE_SEQUENCES)


@pytest.mark.parametrize("key", ["Regular", "Italic"])
def test_box_bleed(beitie_lite, key):
    b, o = TTFont(beitie_lite[key])["glyf"], shared_box_glyphs(BEITIE_STYLES[key])
    assert (b["uni2500"].xMin, b["uni2500"].xMax, b["uni2500"].yMin, b["uni2500"].yMax) == (-40, 1240, o["uni2500"].yMin, o["uni2500"].yMax)
    assert (b["uni2502"].yMin, b["uni2502"].yMax, b["uni2502"].xMin, b["uni2502"].xMax) == (-520, 1800, o["uni2502"].xMin, o["uni2502"].xMax)
    assert (b["uni2588"].xMin, b["uni2588"].yMin, b["uni2588"].xMax, b["uni2588"].yMax) == (-40, -520, 1240, 1800)
    assert all(b[n].getCoordinates(b) == o[n].getCoordinates(None) for n in ("uni2571", "uni2591", "uniE0B0"))
