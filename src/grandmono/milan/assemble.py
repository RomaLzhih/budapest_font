"""Put together every glyph of one style of Grand Mono Milan."""

from __future__ import annotations

from grandmono.drawing import GlyphCanvas, PenStyle, pen_style
from grandmono.glyphs.box_drawing import BLEED, build_box_drawing_and_powerline
from grandmono.glyphs.latin_ext import build_latin_ext_and_symbols
from grandmono.glyphs.ligatures import build_ligatures
from grandmono.glyphs.signs import SIGNS, Cross, Signs
from grandmono.metrics import StyleConfig
from grandmono.milan.digits import build_digits
from grandmono.milan.italic import build_italic_digits, build_italic_lowercase, build_italic_uppercase
from grandmono.milan.kit import Scala
from grandmono.milan.latin import build_latin
from grandmono.milan.lowercase import build_lowercase
from grandmono.milan.punctuation import build_punctuation, dress, germandbls, pi, sturdy
from grandmono.milan.uppercase import build_uppercase
from grandmono.spacing import settle


def assemble_milan_glyphs(s: StyleConfig) -> tuple[dict[str, GlyphCanvas], dict[int, str]]:
    """All glyphs and the Unicode cmap of one Milan style, under the names builder.py expects."""
    from grandmono.builder import ASCII_CMAP

    p, firm = Scala(s), Scala(sturdy(s))
    pen = PenStyle(dot=p.dot, soft_cap="butt", joint="mitre")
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
        ext_glyphs, ext_cmap = build_latin_ext_and_symbols(firm, glyphs)
        dress(p, glyphs, ext_glyphs)
        glyphs.update(ext_glyphs)
        cmap.update(ext_cmap)
        cross = Cross(s.v_stem * 0.94, s.v_stem * 0.66, s.v_stem * 0.44, s.h_stem * 1.44, s.h_stem * 2.10, True)
        signs = Signs(firm, s, glyphs, build_lowercase, build_uppercase, build_digits, build_italic_lowercase, Scala(s).ribbon_ring, s.h_stem * 1.58, cross)
        glyphs.update(signs.all())
        cmap.update(SIGNS)
        glyphs.update(build_ligatures(firm, glyphs))
    settle(glyphs, s, room=-6.0 if s.is_italic else None)  # the italic is wide and leans out of its cells anyway

    box_glyphs, box_cmap = build_box_drawing_and_powerline(s, BLEED)
    glyphs.update(box_glyphs)
    cmap.update(box_cmap)
    return glyphs, cmap
