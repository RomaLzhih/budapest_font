"""Beitie italic: the original's cursive skeleton, with the looped ascenders straightened.

Lowercase is the original cursive a-z, except b, h, k and l: their looped
ascenders become a short entry beak and a straight stem, so `l` stops reading
as `(` and `b` as `6` at coding sizes. Capitals and figures are the Beitie
upright forms, slanted and recentred exactly as the original does with its own.
Dots turn into lozenges through the pen style (CARVED_ITALIC), not here.
"""

from __future__ import annotations

from budapest.beitie.digits import build_digits
from budapest.beitie.uppercase import build_uppercase
from budapest.drawing import GlyphCanvas
from budapest.glyphs.italic_lower import build_italic_lowercase as _cursive_lowercase
from budapest.metrics import StyleConfig


def _cstroke(g: GlyphCanvas, s: StyleConfig, pts, ts=0.72, te=0.72, tension=0.52, weight_scale=1.0) -> None:
    g.stroke_catmull(
        pts,
        v_stem=s.v_stem * weight_scale,
        nib_angle_deg=s.nib_angle_deg,
        thin_stem=s.thin_stem * weight_scale,
        start_cap="round",
        end_cap="round",
        taper_start=ts,
        taper_end=te,
        tension=tension,
        samples_per_seg=32,
    )


def _straight_ascenders(s: StyleConfig) -> dict[str, GlyphCanvas]:
    out: dict[str, GlyphCanvas] = {}

    # l - clean entry beak meeting a straight slanted stem and exit tail
    g = GlyphCanvas(s.advance)
    _cstroke(g, s, [(238, 706), (312, 766), (366, 774)], ts=0.62, te=0.82)
    _cstroke(g, s, [(366, 774), (308, 440), (262, 205),
                    (240, 56), (308, 10), (462, 90)], ts=0.82, te=0.62)
    out["l"] = g

    # b - clean entry beak, straight stem + lower curve, and overlapping upper bowl (zero self-intersection)
    g = GlyphCanvas(s.advance)
    _cstroke(g, s, [(130, 710), (196, 768), (238, 774)], ts=0.62, te=0.82)
    _cstroke(g, s, [(238, 774), (188, 520), (144, 290), (112, 100), (212, 6),
                    (376, 78), (455, 255)], ts=0.82, te=0.75)
    _cstroke(g, s, [(376, 78), (455, 255), (426, 445), (308, 518), (170, 424)], ts=0.75, te=0.72)
    out["b"] = g

    # h - clean entry beak + straight stem; arch unchanged
    g = GlyphCanvas(s.advance)
    _cstroke(g, s, [(126, 710), (192, 768), (234, 774)], ts=0.62, te=0.82)
    _cstroke(g, s, [(234, 774), (190, 540), (138, 318), (94, 16)], ts=0.82, te=0.82)
    _cstroke(g, s, [(144, 290), (256, 495), (382, 526), (422, 410), (366, 118),
                    (396, 14), (524, 84)], ts=0.65, te=0.62)
    out["h"] = g

    # k - clean entry beak + straight stem; ribbon knot split cleanly at the waist
    g = GlyphCanvas(s.advance)
    _cstroke(g, s, [(120, 710), (186, 768), (228, 774)], ts=0.62, te=0.82)
    _cstroke(g, s, [(228, 774), (184, 540), (132, 318), (88, 16)], ts=0.82, te=0.82)
    _cstroke(g, s, [(146, 265), (292, 488), (432, 524), (470, 435), (370, 310),
                    (235, 255)], ts=0.68, te=0.82)
    _cstroke(g, s, [(235, 255), (345, 165), (410, 22), (522, 86)], ts=0.82, te=0.62)
    out["k"] = g

    return out


def build_italic_lowercase(s: StyleConfig) -> dict[str, GlyphCanvas]:
    glyphs = _cursive_lowercase(s)
    glyphs.update(_straight_ascenders(s))
    return glyphs


def build_italic_uppercase(s: StyleConfig) -> dict[str, GlyphCanvas]:
    glyphs = build_uppercase(s)
    pivot_y = s.cap_height * 0.45
    for g in glyphs.values():
        g.shear(s.italic_angle, pivot_y=pivot_y)
        # Keep the optical centre inside the cell so slanted caps never clip
        b = g.bounds()
        if b:
            cur_cx = (b[0] + b[2]) * 0.5
            g.translate((s.cx + 10.0) - cur_cx, 0.0)
    return glyphs


def build_italic_digits(s: StyleConfig) -> dict[str, GlyphCanvas]:
    glyphs = build_digits(s)
    pivot_y = s.fig_height * 0.45
    for g in glyphs.values():
        g.shear(s.italic_angle, pivot_y=pivot_y)
        b = g.bounds()
        if b:
            cur_cx = (b[0] + b[2]) * 0.5
            g.translate((s.cx + 6.0) - cur_cx, 0.0)
    return glyphs
