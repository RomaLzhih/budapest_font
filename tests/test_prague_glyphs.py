"""What makes Prague Prague: a chisel cuts its ends flat and its dots as lozenges, and its cursive has no loops."""

from __future__ import annotations

import pytest
from fontTools.ttLib import TTFont

from helpers import STYLE_KEYS, contours, counters

every_style = pytest.mark.parametrize("key", STYLE_KEYS)


@every_style
def test_dots_are_lozenges(prague_lite, key):
    f = TTFont(prague_lite[key])
    for name in ("i", "j", "period", "colon", "odieresis"):
        assert any(len(pts) == 4 and all(on) for pts, on in contours(f, name)), name


@every_style
def test_cursive_has_no_loops(prague_lite, key):
    """The loops belong to Budapest."""
    assert [ch for ch in "abcdefghijklmnopqrstuvwxyz" if any(y > 560 for y in counters(prague_lite[key], ch))] == []


@every_style
def test_strokes_end_flat(prague_lite, key):
    """Arrows, carons and angles are straight cuts, in the italic too."""
    f = TTFont(prague_lite[key])
    for name in ("hyphen_greater.liga", "less", "greater", "guillemotleft", "asciicircum", "hyphen", "plus"):
        assert all(all(on) for _, on in contours(f, name)), name
