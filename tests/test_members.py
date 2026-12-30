"""Each family member defines its own styles, cell width, heights, weights, and slant freely."""

from __future__ import annotations

import pytest

from grandmono.metrics import BUDAPEST_STYLES, MEMBERS

every_member = pytest.mark.parametrize("member", list(MEMBERS))


@every_member
def test_names_and_styles(member):
    assert list(MEMBERS[member]) == list(BUDAPEST_STYLES)
    for key, s in MEMBERS[member].items():
        o, city = BUDAPEST_STYLES[key], member.title()
        assert (s.design, s.family_name, s.postscript_name) == (member, f"Grand Mono {city}", f"GrandMono{city}-{key}")
        for value in ("style_name", "weight_class", "is_bold", "is_italic"):
            assert getattr(s, value) == getattr(o, value), value
        assert s.advance > 0 and s.ascender > 0 and s.descender < 0
        assert (s.italic_angle < 0) == s.is_italic or (not s.is_italic)

