"""The donor fonts: where they are looked up, what a missing one reports, and how CJK is placed."""

from __future__ import annotations

from pathlib import Path

import pytest
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont

from grandmono import merger
from grandmono.merger import (
    SERIF_DONORS,
    SERIF_MEMBERS,
    DonorNotFound,
    check_donors,
    find_donor,
    inject_cjk_serif,
    resolve_serif_donors,
)
from grandmono.metrics import MEMBERS
from helpers import needs_donors

serif_members = pytest.mark.parametrize("member", ["prague", "london", "paris", "milan", "copenhagen"])


def test_find_donor_order(tmp_path, monkeypatch):
    (tmp_path / "d").mkdir()
    f = tmp_path / "d" / "X.ttf"
    f.write_bytes(b"0")
    monkeypatch.delenv("GRANDMONO_X", raising=False)
    assert find_donor("GRANDMONO_X", ["X.ttf"], [tmp_path / "d"]) == f
    g = tmp_path / "Y.ttf"
    g.write_bytes(b"0")
    monkeypatch.setenv("GRANDMONO_X", str(g))
    assert find_donor("GRANDMONO_X", ["X.ttf"], [tmp_path / "d"]) == g


@serif_members
def test_resolve_reports_all_missing(tmp_path, monkeypatch, member):  # Review Focus 3
    assert member in SERIF_MEMBERS
    for env, _ in SERIF_DONORS.values():
        monkeypatch.delenv(env, raising=False)
    with pytest.raises(DonorNotFound) as e:
        resolve_serif_donors(member, [tmp_path])
    assert all(env in str(e.value) for env, _ in SERIF_DONORS.values()) and "donors" in str(e.value)
    assert f"Grand Mono {member.title()} needs donor fonts" in str(e.value)


def test_every_member_has_its_donors_checked():
    assert set(SERIF_MEMBERS) | {"budapest"} == set(MEMBERS)
    with pytest.raises(ValueError):
        check_donors("vienna")


def test_check_budapest_donors(tmp_path, monkeypatch):  # Review Focus 3
    for name in ("DEFAULT_NF_REGULAR", "DEFAULT_NF_BOLD", "DEFAULT_NOTO_SANS_REG", "DEFAULT_NOTO_SANS_BOLD"):
        present = tmp_path / f"{name}.ttf"
        present.write_bytes(b"0")
        monkeypatch.setattr(merger, name, present)
    monkeypatch.setattr(merger, "DEFAULT_UKAI", tmp_path / "nowhere" / "ukai.ttc")
    check_donors("budapest")  # UKai is optional, as it always was: the Italic then takes its Chinese from Noto
    monkeypatch.setattr(merger, "DEFAULT_NOTO_SANS_REG", tmp_path / "nowhere" / "NotoSansCJK-Medium.ttc")
    with pytest.raises(DonorNotFound) as e:
        check_donors("budapest")
    assert "GRANDMONO_NOTO_MEDIUM" in str(e.value) and "NotoSansCJK-Medium.ttc" in str(e.value)
    assert "GRANDMONO_UKAI" not in str(e.value)


def test_find_font_rejects_a_fallback_from_fc_match(tmp_path, monkeypatch):  # Review Focus 3
    """fc-match never answers "not found": for a family it lacks it names its nearest fallback font."""
    fallback = tmp_path / "verdana.ttf"
    noto = tmp_path / "NotoSansCJK-Medium.ttc"
    for f in (fallback, noto):
        f.write_bytes(b"0")
    answers = {"Noto Sans CJK SC:style=Medium": (fallback, "Verdana")}

    def fake_fc_match(cmd, **kwargs):  # expands %{file} and %{family} the way fc-match -f does
        path, family = answers[cmd[-1]]
        return cmd[cmd.index("-f") + 1].replace("\\n", "\n").replace("%{file}", str(path)).replace("%{family}", family)

    monkeypatch.delenv("GRANDMONO_X", raising=False)
    monkeypatch.setattr(merger.shutil, "which", lambda name: "fc-match")
    monkeypatch.setattr(merger.subprocess, "check_output", fake_fc_match)
    nowhere = tmp_path / "nowhere" / "NotoSansCJK-Medium.ttc"
    assert merger._find_font("GRANDMONO_X", [nowhere], "Noto Sans CJK SC:style=Medium") == nowhere
    answers["Noto Sans CJK SC:style=Medium"] = (noto, "Noto Sans CJK SC,Noto Sans CJK SC Medium")
    assert merger._find_font("GRANDMONO_X", [nowhere], "Noto Sans CJK SC:style=Medium") == noto


def test_merged_glyphs_with_several_contours_carry_the_overlap_flag(prague_lite):
    """Donor glyphs follow the rule of the native ones (builder._canvas_to_ttglyph).

    The fonts shipped in dist/ carry OVERLAP_SIMPLE on every merged glyph with more than one
    contour. FreeType then oversamples the glyph instead of adding up the coverage of each
    contour, which shows in icons whose parts overlap.
    """
    gs = TTFont(prague_lite["Regular"]).getGlyphSet()
    same_place = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)
    ring = merger._copy_glyph_to_tt(gs, "o", same_place, is_cff=False)
    dot = merger._copy_glyph_to_tt(gs, "period", same_place, is_cff=False)
    assert ring.numberOfContours == 2 and ring.flags[0] & 0x40
    assert dot.numberOfContours == 1 and not dot.flags[0] & 0x40


# 帖 达 佩 斯 ， 。 and a mark the Kaiti donor lacks
SAMPLE = [0x5E16, 0x8FBE, 0x4F69, 0x65AF, 0xFF0C, 0x3002, 0x3031]


def _exact_bounds(font, cp):
    """True outline bounds; glyf xMin/xMax also count control points."""
    gs = font.getGlyphSet()
    pen = BoundsPen(gs)
    gs[font.getBestCmap()[cp]].draw(pen)
    return pen.bounds


@needs_donors
@serif_members
@pytest.mark.parametrize("key", ["Regular", "Bold", "Italic", "BoldItalic"])
def test_inject_sample(request, member, key):  # Review Focus 5
    s = MEMBERS[member][key]
    d = resolve_serif_donors(member)
    f = TTFont(request.getfixturevalue(member + "_lite")[key])
    song = d["song_bold" if s.is_bold else "song_regular"]
    kai = d["kai_bold" if s.is_bold else "kai_regular"] if s.is_italic else None
    assert inject_cjk_serif(f, s, song, kai, only=SAMPLE) == len(SAMPLE)
    cm = f.getBestCmap()
    assert all(f["hmtx"][cm[cp]][0] == 2400 for cp in SAMPLE)
    for cp in SAMPLE[:4]:  # ideographs stay inside the double cell
        x0, y0, x1, y1 = _exact_bounds(f, cp)
        assert 0 <= x0 and x1 <= 2400 and -480 <= y0 and y1 <= 1760


@needs_donors
def test_italic_uses_kaiti_and_falls_back_to_song(prague_lite):  # Review Focus 5
    d = resolve_serif_donors("prague")
    out = {}
    for key, kai in (("Regular", None), ("Italic", d["kai_regular"])):
        f = TTFont(prague_lite[key])
        inject_cjk_serif(f, MEMBERS["prague"][key], d["song_regular"], kai, only=[0x5E16, 0x3031])
        out[key] = f
    r, i = out["Regular"], out["Italic"]
    # Song against Kaiti
    assert r["glyf"][r.getBestCmap()[0x5E16]] != i["glyf"][i.getBestCmap()[0x5E16]]
    # the fallback is the same Song glyph, not slanted
    assert r["glyf"][r.getBestCmap()[0x3031]] == i["glyf"][i.getBestCmap()[0x3031]]
