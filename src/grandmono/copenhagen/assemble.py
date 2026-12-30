"""Put together every glyph of one style of Grand Mono Copenhagen."""

from __future__ import annotations

from grandmono.copenhagen.digits import build_digits
from grandmono.copenhagen.kit import UncialKit
from grandmono.copenhagen.latin import build_latin
from grandmono.copenhagen.lowercase import build_lowercase
from grandmono.copenhagen.punctuation import build_punctuation, dress, germandbls, pi
from grandmono.copenhagen.uppercase import build_uppercase
from grandmono.drawing import GlyphCanvas, PenStyle, pen_style
from grandmono.glyphs.box_drawing import BLEED, build_box_drawing_and_powerline
from grandmono.glyphs.latin_ext import build_latin_ext_and_symbols
from grandmono.glyphs.ligatures import build_ligatures
from grandmono.glyphs.signs import SIGNS, Cross, Signs
from grandmono.metrics import StyleConfig
from grandmono.spacing import settle


def assemble_copenhagen_glyphs(s: StyleConfig) -> tuple[dict[str, GlyphCanvas], dict[int, str]]:
    """All glyphs and the Unicode cmap of one Copenhagen style, under the names builder.py expects."""
    from grandmono.builder import ASCII_CMAP

    p = UncialKit(s)
    pen = PenStyle(dot=p.dot, soft_cap="butt", joint="mitre")
    glyphs: dict[str, GlyphCanvas] = {}
    cmap: dict[int, str] = dict(ASCII_CMAP)
    with pen_style(pen):
        glyphs.update(build_punctuation(s))
        glyphs.update(build_uppercase(s))
        glyphs.update(build_lowercase(s))
        glyphs.update(build_digits(s))
        glyphs["germandbls"], glyphs["pi"] = germandbls(s), pi(s)
        glyphs.update(build_latin(s, glyphs))
        ext_glyphs, ext_cmap = build_latin_ext_and_symbols(p, glyphs)
        dress(p, glyphs, ext_glyphs)
        glyphs.update(ext_glyphs)
        cmap.update(ext_cmap)
        cross = Cross(s.v_stem * 0.92, s.v_stem * 0.62, s.v_stem * 0.38, s.h_stem * 0.80, s.h_stem * 1.36, True)
        signs = Signs(p, s, glyphs, build_lowercase, build_uppercase, build_digits, build_lowercase, UncialKit(s).ring, s.h_stem * 0.90, cross)
        glyphs.update(signs.all())
        cmap.update(SIGNS)
        glyphs.update(build_ligatures(p, glyphs))
    settle(glyphs, s, room=-6.0 if s.is_italic else None)

    box_glyphs, box_cmap = build_box_drawing_and_powerline(s, BLEED)
    glyphs.update(box_glyphs)
    cmap.update(box_cmap)
    return glyphs, cmap
