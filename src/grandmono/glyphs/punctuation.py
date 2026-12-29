"""The ASCII punctuation both members start from.

Each member draws $ % * < > ? @ ^ { } ~ itself, and redraws what else needs a
shape of its own, in its punctuation.py.
"""

from __future__ import annotations

from grandmono.drawing import GlyphCanvas
from grandmono.metrics import StyleConfig


def build_punctuation(s: StyleConfig) -> dict[str, GlyphCanvas]:
    glyphs: dict[str, GlyphCanvas] = {}
    v = s.v_stem
    h = s.h_stem
    cap = float(s.cap_height)
    ov = float(s.overshoot)
    L = s.left
    R = s.right
    cx = s.cx
    om = s.op_mid  # 305.0
    dot_r = 64.0 if not s.is_bold else 76.0
    dot_y = 66.0 if not s.is_bold else 76.0
    bar_t = h * 0.95
    k = s.advance / 600.0  # .notdef is drawn for a 600 cell

    # .notdef — crisp Art Deco framed diamond
    g = GlyphCanvas(s.advance)
    g.rect(70 * k, 0, 530 * k, cap)
    g.rect(120 * k, 50, 480 * k, cap - 50, hole=True)
    g.diamond(cx, cap * 0.5, 95, 135)
    glyphs[".notdef"] = g

    # space (U+0020)
    glyphs["space"] = GlyphCanvas(s.advance)

    # ! (exclam)
    g = GlyphCanvas(s.advance)
    g.polygon([
        (cx - v * 0.56, cap),
        (cx + v * 0.56, cap),
        (cx + v * 0.36, 240),
        (cx - v * 0.36, 240),
    ])
    g.dot_oval(cx, dot_y, r=dot_r)
    glyphs["exclam"] = g

    # " (quotedbl)
    g = GlyphCanvas(s.advance)
    qw = v * 0.42
    for qx in (cx - 86, cx + 86):
        g.polygon([(qx - qw, 745), (qx + qw, 745), (qx + qw * 0.72, 515), (qx - qw * 0.72, 515)])
    glyphs["quotedbl"] = g

    # # (numbersign)
    g = GlyphCanvas(s.advance)
    hv = v * 0.78
    hh = h * 0.94
    g.diag_bar(cx - 118, 20, cx - 56, cap - 20, hv)
    g.diag_bar(cx + 56, 20, cx + 118, cap - 20, hv)
    g.rect(L - 8, 468 - hh * 0.5, R + 8, 468 + hh * 0.5)
    g.rect(L - 8, 226 - hh * 0.5, R + 8, 226 + hh * 0.5)
    glyphs["numbersign"] = g

    # & (ampersand) — classic Viennese humanist ampersand (split cleanly across top loop, zero self-intersection)
    g = GlyphCanvas(s.advance)
    amp_top = ((L + 80, 565), (L + 82, cap + ov), (cx + 95, cap + ov), (cx + 92, 565))
    g.stroke_cubic_chain(
        [
            ((R + 10, 16), (cx + 95, 115), (L + 75, 420), (L + 80, 565)),
            amp_top,
        ],
        v * 0.86, h * 0.94, start_cap="soft", end_cap="butt",
    )
    g.stroke_cubic_chain(
        [
            amp_top,
            ((cx + 92, 565), (cx + 88, 430), (L + 8, 340), (L + 8, 178)),
            ((L + 8, 178), (L + 8, -ov), (cx + 55, -ov), (cx + 120, 90)),
            ((cx + 120, 90), (R - 18, 180), (R - 8, 285), (R + 6, 360)),
        ],
        v * 0.86, h * 0.94, start_cap="butt", end_cap="soft",
    )
    glyphs["ampersand"] = g

    # ' (quotesingle)
    g = GlyphCanvas(s.advance)
    qw = v * 0.46
    g.polygon([(cx - qw, 745), (cx + qw, 745), (cx + qw * 0.70, 515), (cx - qw * 0.70, 515)])
    glyphs["quotesingle"] = g

    # ( (parenleft)
    g = GlyphCanvas(s.advance)
    g.stroke_cubic_chain(
        [((cx + 92, 765), (cx - 102, 545), (cx - 102, 75), (cx + 92, -135))],
        v * 0.84, h * 0.92, start_cap="soft", end_cap="soft",
    )
    glyphs["parenleft"] = g

    # ) (parenright)
    g = GlyphCanvas(s.advance)
    g.stroke_cubic_chain(
        [((cx - 92, 765), (cx + 102, 545), (cx + 102, 75), (cx - 92, -135))],
        v * 0.84, h * 0.92, start_cap="soft", end_cap="soft",
    )
    glyphs["parenright"] = g

    # + (plus)
    g = GlyphCanvas(s.advance)
    pr = 196.0
    g.rect(cx - pr, om - bar_t * 0.5, cx + pr, om + bar_t * 0.5)
    g.rect(cx - bar_t * 0.52, om - pr, cx + bar_t * 0.52, om + pr)
    glyphs["plus"] = g

    # , (comma)
    g = GlyphCanvas(s.advance)
    g.dot_oval(cx + 8, dot_y + 4, r=dot_r)
    g.stroke_cubic_chain(
        [((cx + 30, dot_y - 16), (cx + 32, -32), (cx - 12, -108), (cx - 68, -142))],
        v * 0.72, h * 0.82, end_cap="soft",
    )
    glyphs["comma"] = g

    # - (hyphen)
    g = GlyphCanvas(s.advance)
    g.rect(L + 18, om - bar_t * 0.5, R - 18, om + bar_t * 0.5)
    glyphs["hyphen"] = g

    # . (period)
    g = GlyphCanvas(s.advance)
    g.dot_oval(cx, dot_y, r=dot_r)
    glyphs["period"] = g

    # / (slash)
    g = GlyphCanvas(s.advance)
    g.diag_bar(L + 46, -105, R - 46, 775, v * 0.80)
    glyphs["slash"] = g

    # : (colon)
    g = GlyphCanvas(s.advance)
    g.dot_oval(cx, 456, r=dot_r)
    g.dot_oval(cx, dot_y, r=dot_r)
    glyphs["colon"] = g

    # ; (semicolon)
    g = GlyphCanvas(s.advance)
    g.dot_oval(cx, 456, r=dot_r)
    g.dot_oval(cx + 8, dot_y + 4, r=dot_r)
    g.stroke_cubic_chain(
        [((cx + 30, dot_y - 16), (cx + 32, -32), (cx - 12, -108), (cx - 68, -142))],
        v * 0.72, h * 0.82, end_cap="soft",
    )
    glyphs["semicolon"] = g

    # = (equal)
    g = GlyphCanvas(s.advance)
    g.rect(L + 8, om + 86 - bar_t * 0.5, R - 8, om + 86 + bar_t * 0.5)
    g.rect(L + 8, om - 86 - bar_t * 0.5, R - 8, om - 86 + bar_t * 0.5)
    glyphs["equal"] = g

    # [ (bracketleft)
    g = GlyphCanvas(s.advance)
    bw = v * 0.80
    g.rect(cx - 82, -135, cx - 82 + bw, 765)
    g.rect(cx - 82, 765 - h, R - 20, 765)
    g.rect(cx - 82, -135, R - 20, -135 + h)
    glyphs["bracketleft"] = g

    # \ (backslash)
    g = GlyphCanvas(s.advance)
    g.diag_bar(L + 46, 775, R - 46, -105, v * 0.80)
    glyphs["backslash"] = g

    # ] (bracketright)
    g = GlyphCanvas(s.advance)
    bw = v * 0.80
    g.rect(cx + 82 - bw, -135, cx + 82, 765)
    g.rect(L + 20, 765 - h, cx + 82, 765)
    g.rect(L + 20, -135, cx + 82, -135 + h)
    glyphs["bracketright"] = g

    # _ (underscore)
    g = GlyphCanvas(s.advance)
    g.rect(24, -148, s.advance - 24, -148 + h)
    glyphs["underscore"] = g

    # ` (grave)
    g = GlyphCanvas(s.advance)
    g.polygon([(cx - 104, 748), (cx - 16, 748), (cx + 86, 580), (cx + 26, 580)])
    glyphs["grave"] = g

    # | (bar)
    g = GlyphCanvas(s.advance)
    g.rect(cx - v * 0.42, -165, cx + v * 0.42, 795)
    glyphs["bar"] = g

    return glyphs


# Punctuation that takes the slant of the italic styles
_SLANTED = {
    "exclam", "quotedbl", "numbersign", "dollar", "percent", "ampersand",
    "quotesingle", "comma", "period", "colon", "semicolon", "question",
    "at", "grave", "parenleft", "parenright", "braceleft", "braceright",
    "bracketleft", "bracketright",
}


def slant_punctuation(glyphs: dict[str, GlyphCanvas], s: StyleConfig) -> dict[str, GlyphCanvas]:
    """Lean the upright punctuation of an italic style, in place."""
    pivot_y = s.x_height * 0.5
    for name in _SLANTED:
        if name in glyphs:
            # Gentler slant on brackets so paired code delimiters stay clean
            ang = s.italic_angle * (0.55 if "paren" in name or "bracket" in name or "brace" in name else 0.90)
            glyphs[name].shear(ang, pivot_y=pivot_y)
    return glyphs
