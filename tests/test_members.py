"""The family has two members: Plaque and Beitie."""

from __future__ import annotations

import pytest

from budapest.metrics import BEITIE_STYLES, MEMBERS, PLAQUE_STYLES, STYLES


def test_plaque_member():
    assert MEMBERS["plaque"] is PLAQUE_STYLES is STYLES and list(MEMBERS) == ["plaque", "beitie"]
    assert all(s.design == "plaque" for s in PLAQUE_STYLES.values())
    for key, s in PLAQUE_STYLES.items():
        assert s.family_name == "Budapest Mono Plaque" and s.postscript_name == "BudapestMonoPlaque-" + key
        assert (s.advance, s.ascender, s.descender, s.cap_height, s.x_height) == (660, 880, -240, 700, 530)


@pytest.mark.parametrize(
    "key,v,h,thin",
    [("Regular", 95, 86, 70), ("Bold", 134, 114, 92), ("Italic", 92, 83, 72), ("BoldItalic", 130, 110, 92)],
)
def test_plaque_weights(key, v, h, thin):
    s = PLAQUE_STYLES[key]
    assert (s.v_stem, s.h_stem, s.thin_stem) == (v, h, thin)
    assert s.h_stem >= 0.75 * s.v_stem


@pytest.mark.parametrize(
    "key,v,h,thin",
    [("Regular", 96, 76, 58), ("Bold", 132, 88, 76), ("Italic", 92, 74, 57), ("BoldItalic", 126, 84, 74)],
)
def test_beitie_weights(key, v, h, thin):
    s = BEITIE_STYLES[key]
    assert (s.v_stem, s.h_stem, s.thin_stem, s.design) == (v, h, thin, "beitie")


# Pixels per em in the author's terminal: Ghostty at 10 pt on a 3840x2160 screen
# at scale 1.5 with a text-scaling factor of 1.23 (177 dpi).
AUTHOR_TERMINAL_PPEM = 24.58


@pytest.mark.parametrize("key", ["Regular", "Bold", "Italic", "BoldItalic"])
def test_beitie_thin_bars_hold_in_the_authors_terminal(key):
    """A thin bar near 1.5 px is one solid row of pixels and one half-lit row.

    Grayscale antialiasing on a dark theme shows that as a dim, frayed stroke
    next to solid stems. The Regular's first thin strokes (h_stem 62) were
    1.5 px here. Thin bars must stay at 1.75 px or more.
    """
    from budapest.beitie.kit import Proportions

    thin_bar_px = Proportions(BEITIE_STYLES[key]).hb * AUTHOR_TERMINAL_PPEM / 1000
    assert thin_bar_px >= 1.75


@pytest.mark.parametrize("key", ["Regular", "Bold", "Italic", "BoldItalic"])
def test_plaque_thin_strokes_hold_in_the_authors_terminal(key):
    """The same limit for Plaque: its thinnest bars (the arches of m) and the upstrokes of its cursive."""
    s = PLAQUE_STYLES[key]
    thinnest = min(0.90 * s.h_stem, s.thin_stem) if s.is_italic else 0.90 * s.h_stem
    assert thinnest * AUTHOR_TERMINAL_PPEM / 1000 >= 1.75


def test_beitie_names_and_cell():
    assert list(BEITIE_STYLES) == list(STYLES)
    for key, s in BEITIE_STYLES.items():
        o = STYLES[key]
        assert s.family_name == "Budapest Mono Beitie" and s.postscript_name == "BudapestMonoBeitie-" + key
        assert (s.style_name, s.weight_class, s.is_bold, s.is_italic, s.italic_angle) == (
            o.style_name, o.weight_class, o.is_bold, o.is_italic, o.italic_angle,
        )
        assert (s.advance, s.ascender, s.descender, s.cap_height, s.x_height, s.hairline, s.box_heavy) == (
            600, 880, -240, 725, 560, o.hairline, o.box_heavy,
        )
