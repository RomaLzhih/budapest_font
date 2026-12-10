"""The family has two members; the original's style table is left exactly as it was."""

from __future__ import annotations

import pytest

from budapest.metrics import BEITIE_STYLES, MEMBERS, STYLES


def test_original_untouched():
    assert MEMBERS["original"] is STYLES and list(MEMBERS) == ["original", "beitie"]
    assert all(s.design == "original" for s in STYLES.values())
    assert (STYLES["Regular"].v_stem, STYLES["Regular"].h_stem) == (98.0, 84.0)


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
