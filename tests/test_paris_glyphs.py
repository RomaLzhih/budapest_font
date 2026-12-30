"""What makes Paris Paris: 1900 Art Nouveau corset stems, arched canopies, blossoms, pearls, stars, and a copperplate italic with loops above and below."""

from __future__ import annotations

import pytest
from fontTools.ttLib import TTFont

from grandmono.clipping import level_crossings
from grandmono.builder import assemble_glyphs
from grandmono.metrics import PARIS_STYLES
from helpers import STYLE_KEYS, contours, counters

every_style = pytest.mark.parametrize("key", STYLE_KEYS)
upright = pytest.mark.parametrize("key", ["Regular", "Bold"])


@upright
def test_corset_stems_and_flared_serifs(key):
    """Upright stems pinch smoothly at the waist and flare into curved floral serifs."""
    glyphs, _ = assemble_glyphs(PARIS_STYLES[key])
    for name, top in (("l", PARIS_STYLES[key].asc_height), ("I", PARIS_STYLES[key].cap_height)):
        g = glyphs[name]
        w_waist = level_crossings(g, top * 0.52)[-1] - level_crossings(g, top * 0.52)[0]
        w_foot = level_crossings(g, 16.0)[-1] - level_crossings(g, 16.0)[0]
        assert w_waist < PARIS_STYLES[key].v_stem * 0.90, (key, name, w_waist)
        assert w_foot > PARIS_STYLES[key].v_stem * 2.20, (key, name, w_foot)


@upright
def test_arched_canopy_on_T(paris_lite, key):
    """The top bar of T arches upward like a Paris Métro canopy (curved top edge, higher at center than ends)."""
    f = TTFont(paris_lite[key])
    high = [(x / 2, y / 2, on) for pts, flags in contours(f, "T") for (x, y), on in zip(pts, flags) if y > 1300]
    assert any(on == 0 for _, _, on in high), "canopy of T must be curved"
    mid_y = max(y for x, y, _ in high if 240 <= x <= 360)
    edge_y = max(y for x, y, _ in high if x < 120 or x > 480)
    assert mid_y - edge_y >= 15.0, (key, mid_y, edge_y)


@every_style
def test_dots_are_round(paris_lite, key):
    f = TTFont(paris_lite[key])
    for name, count in (("i", 1), ("j", 1), ("period", 1), ("colon", 2), ("ellipsis", 3)):
        dots = [pts for pts, on in contours(f, name) if not any(a and b for a, b in zip(on, on[1:] + on[:1]))]  # no straight side
        sizes = [(max(x for x, _ in p) - min(x for x, _ in p), max(y for _, y in p) - min(y for _, y in p)) for p in dots]
        assert sum(abs(w - h) <= 4 and w <= 340 for w, h in sizes) == count, name


@every_style
def test_stars(paris_lite, key):
    """The asterisk is a star of four points; a smaller one stands in the zero, a pearl in that of ss02."""
    f = TTFont(paris_lite[key])
    star, = contours(f, "asterisk")
    assert len([p for p, on in zip(*star) if on]) >= 4 and not all(star[1])
    core = {name: min(contours(f, name), key=lambda c: max(y for _, y in c[0]) - min(y for _, y in c[0])) for name in ("zero", "zero.ss02")}
    sharp = {name: sum(on) for name, (_, on) in core.items()}
    assert sharp["zero"] >= 4 and core["zero"] != core["zero.ss02"]


@every_style
def test_cursive_has_loops(paris_lite, key):
    """b h k l turn over in a loop above the x-height, g j y z in one below the line. Budapest has only the upper ones."""
    white = {ch: counters(paris_lite[key], ch) for ch in "abcdefghijklmnopqrstuvwxyz"}
    italic = "Italic" in key
    assert [ch for ch, ys in white.items() if any(y > 560 for y in ys)] == (list("bhkl") if italic else [])
    assert [ch for ch, ys in white.items() if any(y < 0 for y in ys)] == (list("gjyz") if italic else ["g"])
