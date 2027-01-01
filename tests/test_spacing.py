"""spacing.py: letters of London, Paris, Milan and Copenhagen stand where the white on their two sides looks alike."""

from __future__ import annotations

import pytest

import grandmono.spacing as spacing
from grandmono.builder import assemble_glyphs
from grandmono.drawing import GlyphCanvas
from grandmono.glyphs.latin_ext import DIACRITIC_SPECS
from grandmono.metrics import MEMBERS, PARIS_STYLES
from helpers import STYLE_KEYS

spaced = pytest.mark.parametrize("member", ["london", "paris", "milan", "copenhagen"])
every_style = pytest.mark.parametrize("key", STYLE_KEYS)


def _open_to_the_right(x0: float = 100.0, x1: float = 500.0) -> GlyphCanvas:
    """Like a c: centred by its outermost points, but its right side is mostly white."""
    g = GlyphCanvas(600)
    g.rect(x0, 0, x0 + 80, 500)
    g.rect(x0, 0, x1, 60)
    g.rect(x0, 440, x1, 500)
    return g


def test_white_is_measured_up_to_the_middle_of_the_cell_only():
    s, g = PARIS_STYLES["Regular"], _open_to_the_right()
    left, right = spacing.white(g, s, 500.0)
    assert left == pytest.approx(100.0) and 100.0 < right < spacing.DEEP


def test_an_open_side_draws_the_letter_towards_it():
    s, g = PARIS_STYLES["Regular"], _open_to_the_right()
    dx = spacing.shift(g, s, 500.0)
    assert spacing.NEAR <= dx <= spacing.FAR
    mirrored = g.copy()
    mirrored.scale(-1.0, 1.0, 300.0, 0.0)
    assert spacing.shift(mirrored, s, 500.0) == -dx


def test_no_letter_is_pushed_out_of_its_cell():
    s = PARIS_STYLES["Regular"]
    assert spacing.shift(_open_to_the_right(60.0, 560.0), s, 500.0) == 8.0  # 32 units from the edge
    assert spacing.shift(_open_to_the_right(60.0, 566.0), s, 500.0) == 0.0  # hardly any room is left: not worth it


@spaced
@every_style
def test_letters_stand_in_the_middle_of_their_white(monkeypatch, member, key):
    """Before, a c or an F of London stood up to 20 units off; now no letter that may move is far out."""
    s = MEMBERS[member][key]

    module, together = __import__(f"grandmono.{member}.assemble", fromlist=["settle"]), {}

    def off(glyphs):
        height = {**dict.fromkeys(spacing.LOWER, s.x_height), **({} if s.is_italic else dict.fromkeys(spacing.UPPER, s.cap_height))}
        out = {}
        for n, h in height.items():
            g = glyphs[n].copy()
            g.translate(-together.get("aside", 0.0) * (n not in together.get("stay", ())), 0.0)  # what moves all letters alike does not count
            a, b = spacing.white(g, s, float(h))
            out[n] = abs(a - b) / 2
        return out

    monkeypatch.setattr(module, "settle", lambda *a, **k: (together.update(k), spacing.settle(*a, **k)))
    after = off(assemble_glyphs(s)[0])
    together.clear()
    monkeypatch.setattr(module, "settle", lambda *a, **k: None)
    before = off(assemble_glyphs(s)[0])
    assert sum(after.values()) < sum(before.values())
    assert all(after[n] <= before[n] + 0.51 for n in after)


@spaced
@every_style
def test_accented_letters_move_with_their_letter(member, key):
    glyphs, _ = assemble_glyphs(MEMBERS[member][key])
    for _, name, base, _, _ in DIACRITIC_SPECS:
        n = len(glyphs[base].contours)
        for one, two in zip(glyphs[name].contours[:n], glyphs[base].contours):
            for p, q in zip(one, two):
                assert p[0] == q[0] and all(a == pytest.approx(b, abs=1e-6) for a, b in zip(p[1:], q[1:])), name
