"""What makes Budapest Budapest: a round bit cuts it all, and its cursive has loops."""

from __future__ import annotations

import math

import pytest
from fontTools.ttLib import TTFont

from helpers import STYLE_KEYS, contours, counters

every_style = pytest.mark.parametrize("key", STYLE_KEYS)


def sharp_corners(pts, on) -> int:
    """Corners of a contour that stick out and turn by more than 25 degrees."""
    count = 0
    for i, p in enumerate(pts):
        if not on[i]:
            continue
        a, b = pts[i - 1], pts[(i + 1) % len(pts)]
        d, e = (p[0] - a[0], p[1] - a[1]), (b[0] - p[0], b[1] - p[1])
        turn = math.degrees(math.atan2(d[0] * e[1] - d[1] * e[0], d[0] * e[0] + d[1] * e[1]))
        count += turn < -25  # an outer contour runs clockwise, so a right turn sticks out
    return count


@every_style
def test_strokes_end_round(budapest_lite, key):
    """No corner that sticks out is sharp. Letters of one outline only: elsewhere another stroke may cover it."""
    f = TTFont(budapest_lite[key])
    cm = f.getBestCmap()
    alone = [cm[cp] for cp in range(0x21, 0x7F) if len(contours(f, cm[cp])) == 1]
    assert len(alone) >= 25
    assert [n for n in alone if sharp_corners(*contours(f, n)[0])] == []


@every_style
def test_dots_are_round(budapest_lite, key):
    f = TTFont(budapest_lite[key])
    for name in ("period", "colon", "i", "j", "odieresis"):
        dots = [pts for pts, on in contours(f, name) if not any(a and b for a, b in zip(on, on[1:] + on[:1]))]
        assert any(0.8 <= (max(x for x, _ in p) - min(x for x, _ in p)) / (max(y for _, y in p) - min(y for _, y in p)) <= 1.2 for p in dots), name


@every_style
def test_alternate_zero_keeps_its_diamond(budapest_lite, key):
    """The bit that rounds the strokes turns a diamond this small into one more round dot."""
    core = min(contours(TTFont(budapest_lite[key]), "zero.ss02"), key=lambda part: len(part[0]))
    assert sum(a and b for a, b in zip(core[1], core[1][1:] + core[1][:1])) == 4  # straight sides


@every_style
def test_cursive_has_loops(budapest_lite, key):
    """b h k l of the italic turn over in a loop above the x-height. The author chose them over plain stems."""
    with_loop = [ch for ch in "abcdefghijklmnopqrstuvwxyz" if any(y > 560 for y in counters(budapest_lite[key], ch))]
    assert with_loop == (list("bhkl") if "Italic" in key else [])


@every_style
def test_five_is_one_outline(budapest_lite, key):
    """Its stem and its bowl used to be two, and a small tooth stuck out at the foot of the stem."""
    assert len(contours(TTFont(budapest_lite[key]), "five")) == 1
