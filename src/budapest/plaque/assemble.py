"""Put together every glyph of one Plaque style."""

from __future__ import annotations

from budapest.drawing import ENGRAVED, GlyphCanvas, pen_style
from budapest.glyphs.box_drawing import build_box_drawing_and_powerline
from budapest.glyphs.latin_ext import build_latin_ext_and_symbols
from budapest.glyphs.ligatures import build_ligatures
from budapest.glyphs.punctuation import slant_punctuation
from budapest.metrics import StyleConfig
from budapest.plaque.bit import soften
from budapest.plaque.digits import build_digits
from budapest.plaque.extras import build_marked_letters, pi, sharp_s
from budapest.plaque.italic import build_italic_digits, build_italic_lowercase, build_italic_uppercase
from budapest.plaque.kit import Cutter
from budapest.plaque.lowercase import build_lowercase
from budapest.plaque.punctuation import build_punctuation
from budapest.plaque.uppercase import build_uppercase


def assemble_plaque_glyphs(s: StyleConfig) -> tuple[dict[str, GlyphCanvas], dict[int, str]]:
    """All glyphs and the Unicode cmap of one Plaque style, under the names builder.py expects."""
    from budapest.builder import ASCII_CMAP  # the builder imports this module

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
        ext_glyphs, ext_cmap = build_latin_ext_and_symbols(Cutter(s), glyphs)
        glyphs.update(ext_glyphs)
        cmap.update(ext_cmap)
        glyphs.update(build_marked_letters(s, glyphs))
        glyphs.update(build_ligatures(Cutter(s), glyphs))

    # One turning bit cuts it all: strokes end round, and so do outer corners.
    for name, g in glyphs.items():
        if name != ".notdef":
            glyphs[name] = soften(g, s.v_stem / 2)
    if not s.is_italic:  # the bit takes more off the leg of k than off its stem
        for name in ("k", "K"):
            glyphs[name].center_x_in_cell()

    # Box Drawing, Block Elements & Powerline (always upright for seamless tiling)
    box_glyphs, box_cmap = build_box_drawing_and_powerline(s)
    glyphs.update(box_glyphs)
    cmap.update(box_cmap)

    return glyphs, cmap
