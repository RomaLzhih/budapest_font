"""Put together every glyph of one Beitie style."""

from __future__ import annotations

from budapest.beitie.digits import build_digits
from budapest.beitie.extras import bleed_box, germandbls, is_bleed_target, pi
from budapest.beitie.italic import build_italic_digits, build_italic_lowercase, build_italic_uppercase
from budapest.beitie.kit import Chisel
from budapest.beitie.lowercase import build_lowercase
from budapest.beitie.punctuation import build_punctuation
from budapest.beitie.uppercase import build_uppercase
from budapest.drawing import CARVED, GlyphCanvas, pen_style
from budapest.glyphs.box_drawing import build_box_drawing_and_powerline
from budapest.glyphs.latin_ext import build_latin_ext_and_symbols
from budapest.glyphs.ligatures import build_ligatures
from budapest.glyphs.punctuation import slant_punctuation
from budapest.metrics import StyleConfig


def assemble_beitie_glyphs(s: StyleConfig) -> tuple[dict[str, GlyphCanvas], dict[int, str]]:
    """All glyphs and the Unicode cmap of one Beitie style.

    Same glyph names and code points as builder.assemble_glyphs. The accents,
    symbols and ligatures come from the modules both members share; the pen
    style re-cuts their dots, stroke ends and corners for this member.
    """
    from budapest.builder import ASCII_CMAP  # the builder imports this module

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
        ext_glyphs, ext_cmap = build_latin_ext_and_symbols(Chisel(s), glyphs)
        glyphs.update(ext_glyphs)
        cmap.update(ext_cmap)

        glyphs.update(build_ligatures(Chisel(s), glyphs))

    # Box drawing, block elements and Powerline are shared by both members: default pen.
    box_glyphs, box_cmap = build_box_drawing_and_powerline(s)
    for name, g in box_glyphs.items():
        if is_bleed_target(name):
            bleed_box(g, s)   # this member lets them overlap the neighbouring cells
    glyphs.update(box_glyphs)
    cmap.update(box_cmap)

    return glyphs, cmap
