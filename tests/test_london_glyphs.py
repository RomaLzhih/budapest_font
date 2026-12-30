"""What makes London London: Oxford Gothic lancet rounds, diamond dots & spire zero,
slanted gothic e crossbar, two-story lancet g (ss03 single-story), and Bastarda pointed-almond italic without loops.
"""

from __future__ import annotations

import pytest
from fontTools.ttLib import TTFont

from helpers import STYLE_KEYS, contours, counters, needs_raqm

every_style = pytest.mark.parametrize("key", STYLE_KEYS)
upright = pytest.mark.parametrize("key", ["Regular", "Bold"])
italic = pytest.mark.parametrize("key", ["Italic", "BoldItalic"])


@every_style
def test_dots_are_diamonds(london_lite, key):
    """Four straight sides: gothic broad-nib diamonds on dots and accents."""
    f = TTFont(london_lite[key])
    is_dot = lambda pts, on: len(pts) == 4 and all(on) and (max(y for _, y in pts) - min(y for _, y in pts)) < 500
    for name, count in (("i", 1), ("j", 1), ("period", 1), ("colon", 2), ("ellipsis", 3), ("odieresis", 2), ("percent", 0)):
        assert sum(is_dot(pts, on) for pts, on in contours(f, name)) == count, name


@upright
def test_rounds_are_pointed_lancets(london_lite, key):
    """Upright o, O and 0 are Westminster lancet octagons: straight facets, no off-curve points."""
    f = TTFont(london_lite[key])
    for name in ("o", "O"):
        cs = contours(f, name)
        assert len(cs) == 2 and all(len(pts) == 8 and all(on) for pts, on in cs), name


@upright
def test_zero_has_vertical_diamond_spire(london_lite, key):
    """Default 0 holds a tall 4-point vertical gothic diamond spire."""
    f = TTFont(london_lite[key])
    diamonds = [pts for pts, on in contours(f, "zero") if len(pts) == 4 and all(on)]
    assert len(diamonds) == 1
    xs = [x for x, _ in diamonds[0]]
    ys = [y for _, y in diamonds[0]]
    assert (max(ys) - min(ys)) > 2.0 * (max(xs) - min(xs))


@needs_raqm
@upright
def test_g_is_two_story_and_ss03_is_single_story(london_lite, key):
    """Upright g has twin lancet counters (above and below baseline); ss03 drops the lower counter."""
    ys = counters(london_lite[key], "g")
    assert any(y > 0 for y in ys) and any(y < 0 for y in ys)
    ys_alt = counters(london_lite[key], "g", features=["ss03=1"])
    assert any(y > 0 for y in ys_alt) and not any(y < 0 for y in ys_alt)


@italic
def test_italic_o_is_pointed_almond(london_lite, key):
    """Bastarda italic o uses smooth bowed curves (off-curve points present) instead of straight upright facets."""
    f = TTFont(london_lite[key])
    cs = contours(f, "o")
    assert len(cs) == 2 and all(not all(on) for _, on in cs)


@every_style
def test_italic_has_no_loops(london_lite, key):
    """Loops belong to Budapest and Paris; London Bastarda uses swept Tudor finials."""
    if "Italic" not in key:
        return
    white = {ch: counters(london_lite[key], ch) for ch in "abcdefghijklmnopqrstuvwxyz"}
    assert [ch for ch, ys in white.items() if any(y > 560 or y < 0 for y in ys)] == []
