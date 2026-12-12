"""Beitie drawing kit: exact clipping (no polyline facets), cut strokes, and the proportion table."""

from __future__ import annotations

import math

import pytest

from budapest.beitie.kit import LEFT, Proportions, arc, clip_contour, shape, wedge
from budapest.drawing import GlyphCanvas, _contour_signed_area
from budapest.metrics import BEITIE_STYLES


def _circle():
    g = GlyphCanvas(600)
    g.oval(300, 300, 100, 100)
    return g.contours[0]


def _pts(c):
    return [p for cmd in c for p in cmd[1:]]


def _count(c, op):
    return sum(1 for cmd in c if cmd[0] == op)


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


def test_cut_arc_has_no_polyline():
    g = GlyphCanvas(600)
    arc(g, 300, 280, 200, 280, 36, 326, 96, 62, cuts=[LEFT(498)])
    assert len(g.contours) == 1 and _count(g.contours[0], "L") <= 4 and _count(g.contours[0], "C") >= 4


def test_cut_keeps_holes():
    g = GlyphCanvas(600)
    shape(g, lambda t: t.ring(300, 300, 150, 150, 40), cuts=[LEFT(360)])
    areas = sorted(_contour_signed_area(c) for c in g.contours)
    assert len(areas) == 2 and areas[0] < 0 < areas[1]


def test_wedge_and_proportions():
    g = GlyphCanvas(600)
    wedge(g, 100, 196, 0, 56, 56, 64, 16)
    assert g.bounds() == (44, 0, 252, 64)
    assert len({cmd[1] for cmd in g.contours[0] if cmd[0] in "ML"}) == 6  # one facet: six corners
    r, b = Proportions(BEITIE_STYLES["Regular"]), Proportions(BEITIE_STYLES["Bold"])
    assert (r.SL, r.SR, r.OL, r.OR, r.CL, r.CR, r.COL, r.COR) == (98, 502, 76, 524, 82, 518, 60, 540)
    assert (r.e, r.H, r.T, r.fr, r.dot, r.flare) == (56, 64, 16, 58, (66, 74), 1.0)
    assert (b.SL, b.OL, b.CL, b.COL, b.e, b.H, b.T, b.fr, b.dot, b.flare) == (80, 60, 66, 46, 44, 74, 20, 46, (80, 88), 0.45)
    assert (r.bt, r.bt2, r.hb, r.hv) == pytest.approx((96 * 0.64, 96 * 0.38, 76 * 0.98, 48))


def _spur_past_the_start(contour, tip, tangent):
    """How far the outline reaches behind the flat start of a stroke, near that start (design units)."""
    worst = 0.0
    for p in _pts(contour):
        if math.dist(p, tip) < 160:
            worst = max(worst, -((p[0] - tip[0]) * tangent[0] + (p[1] - tip[1]) * tangent[1]))
    return worst


def test_stroke_ends_are_trimmed_flat():
    """A tight curve at a stroke end must not leave a spur sticking out past the flat end (bold a, s, j)."""
    from budapest.beitie.kit import stroke

    # the top stroke of the bold a
    segs = [((134.0, 472.0), (158.0, 566.0), (454.0, 566.0), (454.0, 392.0))]
    tangent = (24.0 / math.hypot(24.0, 94.0), 94.0 / math.hypot(24.0, 94.0))
    raw, trimmed = GlyphCanvas(600), GlyphCanvas(600)
    raw.stroke_cubic_chain(segs, 132, 88, start_cap="butt", end_cap="butt", taper_start=1.09, taper_end=1.0, taper_span=0.2)
    stroke(trimmed, segs, 132, 88, ts=1.2, span=0.2, flare=0.45)
    assert _spur_past_the_start(raw.contours[0], segs[0][0], tangent) > 3      # the defect exists without the trim
    assert _spur_past_the_start(trimmed.contours[0], segs[0][0], tangent) < 0.01
    assert len(trimmed.contours) == 1
    # the trim only takes the spur: the area hardly changes
    assert abs(abs(_contour_signed_area(trimmed.contours[0])) - abs(_contour_signed_area(raw.contours[0]))) < 120


def test_trimmed_end_is_one_straight_face():
    """After the trim the flat end is a single straight edge: no whisker doubling back along it."""
    from budapest.beitie.kit import stroke

    g = GlyphCanvas(600)
    stroke(g, [((134.0, 472.0), (158.0, 566.0), (454.0, 566.0), (454.0, 392.0))], 132, 88, ts=1.2, span=0.2, flare=0.45)
    pts = [cmd[-1] for cmd in g.contours[0][:-1]]
    for i in range(len(pts)):
        a, b, c = pts[i - 1], pts[i], pts[(i + 1) % len(pts)]
        u, v = (b[0] - a[0], b[1] - a[1]), (c[0] - b[0], c[1] - b[1])
        lu, lv = math.hypot(*u), math.hypot(*v)
        if lu > 1e-6 and lv > 1e-6:
            assert (u[0] * v[0] + u[1] * v[1]) / (lu * lv) > -0.999, f"outline doubles back at {b}"
