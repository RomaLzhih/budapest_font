"""The drawing core of London, Paris, Milan and Copenhagen: outlines from nodes, balls, bars, and strokes from their middle line."""

from __future__ import annotations

import math

import pytest

from grandmono.drawing import GlyphCanvas, _contour_signed_area
from grandmono.nodes import Bar, arc, backwards, ball, beside, commands, contour, cubic_at, curve, flipped, joined, meet, mirrored, moved, oval, part, ribbon, turned

LEAF = [(0, 0), (0, 100, 90, 1.2), (60, 170, (20, -70), (0.5, 0.7)), (100, 0, -90), (50, -20, 180)]


def _walk(nodes, n: int = 40, closed: bool = False) -> list:
    """Points along the curves of a list of nodes."""
    at, pts = tuple(nodes[0][:2]), [tuple(nodes[0][:2])]
    for op, *rest in commands(nodes, closed):
        for i in range(1, n + 1):
            pts.append(cubic_at(at, rest, i / n) if op == "C" else tuple(a + (b - a) * i / n for a, b in zip(at, rest[-1])))
        at = rest[-1]
    return pts


def _near(points) -> list:
    return [pytest.approx(p, abs=1e-6) for p in points]


# ---- nodes


def test_a_quarter_turn_is_a_quarter_circle():
    _, *c = curve((0.0, 100.0), (100.0, 0.0), 0, -90)
    assert all(math.hypot(*cubic_at((0.0, 100.0), c, i / 16)) == pytest.approx(100.0, abs=0.03) for i in range(17))


def test_no_direction_or_no_turn_is_a_straight_line():
    assert curve((0.0, 0.0), (80.0, 60.0), None, 40) == ("L", (80.0, 60.0))
    assert curve((0.0, 0.0), (0.0, 60.0), 90, 90) == ("L", (0.0, 60.0))


def test_an_outline_keeps_its_shape_when_it_is_moved_about():
    there = _walk(LEAF, closed=True)
    assert _walk(moved(LEAF, 30, -7), closed=True) == _near((x + 30, y - 7) for x, y in there)
    assert _walk(mirrored(LEAF, 40), closed=True) == _near((80 - x, y) for x, y in there)
    assert _walk(flipped(LEAF, 40), closed=True) == _near((x, 80 - y) for x, y in there)
    assert _walk(turned(LEAF, 40, 10), closed=True) == _near((80 - x, 20 - y) for x, y in there)
    assert _walk(backwards(LEAF)) == _near(reversed(_walk(LEAF)))


def test_an_arc_and_a_ball_lie_on_their_circle():
    assert [n[:3] for n in arc(300, 200, 50, 180, 0)] == [pytest.approx(n) for n in ((250, 200, 90), (300, 250, 0), (350, 200, -90))]
    for where in ("tr", "tl", "bl", "br"):
        assert all(math.dist(n[:2], (300, 200)) == pytest.approx(60) for n in ball(where, 300, 200, 60, 100.0, 150.0, 200.0))


def test_an_oval_and_its_hole():
    g = GlyphCanvas(600)
    oval(g, 100, 500, 0, 300)
    oval(g, 200, 400, 100, 200, hole=True)
    assert g.bounds() == pytest.approx((100, 0, 500, 300))
    outer, inner = (_contour_signed_area(c) for c in g.contours)
    assert outer == pytest.approx(-math.pi * 200 * 150, rel=0.01) and inner == pytest.approx(math.pi * 100 * 50, rel=0.01)


def test_the_last_part_of_a_curve_lies_on_it():
    p, q = (0.0, 0.0), (200.0, 120.0)
    _, *c = curve(p, q, 80, 10, 1.1)
    rest = _walk(part(p, q, 80, 10, 1.1, 0.4), 20)
    assert rest == [pytest.approx(cubic_at(p, c, 0.4 + 0.6 * i / 20), abs=0.01) for i in range(21)]


def test_two_edges_are_joined_where_they_meet():
    """The new edge runs along the first one up to the crossing and along the second one from there on."""
    one, two = [(0, 0, 90), (0, 60, 90, 1.1), (200, 200, 0)], [(20, 240, -20), (160, 100, -80), (160, 0, -90)]
    new = joined(one, two)
    path, first, second = _walk(new, 60), _walk(one, 400), _walk(two, 400)
    assert path[0] == (0, 0) and path[-1] == (160, 0)
    near = [(min(math.dist(p, q) for q in first), min(math.dist(p, q) for q in second)) for p in path]
    assert all(min(d) < 0.8 for d in near)
    turn = next(i for i, d in enumerate(near) if d[0] > 0.8)  # from here on it follows the second edge only
    assert all(d[1] < 0.8 for d in near[turn:])


def test_edges_that_do_not_meet_are_an_error():
    with pytest.raises(ValueError):
        joined([(0, 0, 90), (0, 100, 90)], [(50, 0, 90), (50, 100, 90)])


# ---- strokes


def test_a_hairline_stays_even_when_the_letter_leans():
    """Slanting squeezes a stroke that rises to the right. beside() draws it that much heavier beforehand."""
    slant = math.tan(math.radians(15))
    for p, q, a, b in (((200.0, 300.0), (380.0, 500.0), 75, 10), ((200.0, 300.0), (380.0, 340.0), -60, 60)):
        for side in (1, -1):
            two = [(x + slant * y, y) for x, y in _walk(beside(p, q, a, b, None, 40.0, 40.0, side, slant), 200)]
            one = [(x + slant * y, y) for x, y in _walk([(*p, a), (*q, b)], 40)]
            assert all(min(math.dist(o, t) for t in two) == pytest.approx(40.0, abs=1.0) for o in one[4:-4])


def test_bars_and_where_they_meet():
    a, b = Bar.between((100, 0), (300, 700), 60), Bar.between((500, 0), (300, 700), 90)
    for bar, t in ((a, 60), (b, 90)):
        assert (bar.right(350) - bar.left(350)) * math.sin(math.radians(bar.up)) == pytest.approx(t)
    level = Bar.from_ends((100, 0), (300, 700), 60)  # here 60 is measured level
    assert level.right(0) - level.left(0) == pytest.approx(60) and (level.left(700) + level.right(700)) / 2 == pytest.approx(300)
    x, y = meet(a, "right", b, "left")
    assert a.right(y) == pytest.approx(x) and b.left(y) == pytest.approx(x)


def test_a_ribbon_is_as_thick_as_its_nodes_say():
    g = GlyphCanvas(600)
    ribbon(g, [(300, 0, 90, 100), (300, 300, 90, 40), (300, 600, 90, 100)])
    assert g.bounds() == pytest.approx((250, 0, 350, 600))
    waist = [x for c in g.contours[0] if c[0] != "Z" for x, y in [c[-1]] if abs(y - 300) < 1e-6]
    assert sorted(waist) == pytest.approx([280, 320])


def test_a_ribbon_is_cut_as_told():
    def ends(**cut):
        g = GlyphCanvas(600)
        ribbon(g, [(100, 100, 45, 60), (400, 400, 45, 60)], **cut)
        return [c[-1] for c in g.contours[0] if c[0] != "Z"]

    level = ends(start=0, end=0)
    assert sum(abs(y - 100) < 1e-6 for _, y in level) >= 2 and sum(abs(y - 400) < 1e-6 for _, y in level) >= 2
    upright = ends(start=90, end=90)
    assert sum(abs(x - 100) < 1e-6 for x, _ in upright) >= 2 and sum(abs(x - 400) < 1e-6 for x, _ in upright) >= 2
    pointed = ends(end=[(460, 460)])
    assert any(p == pytest.approx((460, 460)) for p in pointed)


def test_corners_and_curves_become_one_outline():
    g = GlyphCanvas(600)
    contour(g, LEAF)
    assert len(g.contours) == 1 and {c[0] for c in g.contours[0]} == {"M", "L", "C", "Z"}
    assert _contour_signed_area(g.contours[0]) < 0  # an outer contour runs clockwise
