"""Spacing, rhythm and outline quality of the Beitie upright glyphs."""

from __future__ import annotations

import pytest
from fontTools.ttLib import TTFont

from helpers import sb, width, stroke_folds
from qa import cell_overflow, facet_runs

LOWER = "abcdefghijklmnopqrstuvwxyz"


@pytest.mark.parametrize("key", ["Regular", "Bold"])
def test_lower_sidebearings(beitie_lite, key):
    f, low = TTFont(beitie_lite[key]), (24 if key == "Bold" else 30)
    bad = [ch for ch in LOWER if min(sb(f, ch)) < low or abs(sb(f, ch)[0] - sb(f, ch)[1]) > 36]
    assert bad == []


@pytest.mark.parametrize("key", ["Regular", "Bold"])
def test_lower_rhythm(beitie_lite, key):
    f = TTFont(beitie_lite[key])
    assert all(width(f, ch) >= 380 for ch in "iltfr") and width(f, "j") >= 340
    assert 0.85 <= width(f, "g") / width(f, "a") <= 1.20
    assert facet_runs(f, list(LOWER) + ["g.ss03"]) == []


def _mid_stroke_folds(build, key):
    """Folds away from a stroke's two ends (the kit trims the ends flat; a fold in between is a nick)."""
    from budapest.drawing import CARVED, pen_style
    from budapest.metrics import BEITIE_STYLES

    with pen_style(CARVED):
        folds = stroke_folds(build, BEITIE_STYLES[key])
    return [f for f in folds if f[1] > 0.06 and f[2] < 0.94]


@pytest.mark.parametrize("key", ["Regular", "Bold"])
def test_lower_strokes_are_not_wider_than_their_bends(key):
    from budapest.beitie.lowercase import build_lowercase

    assert _mid_stroke_folds(build_lowercase, key) == []


UPPER = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


@pytest.mark.parametrize("key", ["Regular", "Bold"])
def test_upper_sidebearings(beitie_lite, key):
    f, low = TTFont(beitie_lite[key]), (24 if key == "Bold" else 30)
    bad = [ch for ch in UPPER if min(sb(f, ch)) < low or abs(sb(f, ch)[0] - sb(f, ch)[1]) > 36]
    assert bad == [] and width(f, "I") >= 380 and facet_runs(f, list(UPPER)) == []


@pytest.mark.parametrize("key", ["Regular", "Bold"])
def test_upper_strokes_are_not_wider_than_their_bends(key):
    from budapest.beitie.uppercase import build_uppercase

    assert _mid_stroke_folds(build_uppercase, key) == []


@pytest.mark.parametrize("key", ["Regular", "Bold"])
def test_digits(beitie_lite, key):
    f, low = TTFont(beitie_lite[key]), (24 if key == "Bold" else 30)
    bad = [ch for ch in "0123456789" if min(sb(f, ch)) < low or abs(sb(f, ch)[0] - sb(f, ch)[1]) > 36]
    assert bad == [] and width(f, "1") >= 380
    g = f["glyf"]
    assert g["zero"] != g["zero.ss01"] and g["zero"] != g["zero.ss02"] and g["zero.ss01"] != g["zero.ss02"]


@pytest.mark.parametrize("key", ["Regular", "Bold"])
def test_ascii_stays_in_cell_and_has_no_facets(beitie_lite, key):
    f = TTFont(beitie_lite[key])
    cm = f.getBestCmap()
    names = [cm[cp] for cp in range(0x21, 0x7F)]
    assert cell_overflow(f, names) == [] and facet_runs(f, names + ["zero.ss01", "zero.ss02", "g.ss03"]) == []


@pytest.mark.parametrize("key", ["Regular", "Bold"])
def test_digit_strokes_are_not_wider_than_their_bends(key):
    """Digits only: the punctuation skeletons are shared with the original member and are not redrawn here."""
    from budapest.beitie.digits import build_digits

    assert _mid_stroke_folds(build_digits, key) == []
