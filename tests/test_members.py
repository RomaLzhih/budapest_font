"""The family has four members. They share the cell and the line; each has heights, weights and a slant of its own."""

from __future__ import annotations

import pytest

from grandmono.metrics import BUDAPEST_STYLES, MEMBERS

# capitals and figures, x-height, ascenders, descenders, angle of the italics; upright, level and thin strokes
LOOK = {
    "budapest": (692, 538, 770, -205, -11.0, {"Regular": (92, 84, 70), "Bold": (130, 112, 90), "Italic": (89, 81, 72), "BoldItalic": (126, 108, 90)}),
    "prague": (700, 538, 800, -212, -11.0, {"Regular": (100, 76, 58), "Bold": (138, 90, 76), "Italic": (92, 74, 57), "BoldItalic": (126, 84, 74)}),
    "london": (731, 538, 808, -231, -12.0, {"Regular": (108, 64, 54), "Bold": (144, 78, 66), "Italic": (98, 60, 50), "BoldItalic": (134, 74, 62)}),
    "paris": (731, 500, 846, -231, -15.0, {"Regular": (116, 44, 40), "Bold": (152, 52, 46), "Italic": (104, 40, 38), "BoldItalic": (138, 48, 44)}),
}
every_member = pytest.mark.parametrize("member", list(LOOK))


def test_the_family():
    assert list(MEMBERS) == list(LOOK)


@every_member
def test_names_and_cell(member):
    assert list(MEMBERS[member]) == list(BUDAPEST_STYLES)
    for key, s in MEMBERS[member].items():
        o, city = BUDAPEST_STYLES[key], member.title()
        assert (s.design, s.family_name, s.postscript_name) == (member, f"Grand Mono {city}", f"GrandMono{city}-{key}")
        # whatever would move the text or its lines is the same in every member
        for value in ("style_name", "weight_class", "is_bold", "is_italic", "hairline", "box_heavy", "underline_pos", "underline_thickness"):
            assert getattr(s, value) == getattr(o, value), value
        assert (s.advance, s.ascender, s.descender) == (600, 880, -240)


@every_member
def test_heights_and_weights(member):
    *heights, slant, weights = LOOK[member]
    for key, s in MEMBERS[member].items():
        assert [s.cap_height, s.x_height, s.asc_height, s.desc_depth] == heights and s.fig_height == s.cap_height
        assert s.italic_angle == (slant if s.is_italic else 0)
        assert (s.v_stem, s.h_stem, s.thin_stem) == weights[key]


def test_the_contrast_tells_the_members_apart():
    """Level strokes over upright ones: 91%, 76%, 58% and 33% in the Regular. Budapest never falls below 75%."""
    for key in BUDAPEST_STYLES:
        shares = [MEMBERS[member][key].h_stem / MEMBERS[member][key].v_stem for member in LOOK]
        assert shares[0] >= 0.75 and all(a - b >= 0.10 for a, b in zip(shares, shares[1:])), (key, shares)
