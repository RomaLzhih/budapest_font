"""Put together every glyph of one style of Grand Mono Copenhagen."""

from __future__ import annotations

from grandmono.copenhagen.digits import build_digits
from grandmono.copenhagen.kit import UncialKit
from grandmono.copenhagen.lowercase import build_lowercase
from grandmono.copenhagen.punctuation import build_punctuation, dress, germandbls, pi
from grandmono.copenhagen.uppercase import build_uppercase
from grandmono.drawing import GlyphCanvas, PenStyle, pen_style
from grandmono.glyphs.box_drawing import BLEED, build_box_drawing_and_powerline
from grandmono.glyphs.latin_ext import build_latin_ext_and_symbols
from grandmono.glyphs.ligatures import build_ligatures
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
        ext_glyphs, ext_cmap = build_latin_ext_and_symbols(p, glyphs)
        dress(p, glyphs, ext_glyphs)
        glyphs.update(ext_glyphs)
        cmap.update(ext_cmap)
        glyphs.update(build_ligatures(p, glyphs))
    settle(glyphs, s, room=-6.0 if s.is_italic else None)

    box_glyphs, box_cmap = build_box_drawing_and_powerline(s, BLEED)
    glyphs.update(box_glyphs)
    cmap.update(box_cmap)
    return glyphs, cmap
