"""The glyph modules both members share: joined strokes and the two base-set seams."""

from __future__ import annotations

from budapest.drawing import CARVED, GlyphCanvas, pen_style
from budapest.beitie.italic import build_italic_digits, build_italic_lowercase, build_italic_uppercase
from budapest.glyphs.latin_ext import build_latin_ext_and_symbols
from budapest.glyphs.ligatures import build_ligatures
from budapest.glyphs.punctuation import build_italic_punctuation
from budapest.metrics import BEITIE_STYLES


def _base(s):
    """A base set with neither a dotless i nor a sharp s of its own."""
    g = {}
    for build in (build_italic_punctuation, build_italic_uppercase, build_italic_lowercase, build_italic_digits):
        g.update(build(s))
    return g


def test_latin_ext_takes_dotlessi_and_germandbls_from_the_base_set():
    s = BEITIE_STYLES["Italic"]
    base = _base(s)
    mark_i, mark_ss = GlyphCanvas(600), GlyphCanvas(600)
    mark_i.rect(250, 0, 350, 560)
    mark_ss.rect(100, 0, 500, 700)
    ext, cmap = build_latin_ext_and_symbols(s, {**base, "dotlessi": mark_i, "germandbls": mark_ss})
    assert ext["dotlessi"].contours == mark_i.contours and ext["germandbls"].contours == mark_ss.contours
    assert ext["iacute"].contours[0] == mark_i.contours[0]
    assert cmap[0x0131] == "dotlessi" and cmap[0x00DF] == "germandbls"
    plain, _ = build_latin_ext_and_symbols(s, base)
    assert plain["dotlessi"].contours != mark_i.contours and plain["germandbls"].contours != mark_ss.contours


def test_joined_strokes_become_one_mitred_shape_under_the_carved_pen():
    s = BEITIE_STYLES["Regular"]
    base = _base(s)
    with pen_style(CARVED):
        ext, _ = build_latin_ext_and_symbols(s, base)
        liga = build_ligatures(s, {**base, **ext})
    shapes = [ext["guillemotleft"], liga["less_greater.liga"], liga["bar_greater.liga"]]
    # two chevrons; a ring; a ring. Before: 4, 4 and 3 separate bars.
    assert [len(g.contours) for g in shapes] == [2, 2, 2]
    assert all(cmd[0] in "MLZ" for g in shapes for c in g.contours for cmd in c)
