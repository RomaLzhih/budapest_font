"""The drawing kits: exact clipping, strokes from their two edges, the round bit, and the numbers of each member."""

from __future__ import annotations

import math

import pytest

from grandmono.budapest.bit import soften
from grandmono.budapest.kit import SQUARE, Cutter
from grandmono.clipping import LEFT, clip_contour, level_crossings
from grandmono.drawing import GlyphCanvas, _contour_signed_area
from grandmono.edges import inner_square, segment
from grandmono.metrics import BUDAPEST_STYLES, PRAGUE_STYLES
from grandmono.prague.kit import OVAL, SHOULDER, Chisel


def _circle():
    g = GlyphCanvas(600)
    g.oval(300, 300, 100, 100)
    return g.contours[0]


def _pts(c):
    return [p for cmd in c for p in cmd[1:]]


def _count(c, op):
    return sum(1 for cmd in c if cmd[0] == op)


# ---- clipping


def test_clip_through_contour_vertices_keeps_curves():
    out = clip_contour(_circle(), *LEFT(300))
    assert _count(out, "L") <= 1 and _count(out, "C") >= 2
    assert all(p[0] <= 300 + 1e-3 for p in _pts(out))
    assert abs(abs(_contour_signed_area(out)) - math.pi * 100 * 100 / 2) < 60


def test_clip_through_the_middle_of_segments():
    out = clip_contour(_circle(), *LEFT(380))
    assert _count(out, "L") <= 1 and _count(out, "C") >= 4 and max(p[0] for p in _pts(out)) <= 380 + 1e-3


def test_clip_inside_returns_same_object_and_outside_none():
    c = _circle()
    assert clip_contour(c, *LEFT(500)) is c and clip_contour(c, *LEFT(100)) is None


def test_clip_keeps_holes():
    g = GlyphCanvas(600)
    g.ring(300, 300, 150, 150, 40)
    areas = sorted(_contour_signed_area(clip_contour(c, *LEFT(360))) for c in g.contours)
    assert len(areas) == 2 and areas[0] < 0 < areas[1]


def test_level_crossings_are_the_edges_of_the_strokes():
    g = GlyphCanvas(600)
    g.oval(400, 250, 100, 250)
    g.rect(100, 0, 190, 500)
    assert level_crossings(g, 250.0) == pytest.approx([100, 190, 300, 500], abs=0.1)
    assert level_crossings(g, 501.0) == []


# ---- strokes from two edges


def test_a_stem_and_its_arch_are_one_outline_of_few_curves():
    for tool in (Cutter(BUDAPEST_STYLES["Regular"]), Chisel(PRAGUE_STYLES["Regular"])):
        g = tool.canvas()
        if isinstance(tool, Cutter):
            tool.arch(g, 152, 540)
        else:
            one, two = tool.shoulder(186, 514, 550, 176)
            tool.band(g, [*one, (514, 0, -90)], [*two, (414, 0, -90)])
        assert len(g.contours) == 1 and _count(g.contours[0], "C") == 4  # two quarters, each with an outside and an inside
        assert min(y for _, y in _pts(g.contours[0])) == 0


def test_inner_square_leaves_the_wanted_thickness():
    """The inside of a turn is as square as it must be for the stroke to be 48 thick half way round."""
    outer, inner = ((0.0, 100.0, 0), (100.0, 0.0, -90)), ((0.0, 60.0, 0), (50.0, 0.0, -90))
    k = inner_square(*outer, *inner, 1.3, 48.0)

    def points(a, b, square, n=200):
        _, c1, c2, q = segment(a, b, square)
        curve = lambda t: tuple((1 - t) ** 3 * a[j] + 3 * (1 - t) ** 2 * t * c1[j] + 3 * (1 - t) * t * t * c2[j] + t ** 3 * q[j] for j in (0, 1))  # noqa: E731
        return [curve(i / n) for i in range(n + 1)]

    middle = points(*outer, 1.3)[100]
    assert min(math.dist(middle, p) for p in points(*inner, k)) == pytest.approx(48.0, abs=0.3)


# ---- the bit that rounds Budapest


def test_the_bit_ends_a_stroke_in_a_half_circle():
    g = GlyphCanvas(600)
    g.rect(254, 0, 346, 500)
    out = soften(g, 46.0)
    assert out.bounds() == pytest.approx((254, 0, 346, 500), abs=0.01)  # it still touches the line where the cut was
    assert _contour_signed_area(out.contours[0]) == pytest.approx(-(92 * 500 - (4 - math.pi) * 46 ** 2), rel=1e-3)
    assert _count(out.contours[0], "L") == 2


def test_the_bit_leaves_inner_and_covered_corners():
    bend = GlyphCanvas(600)
    bend.polygon([(100, 0), (100, 500), (192, 500), (192, 84), (500, 84), (500, 0)])
    pts = {p for p in _pts(soften(bend, 46.0).contours[0])}
    assert (192, 84) in pts and (100, 0) not in pts  # the inside of the bend stays sharp, the outside does not

    tee = GlyphCanvas(600)
    tee.rect(254, 0, 346, 440)
    tee.rect(50, 416, 550, 500)
    stem = {p for p in _pts(soften(tee, 46.0).contours[0])}
    assert {(254, 440), (346, 440)} <= stem and not {(254, 0), (346, 0)} & stem  # the bar covers the upper end of the stem


# ---- the numbers of each member


def test_cutter_proportions():
    r, b = Cutter(BUDAPEST_STYLES["Regular"]), Cutter(BUDAPEST_STYLES["Bold"])
    assert SQUARE == 1.30
    assert [(p.stem_x, p.round_x, p.m_x, p.v_x, p.w_x) for p in (r, b)] == [(60, 46, 44, 48, 42), (50, 38, 36, 42, 36)]


def test_chisel_proportions_and_wedge():
    r, b = Chisel(PRAGUE_STYLES["Regular"]), Chisel(PRAGUE_STYLES["Bold"])
    assert (OVAL, SHOULDER) == (1.04, 1.20)
    assert (r.S, r.SR, r.O, r.OR) == (86, 514, 50, 550) and (b.S, b.SR, b.O, b.OR) == (72, 528, 40, 560)
    assert (r.e, r.H, r.T, r.f, r.dot) == (52, 74, 27, 54, (66, 74)) and (b.e, b.H, b.T, b.f, b.dot) == (40, 84, 32, 42, (80, 88))
    assert r.bar_h == pytest.approx(76 * 0.98)
    # a wedge is one flat facet: from its tip straight up to the stem
    assert r.foot(100, 200) == [(100, 74), (48, 27), (48, 0), (252, 0), (252, 27), (200, 74)]
