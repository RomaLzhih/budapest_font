"""Put together every glyph of one Budapest style."""

from __future__ import annotations

from grandmono.budapest.bit import soften
from grandmono.budapest.digits import build_digits
from grandmono.budapest.extras import build_marked_letters, pi, sharp_s
from grandmono.budapest.italic import build_italic_digits, build_italic_lowercase, build_italic_uppercase
from grandmono.budapest.kit import Cutter
from grandmono.budapest.latin import bit, build_latin
from grandmono.budapest.lowercase import build_lowercase
from grandmono.budapest.punctuation import build_punctuation
from grandmono.budapest.uppercase import build_uppercase
from grandmono.drawing import ENGRAVED, GlyphCanvas, pen_style
from grandmono.glyphs.box_drawing import build_box_drawing_and_powerline
from grandmono.glyphs.latin_ext import build_latin_ext_and_symbols
from grandmono.glyphs.ligatures import build_ligatures
from grandmono.glyphs.punctuation import slant_punctuation
from grandmono.glyphs.signs import SIGNS, Cross, Signs
from grandmono.metrics import StyleConfig


def assemble_budapest_glyphs(s: StyleConfig) -> tuple[dict[str, GlyphCanvas], dict[int, str]]:
    """All glyphs and the Unicode cmap of one Budapest style, under the names builder.py expects."""
    from grandmono.builder import ASCII_CMAP  # the builder imports this module

    glyphs: dict[str, GlyphCanvas] = {}
    cmap: dict[int, str] = dict(ASCII_CMAP)

    with pen_style(ENGRAVED):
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

        glyphs["germandbls"], glyphs["pi"] = sharp_s(s), pi(s)
        glyphs.update(build_latin(s, glyphs))
        ext_glyphs, ext_cmap = build_latin_ext_and_symbols(Cutter(s), glyphs)
        glyphs.update(ext_glyphs)
        cmap.update(ext_cmap)
        glyphs.update(build_marked_letters(s, glyphs))
        cross = Cross(s.v_stem * 0.92, s.v_stem * 0.92, s.v_stem * 0.92, s.h_stem * 0.92, s.h_stem * 0.92)
        signs = Signs(Cutter(s), s, glyphs, build_lowercase, build_uppercase, build_digits, build_italic_lowercase, Cutter(s).ring, s.h_stem * 0.88, cross)
        glyphs.update(signs.all())
        cmap.update(SIGNS)
        glyphs.update(build_ligatures(Cutter(s), glyphs))

    # One turning bit cuts it all: strokes end round, and so do outer corners.
    for name, g in glyphs.items():
        if name != ".notdef":
            glyphs[name] = soften(g, bit(s, name))
    if not s.is_italic:  # the bit takes more off the leg of k than off its stem
        for name in ("k", "K", "kcommaaccent", "Kcommaaccent"):
            glyphs[name].center_x_in_cell()

    # Box Drawing, Block Elements & Powerline (always upright for seamless tiling)
    box_glyphs, box_cmap = build_box_drawing_and_powerline(s)
    glyphs.update(box_glyphs)
    cmap.update(box_cmap)

    return glyphs, cmap
