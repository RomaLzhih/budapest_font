"""The family has two members: Plaque and Beitie."""

from __future__ import annotations

import pytest

from budapest.metrics import BEITIE_STYLES, MEMBERS, PLAQUE_STYLES, STYLES


def test_plaque_member():
    assert MEMBERS["plaque"] is PLAQUE_STYLES is STYLES and list(MEMBERS) == ["plaque", "beitie"]
    assert all(s.design == "plaque" for s in PLAQUE_STYLES.values())
    for key, s in PLAQUE_STYLES.items():
        assert s.family_name == "Budapest Mono Plaque" and s.postscript_name == "BudapestMonoPlaque-" + key
        assert (s.advance, s.ascender, s.descender, s.cap_height, s.x_height) == (600, 880, -240, 692, 538)


@pytest.mark.parametrize(
    "key,v,h,thin",
    [("Regular", 92, 84, 70), ("Bold", 130, 112, 90), ("Italic", 89, 81, 72), ("BoldItalic", 126, 108, 90)],
)
def test_plaque_weights(key, v, h, thin):
    s = PLAQUE_STYLES[key]
    assert (s.v_stem, s.h_stem, s.thin_stem) == (v, h, thin)
    assert s.h_stem >= 0.75 * s.v_stem


@pytest.mark.parametrize(
    "key,v,h,thin",
    [("Regular", 100, 76, 58), ("Bold", 138, 90, 76), ("Italic", 92, 74, 57), ("BoldItalic", 126, 84, 74)],
)
def test_beitie_weights(key, v, h, thin):
    s = BEITIE_STYLES[key]
    assert (s.v_stem, s.h_stem, s.thin_stem, s.design) == (v, h, thin, "beitie")


def test_beitie_names_and_cell():
    assert list(BEITIE_STYLES) == list(STYLES)
    for key, s in BEITIE_STYLES.items():
        o = STYLES[key]
        assert s.family_name == "Budapest Mono Beitie" and s.postscript_name == "BudapestMonoBeitie-" + key
        assert (s.style_name, s.weight_class, s.is_bold, s.is_italic, s.italic_angle) == (
            o.style_name, o.weight_class, o.is_bold, o.is_italic, o.italic_angle,
        )
        assert (s.advance, s.ascender, s.descender, s.cap_height, s.x_height, s.hairline, s.box_heavy) == (
            600, 880, -240, 700, 538, o.hairline, o.box_heavy,
        )
