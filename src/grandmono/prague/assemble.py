"""Put together every glyph of one Prague style."""

from __future__ import annotations

from grandmono.drawing import CARVED, GlyphCanvas, pen_style
from grandmono.glyphs.box_drawing import BLEED, build_box_drawing_and_powerline
from grandmono.glyphs.latin_ext import build_latin_ext_and_symbols
from grandmono.glyphs.ligatures import build_ligatures
from grandmono.glyphs.punctuation import slant_punctuation
from grandmono.glyphs.signs import SIGNS, Cross, Signs
from grandmono.metrics import StyleConfig
from grandmono.prague.digits import build_digits
from grandmono.prague.extras import germandbls, pi
from grandmono.prague.italic import build_italic_digits, build_italic_lowercase, build_italic_uppercase
from grandmono.prague.kit import Chisel
from grandmono.prague.latin import build_latin
from grandmono.prague.lowercase import build_lowercase
from grandmono.prague.punctuation import build_punctuation
from grandmono.prague.uppercase import build_uppercase


def assemble_prague_glyphs(s: StyleConfig) -> tuple[dict[str, GlyphCanvas], dict[int, str]]:
    """All glyphs and the Unicode cmap of one Prague style.

    Same glyph names and code points as builder.assemble_glyphs. The accents,
    symbols and ligatures come from the modules all members share; the pen
    style re-cuts their dots, stroke ends and corners for this member.
    """
    from grandmono.builder import ASCII_CMAP  # the builder imports this module

    glyphs: dict[str, GlyphCanvas] = {}
    cmap: dict[int, str] = dict(ASCII_CMAP)

    with pen_style(CARVED):
        glyphs.update(build_punctuation(s, build_uppercase(s)["S"]))
        if s.is_italic:
            slant_punctuation(glyphs, s)
            glyphs.update(build_italic_uppercase(s))
            glyphs.update(build_italic_lowercase(s))
            glyphs.update(build_italic_digits(s))
        else:
            glyphs.update(build_uppercase(s))
            glyphs.update(build_lowercase(s))
            glyphs.update(build_digits(s))

        glyphs["germandbls"], glyphs["pi"] = germandbls(s), pi(s)
        glyphs.update(build_latin(s, glyphs))
        ext_glyphs, ext_cmap = build_latin_ext_and_symbols(Chisel(s), glyphs)
        glyphs.update(ext_glyphs)
        cmap.update(ext_cmap)
        cross = Cross(s.v_stem * 1.06, s.v_stem * 0.68, s.v_stem * 0.48, s.h_stem * 0.80, s.h_stem * 1.34)
        signs = Signs(Chisel(s), s, glyphs, build_lowercase, build_uppercase, build_digits, build_italic_lowercase, Chisel(s).leaning, s.h_stem * 0.90, cross)
        glyphs.update(signs.all())
        cmap.update(SIGNS)

        glyphs.update(build_ligatures(Chisel(s), glyphs))

    # Box drawing, block elements and Powerline are shared by all members: default pen.
    box_glyphs, box_cmap = build_box_drawing_and_powerline(s, BLEED)
    glyphs.update(box_glyphs)
    cmap.update(box_cmap)

    return glyphs, cmap
