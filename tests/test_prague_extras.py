"""Extended Latin, symbols, ligatures and box drawing of the Prague member."""

from __future__ import annotations

import pytest
from fontTools.ttLib import TTFont

from grandmono.features import LIGATURE_SEQUENCES
from grandmono.metrics import PRAGUE_STYLES
from helpers import sb, shared_box_glyphs


def _coords(glyf, name):
    return list(glyf[name].getCoordinates(glyf)[0])


@pytest.mark.parametrize("key", ["Regular", "Bold"])
def test_accented_i_is_built_on_the_prague_dotless_i(prague_lite, key):
    glyf = TTFont(prague_lite[key])["glyf"]
    base = _coords(glyf, "dotlessi")
    for name in ("igrave", "iacute", "icircumflex", "idieresis", "imacron"):
        assert _coords(glyf, name)[:len(base)] == base
    i = _coords(glyf, "i")
    assert i[:len(base)] == base and len(i) == len(base) + 4                 # i is the dotless i plus one lozenge


@pytest.mark.parametrize("key", ["Regular", "Bold"])
def test_sharp_s_and_ligature_widths(prague_lite, key):
    f, low = TTFont(prague_lite[key]), (24 if key == "Bold" else 30)
    assert min(sb(f, "ß")) >= low and min(sb(f, "ı")) >= low
    assert sb(f, "ß")[0] == {"Regular": 86 - 4 - 52, "Bold": 72 - 4 - 40}[key]           # its stem, and a wedge foot to the left only
    assert all(f["hmtx"][target][0] == 1200 for _, target in LIGATURE_SEQUENCES)


@pytest.mark.parametrize("key", ["Regular", "Italic"])
def test_box_bleed(prague_lite, key):
    b, o = TTFont(prague_lite[key])["glyf"], shared_box_glyphs(PRAGUE_STYLES[key])
    assert (b["uni2500"].xMin, b["uni2500"].xMax, b["uni2500"].yMin, b["uni2500"].yMax) == (-40, 1240, o["uni2500"].yMin, o["uni2500"].yMax)
    assert (b["uni2502"].yMin, b["uni2502"].yMax, b["uni2502"].xMin, b["uni2502"].xMax) == (-520, 1800, o["uni2502"].xMin, o["uni2502"].xMax)
    assert (b["uni2588"].xMin, b["uni2588"].yMin, b["uni2588"].xMax, b["uni2588"].yMax) == (-40, -520, 1240, 1800)
    assert all(b[n].getCoordinates(b) == o[n].getCoordinates(None) for n in ("uni2571", "uni2591", "uniE0B0"))
