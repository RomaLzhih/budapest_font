"""What makes Milan Milan: La Scala Silk Ribbon S-wave horizontals, descending upright f,
forward-leaning willow-petal dots & zero jewel, and a -17 deg loopless Cancellaresca italic.
"""

from __future__ import annotations

import math

import pytest
from fontTools.ttLib import TTFont

from grandmono.builder import assemble_glyphs
from grandmono.clipping import level_crossings, segments
from grandmono.metrics import MILAN_STYLES
from grandmono.weld import _at, weld
from helpers import STYLE_KEYS, contours, counters

every_style = pytest.mark.parametrize("key", STYLE_KEYS)
upright = pytest.mark.parametrize("key", ["Regular", "Bold"])


@upright
def test_wave_bar_on_T(milan_lite, key):
    """The top bar of T is a curved asymmetric S-wave: right end rises above left end."""
    f = TTFont(milan_lite[key])
    high = [(x / 2, y / 2, on) for pts, flags in contours(f, "T") for (x, y), on in zip(pts, flags) if y > 1300]
    assert any(on == 0 for _, _, on in high), "top ribbon of T must be curved"
    left_y = max(y for x, y, _ in high if x < 180)
    right_y = max(y for x, y, _ in high if x > 420)
    assert right_y - left_y >= 10.0, (key, left_y, right_y)


@upright
def test_upright_f_descends_below_baseline(milan_lite, key):
    """Even in the upright, Milan's swan-stem f sweeps gracefully below the baseline."""
    g = TTFont(milan_lite[key])["glyf"]["f"]
    assert g.yMin < -160, (key, g.yMin)


@every_style
def test_willow_petal_dots(milan_lite, key):
    """Dots on i, j, period, colon and ellipsis are curved forward-leaning willow petals."""
    f = TTFont(milan_lite[key])
    for name, count in (("i", 1), ("j", 1), ("period", 1), ("colon", 2), ("ellipsis", 3)):
        petals = [pts for pts, on in contours(f, name) if not all(on) and (max(y for _, y in pts) - min(y for _, y in pts)) < 360]
        assert len(petals) >= count, (key, name, len(petals))


@every_style
def test_zero_has_willow_petal_jewel(milan_lite, key):
    """Default 0 holds a tall curved willow-petal jewel distinct from ss01 and ss02."""
    f = TTFont(milan_lite[key])
    core = {name: min(contours(f, name), key=lambda c: max(y for _, y in c[0]) - min(y for _, y in c[0])) for name in ("zero", "zero.ss02")}
    h_def = max(y for _, y in core["zero"][0]) - min(y for _, y in core["zero"][0])
    h_alt = max(y for _, y in core["zero.ss02"][0]) - min(y for _, y in core["zero.ss02"][0])
    assert not all(core["zero"][1]) and h_def > h_alt * 1.4, (key, h_def, h_alt)


@every_style
def test_italic_is_loopless(milan_lite, key):
    """Loops belong to Budapest and Paris; Milan's -17 deg Cancellaresca flows without closed loops."""
    white = {ch: counters(milan_lite[key], ch) for ch in "abcdefghijklmnopqrstuvwxyz"}
    italic = "Italic" in key
    assert [ch for ch, ys in white.items() if any(y > 560 for y in ys)] == []
    assert [ch for ch, ys in white.items() if any(y < 0 for y in ys)] == ([] if italic else [])


# ---- made for sharp screens


def _heights(g) -> tuple[float, float]:
    ys = [_at(seg, i / 24)[1] for c in g.contours for seg in segments(c) for i in range(25)]
    return min(ys), max(ys)


@every_style
def test_letters_fill_whole_rows_of_pixels(key):
    """At 13 pt on a Retina screen an em is 26 pixels: 500, 731 and 846 units are 13, 19 and 22 of them, 231 is 6.

    A hairline of Milan is hardly thicker than one pixel. It stays bright only if it lies in one row instead of across two.
    """
    glyphs, cmap = assemble_glyphs(MILAN_STYLES[key])
    ends = {ch: _heights(glyphs[cmap[ord(ch)]]) for ch in "abcdefghijklmnopqrstuvwxyzABCDEFGHJKLMNOPQRSTUVWXY01234689"}
    for letters, top in (("acemnopqrsuvwxy", 500), ("bdfhkl", 846), ("ABCDEFGHJKLMNOPQRSTUVWXY01234689", 731)):
        assert {ch: ends[ch][1] for ch in letters if abs(ends[ch][1] - top) > 3} == {}
    assert {ch: ends[ch][0] for ch in "gjpqy" if abs(ends[ch][0] + 231) > 1} == {}


@every_style
def test_waves_of_the_capitals_hang_in_the_row_below(key):
    """The long dip of the waves on T I Z 5 7 hangs from 692 units, 18 pixels up; the lifted end rises into the row above."""
    glyphs, cmap = assemble_glyphs(MILAN_STYLES[key])
    for ch in "TIZ57":
        g = glyphs[cmap[ord(ch)]]
        assert 1 <= len(level_crossings(g, 692.0)) // 2 <= 2, ch  # below the dip the bar runs through, above it only its ends are left
        assert 700 < _heights(g)[1] < 732, ch


@pytest.mark.parametrize("key", ["Italic", "BoldItalic"])
def test_waves_of_the_italic_z(key):
    """Both bars of the z sink and rise again. In the first draft for sharp screens the upper one had gone flat in the Bold Italic."""
    s = MILAN_STYLES[key]
    outline, = weld(assemble_glyphs(s)[0]["z"].contours)
    points = [_at(seg, i / 24) for seg in segments(outline) for i in range(25)]
    lean = math.tan(math.radians(-s.italic_angle))
    edge = lambda x0, x1, pick, high: pick(y for x, y in points if x0 <= x - lean * (y - 250) <= x1 and (y > 440) == high)  # noqa: E731
    assert edge(250, 330, max, True) - edge(400, 460, max, True) >= 6
    assert edge(110, 180, min, False) - edge(270, 330, min, False) >= 6


@every_style
def test_rays_of_the_asterisk_are_equally_thick(key):
    """Six rays, one as thick as the next. The nearly level one used to be a third as thick as the others and faded away."""
    star, = weld(assemble_glyphs(MILAN_STYLES[key])[0]["asterisk"].contours)
    ends = [cmd[-1] for cmd in star if cmd[0] != "Z"]
    mx, my = (sum(v) / len(ends) for v in zip(*ends))
    tips = sorted((p for p in ends if math.dist(p, (mx, my)) > 100), key=lambda p: math.atan2(p[1] - my, p[0] - mx))
    assert len(tips) == 12
    rays = min((list(zip(tips[i::2], (tips[i:] + tips[:i])[1::2])) for i in (0, 1)), key=lambda pairs: sum(math.dist(*p) for p in pairs))
    thick = []
    for a, b in rays:
        dx, dy = (a[0] + b[0]) / 2 - mx, (a[1] + b[1]) / 2 - my
        thick.append(abs((b[0] - a[0]) * dy - (b[1] - a[1]) * dx) / math.hypot(dx, dy))
    assert max(thick) - min(thick) < 1.0, thick
