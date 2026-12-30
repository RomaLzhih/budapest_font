"""The QA script's added checks: polyline facets, glyphs outside the cell or the line, italic overflow, Han boxes."""

from __future__ import annotations

import math

import pytest
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib import TTFont

import qa
from helpers import ROOT, needs_raqm, one_glyph_font
from qa import a_grave_too_high, cell_overflow, facet_runs, han_overflow, italic_overflow


def _poly(pts):
    def draw(pen):
        pen.moveTo(pts[0])
        for p in pts[1:]:
            pen.lineTo(p)
        pen.closePath()

    return draw


def test_facets_flag_a_polygon_circle_only():
    ring = [(600 + 100 * math.cos(2 * math.pi * i / 24), 600 + 100 * math.sin(2 * math.pi * i / 24)) for i in range(24)]
    assert facet_runs(one_glyph_font(_poly(ring)), ["x"]) == ["x"]
    # a wedge serif
    wedge = [(88, 0), (504, 0), (504, 32), (392, 128), (200, 128), (88, 32)]
    assert facet_runs(one_glyph_font(_poly(wedge)), ["x"]) == []

    def quad_circle(pen):
        pen.moveTo((1000, 600))
        pen.qCurveTo((1000, 1000), (600, 1000))
        pen.qCurveTo((200, 1000), (200, 600))
        pen.qCurveTo((200, 200), (600, 200))
        pen.qCurveTo((1000, 200), (1000, 600))
        pen.closePath()

    assert facet_runs(one_glyph_font(quad_circle), ["x"]) == []


def test_cell_overflow_and_italic_overflow(prague_lite):
    assert cell_overflow(one_glyph_font(_poly([(-10, 0), (300, 0), (300, 300)])), ["x"]) == ["x"]
    assert cell_overflow(one_glyph_font(_poly([(0, 0), (1200, 0), (600, 300)])), ["x"]) == []
    left, right = italic_overflow(TTFont(prague_lite["Italic"]))
    assert left >= 0 and right > 0


def _font_of(cp: int, pts):
    """A font whose only character is cp, drawn as a polygon."""
    f = one_glyph_font(_poly(pts))
    for table in f["cmap"].tables:
        table.cmap = {cp: "x"}
    return f


def test_han_overflow_flags_a_character_below_the_line():
    assert han_overflow(_font_of(0x6C38, [(100, -481), (900, -481), (500, 900)])) == ["永"]
    assert han_overflow(_font_of(0x6C38, [(100, -480), (900, -480), (500, 900)])) == []


def test_a_grave_must_stay_below_the_ascender():
    assert a_grave_too_high(_font_of(0xC0, [(100, 0), (900, 0), (500, 1761)]))
    assert not a_grave_too_high(_font_of(0xC0, [(100, 0), (900, 0), (500, 1760)]))


@needs_raqm
def test_qa_flags_a_run_that_loses_signs(budapest_lite, tmp_path):
    assert qa.audit_font(budapest_lite["Regular"], "budapest") == []
    font = TTFont(budapest_lite["Regular"])
    addOpenTypeFeaturesFromString(
        font, "feature calt { sub hyphen' hyphen by LIG; sub LIG hyphen' by hyphen_hyphen.liga; } calt;"
    )
    font.save(tmp_path / "Swallows.ttf")
    assert "Runs of signs that calt does not leave as typed: ---" in qa.audit_font(tmp_path / "Swallows.ttf", "budapest")


def test_latin_glyph_names_on_a_shipped_font():
    # 583 minus nine native Powerline glyphs
    assert len(qa.latin_glyph_names(TTFont(ROOT / "dist" / "ttf" / "GrandMonoBudapest-Regular.ttf"))) == 574


@needs_raqm
def test_shipped_budapest_still_pass():
    for name in ("Regular", "Bold", "Italic", "BoldItalic"):
        assert qa.audit_font(ROOT / "dist" / "ttf" / f"GrandMonoBudapest-{name}.ttf", "budapest") == []


def test_qa_reports_missing_raqm(monkeypatch, capsys):  # Review Focus 4
    monkeypatch.setattr("PIL.features.check", lambda name: False)
    with pytest.raises(SystemExit) as e:
        qa.main(["--member", "budapest"])
    assert e.value.code == 2 and "raqm" in capsys.readouterr().out
