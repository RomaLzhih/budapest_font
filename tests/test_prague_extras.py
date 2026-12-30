"""Extended Latin, symbols and ligatures of the Prague member."""

from __future__ import annotations

import pytest
from fontTools.ttLib import TTFont

from grandmono.features import LIGATURE_SEQUENCES
from helpers import sb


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
