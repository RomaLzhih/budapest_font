"""Put together every glyph of one style of Grand Mono Paris."""

from __future__ import annotations

from grandmono.drawing import GlyphCanvas, PenStyle, pen_style
from grandmono.glyphs.box_drawing import BLEED, build_box_drawing_and_powerline
from grandmono.glyphs.latin_ext import build_latin_ext_and_symbols
from grandmono.glyphs.ligatures import build_ligatures
from grandmono.metrics import StyleConfig
from grandmono.paris.digits import build_digits
from grandmono.paris.italic import build_italic_digits, build_italic_lowercase, build_italic_uppercase
from grandmono.paris.kit import Atelier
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
        glyphs["germandbls"], glyphs["pi"] = germandbls(s, lip=0.0), pi(s)
        ext_glyphs, ext_cmap = build_latin_ext_and_symbols(firm, glyphs)
        dress(p, glyphs, ext_glyphs)
        glyphs.update(ext_glyphs)
        cmap.update(ext_cmap)
        glyphs.update(build_ligatures(firm, glyphs))
    settle(glyphs, s)

    # Box Drawing, Block Elements & Powerline (always upright for seamless tiling)
    box_glyphs, box_cmap = build_box_drawing_and_powerline(s, BLEED)
    glyphs.update(box_glyphs)
    cmap.update(box_cmap)
    return glyphs, cmap
