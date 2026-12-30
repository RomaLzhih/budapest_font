"""Put together every glyph of one style of Grand Mono London (Oxford Gothic + Bastarda Italic)."""

from __future__ import annotations

from grandmono.drawing import GlyphCanvas, PenStyle, pen_style
from grandmono.glyphs.box_drawing import BLEED, build_box_drawing_and_powerline
from grandmono.glyphs.latin_ext import build_latin_ext_and_symbols
from grandmono.glyphs.ligatures import build_ligatures
from grandmono.glyphs.signs import SIGNS, Cross, Signs
from grandmono.london.digits import build_digits
from grandmono.london.italic import build_italic_digits, build_italic_lowercase, build_italic_uppercase
from grandmono.london.kit import Lancet
from grandmono.london.latin import build_latin
from grandmono.london.lowercase import build_lowercase
from grandmono.london.punctuation import build_punctuation, dress, germandbls, pi
from grandmono.london.uppercase import build_uppercase
from grandmono.metrics import StyleConfig
from grandmono.spacing import settle


def assemble_london_glyphs(s: StyleConfig) -> tuple[dict[str, GlyphCanvas], dict[int, str]]:
    """All glyphs and the Unicode cmap of one London style, under the names builder.py expects."""
    from grandmono.builder import ASCII_CMAP  # the builder imports this module

    p = Lancet(s)
    pen = PenStyle(dot=p.pen_dot, soft_cap="butt", joint="mitre")  # gothic diamonds, flat cuts, sharp mitres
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
        glyphs["germandbls"], glyphs["pi"] = germandbls(s), pi(s)
        glyphs.update(build_latin(s, glyphs))
        ext_glyphs, ext_cmap = build_latin_ext_and_symbols(p, glyphs)
        dress(p, glyphs, ext_glyphs)
        glyphs.update(ext_glyphs)
        cmap.update(ext_cmap)
        cross = Cross(s.v_stem * 0.92, s.v_stem * 0.64, 34.0, s.h_stem * 0.88, s.h_stem * 1.40)
        signs = Signs(p, s, glyphs, build_lowercase, build_uppercase, build_digits, build_italic_lowercase, Lancet(s).lancet_ring, s.h_stem * 0.92, cross)
        glyphs.update(signs.all())
        cmap.update(SIGNS)
        glyphs.update(build_ligatures(p, glyphs))
    settle(glyphs, s)

    # Box Drawing, Block Elements & Powerline (always upright, bleeding 20u for seamless tiling)
    box_glyphs, box_cmap = build_box_drawing_and_powerline(s, BLEED)
    glyphs.update(box_glyphs)
    cmap.update(box_cmap)
    return glyphs, cmap
