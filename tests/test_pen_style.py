"""The pen-style switch of the drawing layer: dots, soft caps, and how strokes join."""

from __future__ import annotations

import pytest

from grandmono import drawing
from grandmono.drawing import CARVED, SOFT, GlyphCanvas, PenStyle, current_pen_style, pen_style

A, T, B = (0.0, 100.0), (100.0, 0.0), (0.0, -100.0)


def test_default_strokes_equals_soft_capsules():
    g1, g2 = GlyphCanvas(600), GlyphCanvas(600)
    g1.capsule(A, T, 20, cap="soft")
    g1.capsule(B, T, 20, cap="soft")
    g2.strokes([(A, T), (B, T)], 20)
    assert g1.contours == g2.contours


def test_mitre_chevron():
    g = GlyphCanvas(600)
    with pen_style(CARVED):
        g.strokes([(A, T), (B, T)], 20)
    assert len(g.contours) == 1 and all(c[0] in "MLZ" for c in g.contours[0])
    pts = [c[1] for c in g.contours[0] if c[0] in "ML"]
    assert len(pts) == 6
    x0, y0, x1, y1 = g.bounds()
    # apex at T + r; free ends cut vertically through A and B
    assert abs(x1 - 110.0) < 1e-6 and abs(x0) < 1e-6
    assert sorted((round(x, 6), round(y, 6)) for x, y in pts) == sorted((round(x, 6), round(-y, 6)) for x, y in pts)
    assert sum(1 for x, _ in pts if abs(x) < 1e-6) == 4  # two points per arm on the cut


def test_mitre_closed_loops():
    d = [(-100.0, 0.0), (0.0, 60.0), (100.0, 0.0), (0.0, -60.0)]
    g, t = GlyphCanvas(600), GlyphCanvas(600)
    with pen_style(CARVED):
        g.strokes([(d[i], d[(i + 1) % 4]) for i in range(4)], 20)
        # a triangle given in mixed directions, as ligatures.py does
        t.strokes([(A, T), (B, T), (B, A)], 20)
    assert len(g.contours) == 2 and len(t.contours) == 2
    assert tuple(round(v, 6) for v in g.bounds()) == (-110.0, -70.0, 110.0, 70.0)


def test_mitre_rejects_a_three_way_junction():
    with pen_style(CARVED), pytest.raises(ValueError):
        GlyphCanvas(600).strokes([(A, T), (B, T), ((200.0, 0.0), T)], 20)


def test_lozenge_dot_and_butt_cap():
    g = GlyphCanvas(600)
    with pen_style(CARVED):
        g.dot_oval(300, 66, r=64)
        assert drawing._cap_arc((0, 1), (0, -1), (1, 0), "soft") == [("L", (0, -1))]
    assert g.bounds() == pytest.approx((300 - 64 * 1.16, 66 - 64 * 1.30, 300 + 64 * 1.16, 66 + 64 * 1.30))
    assert all(c[0] in "MLZ" for c in g.contours[0])


def test_a_member_may_bring_its_own_dot():
    g = GlyphCanvas(600)
    with pen_style(PenStyle(dot=lambda g, x, y, r: g.rect(x - r, y - r, x + r, y + r))):
        g.dot_oval(300, 66, r=64)
    assert g.bounds() == (236, 2, 364, 130) and all(c[0] in "MLZ" for c in g.contours[0])


def test_style_is_restored():
    with pytest.raises(RuntimeError):
        with pen_style(CARVED):
            raise RuntimeError
    assert current_pen_style() == SOFT
