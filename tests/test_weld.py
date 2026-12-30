"""weld.py: the strokes of London, Paris, Milan and Copenhagen melt into one border, cut exactly where they cross."""

from __future__ import annotations

import math
from functools import lru_cache

import pytest
from fontTools.ttLib import TTFont

from grandmono.builder import WELDED, assemble_glyphs, weld_glyphs
from grandmono.clipping import segments
from grandmono.drawing import GlyphCanvas, _contour_signed_area
from grandmono.metrics import MEMBERS
from grandmono.nodes import contour
from grandmono.weld import _at, crossings, weld
from helpers import STYLE_KEYS, contours
from test_latin_letters import NEW_LETTERS

welded_styles = pytest.mark.parametrize("member, key", [(m, k) for m in WELDED for k in STYLE_KEYS])


def _box(x0, y0, x1, y1):
    g = GlyphCanvas(600)
    g.rect(x0, y0, x1, y1)
    return g.contours[0]


def _ring():
    g = GlyphCanvas(600)
    g.ring(300, 300, 200, 250, 60, 40)
    return g.contours


def _area(contours) -> float:
    return -sum(_contour_signed_area(c) for c in contours)


def _corners(c) -> list:
    return [cmd[-1] for cmd in c if cmd[0] != "Z"]


# ---- simple shapes


def test_two_crossed_strokes_become_one_outline():
    out = weld([_box(0, 100, 300, 160), _box(120, 0, 180, 300)])
    assert len(out) == 1 and len(_corners(out[0])) == 12
    assert _area(out) == pytest.approx(300 * 60 + 60 * 300 - 60 * 60)


def test_a_stroke_across_a_ring_leaves_two_whites():
    ring, bar = _ring(), _box(150, 280, 450, 330)
    out = weld([*ring, bar])
    assert sorted(_contour_signed_area(c) > 0 for c in out) == [False, True, True]  # the border runs one way, the whites the other
    # nothing is sampled: every curve of the result lies on a curve of the ring
    old = [_at(seg, i / 400) for c in ring for seg in segments(c) if len(seg) == 4 for i in range(401)]
    new = [_at(seg, i / 7) for c in out for seg in segments(c) if len(seg) == 4 for i in range(8)]
    assert new and all(min(math.dist(p, q) for q in old) < 1.0 for p in new)


def test_what_touches_nothing_stays_as_it_is():
    stem, dot = _box(250, 0, 350, 500), _box(260, 600, 340, 680)
    assert [id(c) for c in weld([stem, dot])] == [id(stem), id(dot)]
    ring = _ring()
    assert {id(c) for c in weld(ring)} == {id(c) for c in ring}


def test_a_stroke_inside_another_one_goes():
    assert _area(weld([_box(0, 0, 300, 300), _box(100, 100, 200, 200)])) == pytest.approx(90000)
    assert len(weld([_box(0, 0, 300, 300), _box(100, 100, 200, 200)])) == 1


def test_strokes_that_share_an_edge_melt_and_a_shared_corner_does_not():
    side = weld([_box(0, 0, 100, 100), _box(100, 0, 200, 100)])
    assert len(side) == 1 and len(_corners(side[0])) == 4 and _area(side) == pytest.approx(20000)
    corner = weld([_box(0, 0, 100, 100), _box(100, 100, 200, 200)])
    assert len(corner) == 2 and _area(corner) == pytest.approx(20000)


def test_a_curve_that_parts_smoothly_from_a_straight_edge():
    """The two edges run so close together at first that it is hard to tell on which side the ink lies."""
    stem, foot = GlyphCanvas(600), GlyphCanvas(600)
    contour(stem, [(200, 0), (200, 500), (300, 500), (300, 0)])
    contour(foot, [(200, 300), (300, 300, (None, -90)), (420, 0, (-10, None)), (200, 0)])
    out = weld([*stem.contours, *foot.contours])
    assert len(out) == 1 and [cmd[0] for cmd in out[0]].count("C") == 1
    assert _area(out) > 500 * 100


def test_crossings_lie_on_both_curves():
    a, b = ((0, 0), (0, 160), (200, 160), (200, 0)), ((-20, 60), (80, 60), (120, 110), (220, 90))
    met = crossings(a, b)
    assert len(met) == 2
    for t, u in met:
        assert math.dist(_at(a, t), _at(b, u)) < 1e-3


# ---- the letters


@lru_cache(maxsize=None)
def _glyphs(member, key):
    raw, cmap = assemble_glyphs(MEMBERS[member][key])
    joined = {name: g.copy() for name, g in raw.items()}
    return raw, joined, weld_glyphs(joined, cmap)


def _ink(contours, y: float) -> list[tuple[float, float]]:
    """The stretches of a level line that lie in the ink, as a renderer sees it: wherever the outlines run round it."""
    runs = []
    for c in contours:
        for seg in segments(c):
            if not min(p[1] for p in seg) <= y < max(p[1] for p in seg):
                continue
            stops = [i / 24 for i in range(25)] if len(seg) == 4 else [0.0, 1.0]
            for a, b in zip(stops, stops[1:]):
                rises = _at(seg, b)[1] > y
                if (_at(seg, a)[1] > y) != rises:
                    for _ in range(30):
                        m = (a + b) / 2
                        a, b = (a, m) if (_at(seg, m)[1] > y) == rises else (m, b)
                    runs.append((_at(seg, b)[0], 1 if rises else -1))
    runs.sort()
    spans, turns = [], 0
    for (x, way), (nxt, _) in zip(runs, runs[1:]):
        turns += way
        if turns:
            if spans and x - spans[-1][1] < 0.2:
                spans[-1] = (spans[-1][0], nxt)
            else:
                spans.append((x, nxt))
    return [(a, b) for a, b in spans if b - a > 0.2]


@welded_styles
def test_welding_changes_no_ink(member, key):
    raw, joined, names = _glyphs(member, key)
    assert len(names) > 250
    for name in names:
        if not raw[name].contours:
            continue
        _, low, _, high = raw[name].bounds()
        for i in range(24):
            y = low + (high - low) * (i + 0.5) / 24 + 0.0137
            a, b = _ink(raw[name].contours, y), _ink(joined[name].contours, y)
            assert len(a) == len(b) and all(p == pytest.approx(q, abs=0.1) for p, q in zip(a, b)), (name, y)


@welded_styles
def test_nothing_overlaps_any_more(request, member, key):
    """No two outlines cross, and no letter carries the flag that tells FreeType to sample it more coarsely."""
    _, joined, names = _glyphs(member, key)
    for name in names:
        edges = [[seg for seg in segments(c)] for c in joined[name].contours]
        for i, one in enumerate(edges):
            for two in edges[i + 1:]:
                inner = [(t, u) for a in one for b in two for t, u in crossings(a, b) if 1e-3 < t < 1 - 1e-3 and 1e-3 < u < 1 - 1e-3]
                assert not inner, name
    glyf = TTFont(request.getfixturevalue(member + "_lite")[key])["glyf"]
    assert [name for name in names if glyf[name].numberOfContours > 0 and glyf[name].flags[0] & 0x40] == []


def test_the_other_members_are_left_alone(budapest_lite, prague_lite):
    for fonts in (budapest_lite, prague_lite):
        glyf = TTFont(fonts["Regular"])["glyf"]
        assert glyf["A"].numberOfContours > 1 and glyf["A"].flags[0] & 0x40


@welded_styles
def test_strokes_meet_in_clean_corners(request, member, key):
    """No crumb of a straight edge is left between two corners, as where two strokes miss each other by a few units.

    On a sharp screen such steps show as dirt. The shortest edge that is meant is 17 units long, a cut of London's nib.
    """
    f, crumbs = TTFont(request.getfixturevalue(member + "_lite")[key]), {}
    cmap = f.getBestCmap()
    turn = lambda p, q, r: abs((math.degrees(math.atan2(r[1] - q[1], r[0] - q[0]) - math.atan2(q[1] - p[1], q[0] - p[0])) + 180) % 360 - 180)  # noqa: E731
    for cp in (*range(0x21, 0x7F), 0xDF, 0x3C0, *map(ord, NEW_LETTERS)):
        for pts, on in contours(f, cmap[cp]):
            for i in range(len(pts)):
                p, a, b, q = (pts[(i + k) % len(pts)] for k in (-1, 0, 1, 2))
                if on[i] and on[(i + 1) % len(pts)] and math.dist(a, b) / 2 < 10 and turn(p, a, b) > 20 and turn(a, b, q) > 20:
                    crumbs.setdefault(chr(cp), []).append((a[0] / 2, a[1] / 2, round(math.dist(a, b) / 2, 1)))
    assert crumbs == {}
