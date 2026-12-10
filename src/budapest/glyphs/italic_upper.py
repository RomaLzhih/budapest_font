"""Italic uppercase A-Z, italic digits 0-9, and italicized punctuation.

Uppercase and digits combine our Viennese Engraved Semi-Serif architecture
with an 11-degree calligraphic slant and balanced cell centering so they
harmonize effortlessly with the true cursive lowercase.
"""

from __future__ import annotations

from budapest.drawing import GlyphCanvas
from budapest.glyphs.digits import build_digits
from budapest.glyphs.punctuation import build_punctuation
from budapest.glyphs.uppercase import build_uppercase
from budapest.metrics import StyleConfig


def build_italic_uppercase(s: StyleConfig) -> dict[str, GlyphCanvas]:
    glyphs = build_uppercase(s)
    pivot_y = s.cap_height * 0.45
    for name, g in glyphs.items():
        g.shear(s.italic_angle, pivot_y=pivot_y)
        # Keep optical center inside 600-unit cell so slanted caps never clip
        b = g.bounds()
        if b:
            cur_cx = (b[0] + b[2]) * 0.5
            # Slight rightward lean looks natural for italic while avoiding overhang
            target_cx = s.cx + 10.0
            g.translate(target_cx - cur_cx, 0.0)
    return glyphs


def build_italic_digits(s: StyleConfig) -> dict[str, GlyphCanvas]:
    glyphs = build_digits(s)
    pivot_y = s.fig_height * 0.45
    for name, g in glyphs.items():
        g.shear(s.italic_angle, pivot_y=pivot_y)
        b = g.bounds()
        if b:
            cur_cx = (b[0] + b[2]) * 0.5
            g.translate((s.cx + 6.0) - cur_cx, 0.0)
    return glyphs


# Punctuation glyphs that benefit from matching italic slant
_SLANTED_PUNCT = {
    "exclam", "quotedbl", "numbersign", "dollar", "percent", "ampersand",
    "quotesingle", "comma", "period", "colon", "semicolon", "question",
    "at", "grave", "parenleft", "parenright", "braceleft", "braceright",
    "bracketleft", "bracketright",
}


def build_italic_punctuation(s: StyleConfig) -> dict[str, GlyphCanvas]:
    glyphs = build_punctuation(s)
    pivot_y = s.x_height * 0.5
    for name in _SLANTED_PUNCT:
        if name in glyphs:
            g = glyphs[name]
            # Gentler slant on brackets so paired code delimiters stay clean
            ang = s.italic_angle * (0.55 if "paren" in name or "bracket" in name or "brace" in name else 0.90)
            g.shear(ang, pivot_y=pivot_y)
    return glyphs
