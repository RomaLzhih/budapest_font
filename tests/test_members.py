"""The family has two members: Plaque and Beitie."""

from __future__ import annotations

import pytest

from budapest.metrics import BEITIE_STYLES, MEMBERS, PLAQUE_STYLES, STYLES


def test_plaque_member():
    assert MEMBERS["plaque"] is PLAQUE_STYLES is STYLES and list(MEMBERS) == ["plaque", "beitie"]
    assert all(s.design == "plaque" for s in PLAQUE_STYLES.values())
    assert (PLAQUE_STYLES["Regular"].v_stem, PLAQUE_STYLES["Regular"].h_stem) == (98.0, 84.0)
    for key, s in PLAQUE_STYLES.items():
        assert s.family_name == "Budapest Mono Plaque" and s.postscript_name == "BudapestMonoPlaque-" + key


@pytest.mark.parametrize(
    "key,v,h,thin",
    [("Regular", 96, 62, 58), ("Bold", 132, 88, 76), ("Italic", 92, 60, 57), ("BoldItalic", 126, 84, 74)],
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
            600, 880, -240, 725, 560, o.hairline, o.box_heavy,
        )
