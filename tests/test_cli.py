"""scripts/build.py: member selection, the output folder, and the donor check before writing.
scripts/compare_fonts.py: what it lets pass and what it finds."""

from __future__ import annotations

import pytest
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

import build
import compare_fonts
from grandmono.merger import DonorNotFound
from helpers import ROOT


def _dist_snapshot():
    return {p: (p.stat().st_size, p.stat().st_mtime_ns) for p in (ROOT / "dist").rglob("*") if p.is_file()}


def test_out_dir_leaves_dist_alone(tmp_path):  # Review Focus 2
    before = _dist_snapshot()
    build.main(["--member", "prague", "--lite", "--styles", "Regular", "--out-dir", str(tmp_path)])
    assert (tmp_path / "ttf" / "GrandMonoPrague-Regular.ttf").exists()
    assert (tmp_path / "woff2" / "GrandMonoPrague-Regular.woff2").exists()
    assert _dist_snapshot() == before


def test_missing_donors_stop_before_writing(tmp_path, monkeypatch):  # Review Focus 3
    def boom(member):
        raise DonorNotFound("GRANDMONO_SONG_REGULAR: SourceHanSerifSC-SemiBold.otf not found")

    monkeypatch.setattr("grandmono.merger.check_donors", boom)
    with pytest.raises(SystemExit) as e:
        build.main(["--member", "all", "--out-dir", str(tmp_path / "o")])
    assert e.value.code == 2 and not (tmp_path / "o").exists()


def _tiny_font(folder, named, letters="AB", width=600, left=0):
    pen = TTGlyphPen(None)
    pen.moveTo((left, 0))
    pen.lineTo((300, 700))
    pen.lineTo((600, 0))
    pen.closePath()
    names = [".notdef", *letters]
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(names)
    fb.setupCharacterMap({ord(ch): ch for ch in letters})
    fb.setupGlyf(dict.fromkeys(names, pen.glyph()))
    fb.setupHorizontalMetrics({n: (width, left) for n in names})
    fb.setupHorizontalHeader()
    fb.setupPost(keepGlyphNames=named)
    folder.mkdir(exist_ok=True)
    fb.save(folder / "Tiny-Regular.ttf")


@pytest.mark.parametrize("named", [True, False])  # complete fonts carry no glyph names
@pytest.mark.parametrize("change, found", [
    ({}, None),
    ({"letters": "ABC"}, None),  # a new letter is no change
    ({"letters": "A"}, "B is gone"),
    ({"width": 601}, "A has another width"),
    ({"left": 1}, "A has another outline"),
])
def test_compare_fonts_finds_what_changed(tmp_path, capsys, named, change, found):
    _tiny_font(tmp_path / "old", named)
    _tiny_font(tmp_path / "new", named, **change)
    code = compare_fonts.main([str(tmp_path / "old"), str(tmp_path / "new")])
    out = capsys.readouterr().out
    assert code == (found is not None) and (found or "Nothing old has changed") in out
