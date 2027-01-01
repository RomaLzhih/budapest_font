"""What makes Paris Paris: 1900 Art Nouveau corset stems, arched canopies, blossoms, pearls, stars, and a copperplate italic with loops above and below."""

from __future__ import annotations

from itertools import groupby

import pytest
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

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
        assert w_waist < PARIS_STYLES[key].v_stem * 0.92, (key, name, w_waist)  # the stems of capitals are 1.04 times as heavy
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


@every_style
def test_letters_end_with_their_rows_of_pixels(paris_lite, key):
    """At 13 pt on a Retina screen 538, 731 and 846 units are 14, 19 and 22 pixels, and 231 below the line is 6.

    Rounds and canopies reach a sixth of a pixel further. At an x-height of 500 the text was a row lower than that of most other members.
    """
    f = TTFont(paris_lite[key])
    ends = {chr(u): (f["glyf"][n].yMin / 2, f["glyf"][n].yMax / 2) for u, n in f.getBestCmap().items() if 0x30 <= u <= 0x7A}
    for letters, row in (("acemnopqrsuwz", 538), ("ABCDEFGHIJLMNOPQRSTUWZ0123456789", 731), ("bfhkl" if "Italic" in key else "bdfhkl", 846)):
        assert {ch: ends[ch][1] for ch in letters if not row - 0.5 <= ends[ch][1] <= row + 6.5} == {}
    assert {ch: ends[ch][0] for ch in "abcdehilmnorstuvwxABCDEFGHIJLMNOPSTUVWXYZ0123456789" if not -6.5 <= ends[ch][0] <= 0.5} == {}
    assert {ch: ends[ch][0] for ch in "pqy" if abs(ends[ch][0] + 231) > 4.5} == {}


@upright
def test_level_strokes_hold_beside_the_stems(paris_lite, key):
    """A level stroke lights one row of pixels at 13 pt and most of the next one.

    With 44 units it had less than half the brightness of a stem there. What tells n from u went dim, and text looked blurred at first glance.
    """
    font = ImageFont.truetype(str(paris_lite[key]), 1000)
    for ch, x in (*((c, 300) for c in "nhuoecHOCGD"), ("z", 250), ("E", 400), ("F", 400), ("2", 300), ("5", 350)):
        image = Image.new("L", (600, 1100))
        ImageDraw.Draw(image).text((0, 860), ch, 255, font, anchor="ls")
        strokes = [len(list(run)) for ink, run in groupby(image.getpixel((x, y)) > 127 for y in range(1100)) if ink]
        assert min(strokes) >= PARIS_STYLES[key].h_stem * 0.90 >= 54, (ch, strokes)
