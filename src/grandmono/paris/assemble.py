"""Put together every glyph of one style of Grand Mono Paris."""

from __future__ import annotations

from grandmono.drawing import GlyphCanvas, PenStyle, pen_style
from grandmono.glyphs.box_drawing import BLEED, build_box_drawing_and_powerline
from grandmono.glyphs.latin_ext import build_latin_ext_and_symbols
from grandmono.glyphs.ligatures import build_ligatures
from grandmono.glyphs.signs import SIGNS, Cross, Signs
from grandmono.metrics import StyleConfig
from grandmono.paris.digits import build_digits
from grandmono.paris.italic import build_italic_digits, build_italic_lowercase, build_italic_uppercase
from grandmono.paris.kit import Atelier
from grandmono.paris.latin import build_latin
from grandmono.paris.lowercase import build_lowercase
from grandmono.paris.punctuation import build_punctuation, dress, germandbls, pi, sturdy
from grandmono.paris.uppercase import build_uppercase
from grandmono.spacing import settle


def assemble_paris_glyphs(s: StyleConfig) -> tuple[dict[str, GlyphCanvas], dict[int, str]]:
    """All glyphs and the Unicode cmap of one Paris style, under the names builder.py expects."""
    from grandmono.builder import ASCII_CMAP  # the builder imports this module

    p, firm = Atelier(s), Atelier(sturdy(s))  # firm: for operators and arrows, whose lines stand alone
    pen = PenStyle(dot=p.bead, soft_cap="butt", joint="mitre")  # pearls, flat ends, sharp corners
    glyphs: dict[str, GlyphCanvas] = {}
    cmap: dict[int, str] = dict(ASCII_CMAP)
    with pen_style(pen):
        glyphs.update(build_punctuation(s))
        if s.is_italic:
            glyphs.update(build_italic_uppercase(s))
            glyphs.update(build_italic_lowercase(s))
            glyphs.update(build_italic_digits(s))
        else:
            glyphs.update(build_uppercase(s))
            glyphs.update(build_lowercase(s))
            glyphs.update(build_digits(s))
        glyphs["germandbls"], glyphs["pi"] = germandbls(s, lip=0.0), pi(s, 1.0)
        glyphs.update(build_latin(s, glyphs))
        ext_glyphs, ext_cmap = build_latin_ext_and_symbols(firm, glyphs)
        dress(p, glyphs, ext_glyphs)
        glyphs.update(ext_glyphs)
        cmap.update(ext_cmap)
        cross = Cross(s.v_stem * 0.76, s.v_stem * 0.52, s.v_stem * 0.34, s.h_stem * 0.92, s.h_stem * 1.60, True)
        signs = Signs(firm, s, glyphs, build_lowercase, build_uppercase, build_digits, build_italic_lowercase, Atelier(s).blossom_ring, s.h_stem, cross)
        glyphs.update(signs.all())
        cmap.update(SIGNS)
        glyphs.update(build_ligatures(firm, glyphs))
    settle(glyphs, s, aside=0.0 if s.is_italic else p.pick(-11.5, 3.8), stay=("m",))  # m has a place of its own, see lowercase.py

    # Box Drawing, Block Elements & Powerline (always upright for seamless tiling)
    box_glyphs, box_cmap = build_box_drawing_and_powerline(s, BLEED)
    glyphs.update(box_glyphs)
    cmap.update(box_cmap)
    return glyphs, cmap
