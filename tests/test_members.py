"""The family has two members: Budapest and Prague."""

from __future__ import annotations

import pytest

from grandmono.metrics import BUDAPEST_STYLES, MEMBERS, PRAGUE_STYLES


def test_budapest_member():
    assert MEMBERS["budapest"] is BUDAPEST_STYLES and list(MEMBERS) == ["budapest", "prague"]
    assert all(s.design == "budapest" for s in BUDAPEST_STYLES.values())
    for key, s in BUDAPEST_STYLES.items():
        assert s.family_name == "Grand Mono Budapest" and s.postscript_name == "GrandMonoBudapest-" + key
        assert (s.advance, s.ascender, s.descender, s.cap_height, s.x_height) == (600, 880, -240, 692, 538)


@pytest.mark.parametrize(
    "key,v,h,thin",
    [("Regular", 92, 84, 70), ("Bold", 130, 112, 90), ("Italic", 89, 81, 72), ("BoldItalic", 126, 108, 90)],
)
def test_budapest_weights(key, v, h, thin):
    s = BUDAPEST_STYLES[key]
    assert (s.v_stem, s.h_stem, s.thin_stem) == (v, h, thin)
    assert s.h_stem >= 0.75 * s.v_stem


@pytest.mark.parametrize(
    "key,v,h,thin",
    [("Regular", 100, 76, 58), ("Bold", 138, 90, 76), ("Italic", 92, 74, 57), ("BoldItalic", 126, 84, 74)],
)
def test_prague_weights(key, v, h, thin):
    s = PRAGUE_STYLES[key]
    assert (s.v_stem, s.h_stem, s.thin_stem, s.design) == (v, h, thin, "prague")


def test_prague_names_and_cell():
    assert list(PRAGUE_STYLES) == list(BUDAPEST_STYLES)
    for key, s in PRAGUE_STYLES.items():
        o = BUDAPEST_STYLES[key]
        assert s.family_name == "Grand Mono Prague" and s.postscript_name == "GrandMonoPrague-" + key
        assert (s.style_name, s.weight_class, s.is_bold, s.is_italic, s.italic_angle) == (
            o.style_name, o.weight_class, o.is_bold, o.is_italic, o.italic_angle,
        )
        assert (s.advance, s.ascender, s.descender, s.cap_height, s.x_height, s.hairline, s.box_heavy) == (
            600, 880, -240, 700, 538, o.hairline, o.box_heavy,
        )
