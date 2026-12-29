"""ASCII punctuation, brackets, quotes, and coding operators for Budapest Mono."""

from __future__ import annotations

import math

from budapest.drawing import GlyphCanvas
from budapest.metrics import StyleConfig


def build_punctuation(s: StyleConfig) -> dict[str, GlyphCanvas]:
    glyphs: dict[str, GlyphCanvas] = {}
    v = s.v_stem
    h = s.h_stem
    cap = float(s.cap_height)
    xh = float(s.x_height)
    ov = float(s.overshoot)
    L = s.left
    R = s.right
    cx = s.cx
    om = s.op_mid  # 305.0
    dot_r = 64.0 if not s.is_bold else 76.0
    dot_y = 66.0 if not s.is_bold else 76.0
    bar_t = h * 0.95
    k = s.advance / 600.0  # .notdef and @ are drawn for a 600 cell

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

    # $ (dollar) — S with crisp vertical bar extending above & below
    g = GlyphCanvas(s.advance)
    g.stroke_cubic_chain(
        [
            ((R - 20, cap - 110), (R - 58, cap - 10), (L + 16, cap - 10), (L + 18, cap - 178)),
            ((L + 18, cap - 178), (L + 20, cap * 0.51), (R - 14, cap * 0.53), (R - 12, 186)),
            ((R - 12, 186), (R - 10, 14), (L + 54, 14), (L + 12, 110)),
        ],
        v * 0.90, h * 0.94, start_cap="soft", end_cap="soft",
    )
    g.rect(cx - h * 0.46, -90, cx + h * 0.46, cap + 90)
    glyphs["dollar"] = g

    # % (percent)
    g = GlyphCanvas(s.advance)
    g.diag_bar(L + 54, 0, R - 54, cap, h * 1.05)
    pr = 98.0 if not s.is_bold else 108.0
    g.ring(L + pr, cap - pr, pr, pr * 1.08, v * 0.68, h * 0.85, k=0.57)
    g.ring(R - pr, pr, pr, pr * 1.08, v * 0.68, h * 0.85, k=0.57)
    glyphs["percent"] = g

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

    # * (asterisk) — 6-pointed crisp Viennese star
    g = GlyphCanvas(s.advance)
    acy = 555.0
    ar = 158.0
    aw = h * 0.86
    for deg in (0, 60, 120):
        rad = math.radians(deg + 90)
        dx, dy = math.cos(rad) * ar, math.sin(rad) * ar
        g.capsule((cx - dx, acy - dy), (cx + dx, acy + dy), aw, cap="soft")
    glyphs["asterisk"] = g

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

    # < (less)
    g = GlyphCanvas(s.advance)
    g.capsule((R - 28, om + 205), (L + 28, om), bar_t * 1.05, cap="soft")
    g.capsule((R - 28, om - 205), (L + 28, om), bar_t * 1.05, cap="soft")
    glyphs["less"] = g

    # = (equal)
    g = GlyphCanvas(s.advance)
    g.rect(L + 8, om + 86 - bar_t * 0.5, R - 8, om + 86 + bar_t * 0.5)
    g.rect(L + 8, om - 86 - bar_t * 0.5, R - 8, om - 86 + bar_t * 0.5)
    glyphs["equal"] = g

    # > (greater)
    g = GlyphCanvas(s.advance)
    g.capsule((L + 28, om + 205), (R - 28, om), bar_t * 1.05, cap="soft")
    g.capsule((L + 28, om - 205), (R - 28, om), bar_t * 1.05, cap="soft")
    glyphs["greater"] = g

    # ? (question)
    g = GlyphCanvas(s.advance)
    g.stroke_cubic_chain(
        [
            ((L + 38, cap - 145), (L + 52, cap + ov), (R - 22, cap + ov), (R - 22, cap - 165)),
            ((R - 22, cap - 165), (R - 22, 415), (cx, 395), (cx, 250)),
        ],
        v * 0.90, h * 0.95, start_cap="soft", end_cap="butt",
    )
    g.dot_oval(cx, dot_y, r=dot_r)
    glyphs["question"] = g

    # @ (at) — crisp readable coding @ with generous inner 'a'
    g = GlyphCanvas(s.advance)
    acy = 335.0
    # Outer C-like spiral wrapping around inner 'a'
    g.stroke_cubic_chain(
        [
            ((cx + 150 * k, 20), (cx - 10 * k, -48), (44 * k, 70), (44 * k, acy)),
            ((44 * k, acy), (44 * k, 625), (175 * k, 725), (320 * k, 725)),
            ((320 * k, 725), (495 * k, 725), (558 * k, 570), (558 * k, 340)),
            ((558 * k, 340), (558 * k, 175), (485 * k, 115), (432 * k, 130)),
            ((432 * k, 130), (398 * k, 140), (388 * k, 195), (402 * k, 315)),
        ],
        v * 0.64, h * 0.78, start_cap="soft", end_cap="butt",
    )
    # Inner 'a' bowl
    g.ring(286 * k, 338, 116 * k, 138, v * 0.66, h * 0.78, k=0.57)
    g.rect(368 * k, 195, 368 * k + v * 0.64, 476)
    glyphs["at"] = g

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

    # ^ (asciicircum)
    g = GlyphCanvas(s.advance)
    g.capsule((L + 28, 495), (cx, 745), bar_t * 1.05, cap="soft")
    g.capsule((R - 28, 495), (cx, 745), bar_t * 1.05, cap="soft")
    glyphs["asciicircum"] = g

    # _ (underscore)
    g = GlyphCanvas(s.advance)
    g.rect(24, -148, s.advance - 24, -148 + h)
    glyphs["underscore"] = g

    # ` (grave)
    g = GlyphCanvas(s.advance)
    g.polygon([(cx - 104, 748), (cx - 16, 748), (cx + 86, 580), (cx + 26, 580)])
    glyphs["grave"] = g

    # { (braceleft) — unmistakable Viennese architectural curly brace
    g = GlyphCanvas(s.advance)
    mx = cx + 20
    g.stroke_cubic_chain(
        [
            ((R - 14, 765), (cx - 14, 765), (mx - 66, 712), (mx - 66, 565)),
            ((mx - 66, 565), (mx - 66, 410), (mx - 66, 355), (L + 8, 315)),
        ],
        v * 0.82, h * 0.90, start_cap="soft", end_cap="soft",
    )
    g.stroke_cubic_chain(
        [
            ((L + 8, 315), (mx - 66, 275), (mx - 66, 220), (mx - 66, 65)),
            ((mx - 66, 65), (mx - 66, -82), (cx - 14, -135), (R - 14, -135)),
        ],
        v * 0.82, h * 0.90, start_cap="soft", end_cap="soft",
    )
    glyphs["braceleft"] = g

    # | (bar)
    g = GlyphCanvas(s.advance)
    g.rect(cx - v * 0.42, -165, cx + v * 0.42, 795)
    glyphs["bar"] = g

    # } (braceright)
    g = GlyphCanvas(s.advance)
    mx = cx - 20
    g.stroke_cubic_chain(
        [
            ((L + 14, 765), (cx + 14, 765), (mx + 66, 712), (mx + 66, 565)),
            ((mx + 66, 565), (mx + 66, 410), (mx + 66, 355), (R - 8, 315)),
        ],
        v * 0.82, h * 0.90, start_cap="soft", end_cap="soft",
    )
    g.stroke_cubic_chain(
        [
            ((R - 8, 315), (mx + 66, 275), (mx + 66, 220), (mx + 66, 65)),
            ((mx + 66, 65), (mx + 66, -82), (cx + 14, -135), (L + 14, -135)),
        ],
        v * 0.82, h * 0.90, start_cap="soft", end_cap="soft",
    )
    glyphs["braceright"] = g

    # ~ (asciitilde)
    g = GlyphCanvas(s.advance)
    g.stroke_cubic_chain(
        [
            ((L - 8, om - 36), (L + 90, om + 120), (R - 90, om - 120), (R + 8, om + 36)),
        ],
        v * 0.84, h * 1.02, start_cap="soft", end_cap="soft",
    )
    glyphs["asciitilde"] = g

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


def build_italic_punctuation(s: StyleConfig) -> dict[str, GlyphCanvas]:
    return slant_punctuation(build_punctuation(s), s)
