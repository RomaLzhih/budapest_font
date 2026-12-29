#!/usr/bin/env python3
"""Generate visually distinct style-comparison preview sheets for Budapest Mono.

Three genuinely different typographic architectures:
  1. 'artdeco'   : Grand Art Deco Geometric (Futura-inspired compass circles,
                   high-waisted E/F/H/B, single-story geometric a, diamond dots,
                   razor-clean pure sans with sharp geometric angles).
  2. 'engraved'  : Viennese Engraved Semi-Serif (subtle calligraphic contrast,
                   chiseled wedge serifs, two-story humanist a, tall oval bowls,
                   curved R/Q tails, refined hotel-plaque elegance).
  3. 'slab'      : Mendl's Vintage Slab-Serif Mono (bold full-width rectangular
                   slab serifs on every stem, heavy beaks on E/F/G, boxy squarish
                   bowls, ball terminals, slashed 0 — Continental typewriter feel).
Plus:
  - 'cursive'    : Fountain-pen Cursive Handwriting Italic (paired with any style).
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import cairo

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from grandmono.drawing import GlyphCanvas  # noqa: E402


# ---------------------------------------------------------------------------
# Distinct archetype glyph generator
# ---------------------------------------------------------------------------

def draw_glyph_sample(ch: str, style: str, advance: int = 600) -> GlyphCanvas:
    if style == "cursive":
        return _draw_cursive(ch, advance)

    g = GlyphCanvas(advance)
    sx = advance / 600.0
    cap = 720.0
    xh = 540.0
    ov = 14.0
    cx = advance * 0.5

    is_deco = (style == "artdeco")
    is_eng  = (style == "engraved")
    is_slab = (style == "slab")

    # Distinct stroke weight, contrast, and superellipse curve character per style!
    if is_deco:
        # Pure geometric monolinear feel (low contrast), wide circular bowls
        v = 78.0
        h = 74.0
        k = 0.555      # Compass circle!
        L, R = 56.0 * sx, advance - 56.0 * sx
        lcL, lcR = 64.0 * sx, advance - 64.0 * sx
        bar_y = cap * 0.59   # Iconic high-waisted Art Deco crossbar!
    elif is_eng:
        # High-contrast refined Viennese engraved semi-serif (noticeably thinner horizontals!)
        v = 92.0
        h = 56.0
        k = 0.578      # Soft humanist oval
        L, R = 74.0 * sx, advance - 74.0 * sx
        lcL, lcR = 84.0 * sx, advance - 84.0 * sx
        bar_y = cap * 0.51
    else:  # slab
        # Bold mechanical typewriter slab-serif (chunky slabs, squarish bowls!)
        v = 84.0
        h = 72.0
        k = 0.655      # Boxy squarish mechanical curve!
        L, R = 76.0 * sx, advance - 76.0 * sx
        lcL, lcR = 84.0 * sx, advance - 84.0 * sx
        bar_y = cap * 0.50

    slab_t = 68.0  # Prominent slab thickness

    def slab(x_center: float, y: float, left_ext: float, right_ext: float, top: bool = False) -> None:
        """Bold unmistakable rectangular typewriter slab serif."""
        y0 = y - slab_t if top else y
        y1 = y if top else y + slab_t
        g.rect(x_center - left_ext * sx, y0, x_center + right_ext * sx, y1)

    def wedge_top_left(x_stem_left: float, y_top: float, reach: float = 78.0) -> None:
        """Chiseled Viennese angled wedge serif pointing left at top of stem."""
        r = reach * sx
        g.polygon([
            (x_stem_left - r, y_top - 48),
            (x_stem_left + 12, y_top),
            (x_stem_left + 12, y_top - 86),
            (x_stem_left - r * 0.85, y_top - 78),
        ])

    def flared_foot(x_center: float, y: float, left_ext: float, right_ext: float, top: bool = False) -> None:
        """Delicate bracketed Viennese flared terminal (tapered trapezoid + fine tip)."""
        lx = x_center - left_ext * sx
        rx = x_center + right_ext * sx
        hw = v * 0.5
        if top:
            g.polygon([
                (lx, y),
                (rx, y),
                (rx, y - 30),
                (x_center + hw, y - 72),
                (x_center - hw, y - 72),
                (lx, y - 30),
            ])
        else:
            g.polygon([
                (lx, y),
                (rx, y),
                (rx, y + 30),
                (x_center + hw, y + 72),
                (x_center - hw, y + 72),
                (lx, y + 30),
            ])

    def ball_terminal(x: float, y: float, r: float = 54.0) -> None:
        g.oval(x, y, r * sx, r, k=0.56)

    def dot(x: float, y: float, r: float = 52.0) -> None:
        if is_deco:
            # Iconic Art Deco sharp diamond tittle!
            g.diamond(x, y, r * 1.15 * sx, r * 1.25)
        elif is_eng:
            # Tilted calligraphic lozenge / oval
            g.oval(x, y, r * 0.92 * sx, r * 1.05, k=0.56)
        else:
            # Chunky rounded-square typewriter dot
            g.round_rect(x - r * sx, y - r, x + r * sx, y + r, r * 0.35 * sx, r * 0.35)

    if ch == " ":
        return g

    # ====================== UPPERCASE ======================
    if ch == "A":
        if is_deco:
            # Razor-sharp pointed Art Deco apex + low architectural crossbar
            g.polygon([(L, 0), (L + v * 1.05, 0), (cx + 12 * sx, cap), (cx - 18 * sx, cap)])
            g.polygon([(R, 0), (R - v * 1.05, 0), (cx - 12 * sx, cap), (cx + 18 * sx, cap)])
            by = cap * 0.25
            t = by / cap
            xl = (L + v * 0.4) * (1 - t) + cx * t
            xr = (R - v * 0.4) * (1 - t) + cx * t
            g.rect(xl, by - h * 0.5, xr, by + h * 0.5)
        elif is_eng:
            # Engraved high-contrast A: thin left upstroke, thick right downstroke, flared feet
            g.polygon([(L, 0), (L + h * 1.12, 0), (cx + 10 * sx, cap), (cx - 32 * sx, cap)])
            g.polygon([(R, 0), (R - v * 1.05, 0), (cx - 24 * sx, cap), (cx + 32 * sx, cap)])
            by = cap * 0.33
            t = by / cap
            xl = (L + h * 0.4) * (1 - t) + cx * t
            xr = (R - v * 0.4) * (1 - t) + cx * t
            g.rect(xl, by - h * 0.48, xr, by + h * 0.48)
            flared_foot(L + h * 0.55, 0, 52, 68, top=False)
            flared_foot(R - v * 0.5, 0, 68, 52, top=False)
        else:  # slab
            g.polygon([(L + 10 * sx, 0), (L + 10 * sx + v * 1.02, 0), (cx + 10 * sx, cap), (cx - 46 * sx, cap)])
            g.polygon([(R - 10 * sx, 0), (R - 10 * sx - v * 1.02, 0), (cx - 10 * sx, cap), (cx + 46 * sx, cap)])
            by = cap * 0.32
            t = by / cap
            xl = (L + 10 * sx + v * 0.4) * (1 - t) + cx * t
            xr = (R - 10 * sx - v * 0.4) * (1 - t) + cx * t
            g.rect(xl, by - h * 0.5, xr, by + h * 0.5)
            slab(L + 10 * sx + v * 0.5, 0, 74, 82, top=False)
            slab(R - 10 * sx - v * 0.5, 0, 82, 74, top=False)

    elif ch == "B":
        g.rect(L, 0, L + v, cap)
        split = bar_y
        ux = cx + (12 if is_deco else 18) * sx
        lx = cx + (28 if is_deco else 24) * sx
        g.rect(L, cap - h, ux, cap)
        g.rect(L, split - h * 0.5, lx - 6 * sx, split + h * 0.5)
        g.rect(L, 0, lx, h)
        # Upper bowl (noticeably petite in Art Deco!)
        ucy = (split + cap) * 0.5
        ury = (cap - split) * 0.5 - h * 0.5
        urx = (R - (30 if is_deco else 16) * sx) - ux
        g.stroke_arc(ux, ucy, max(urx, 60 * sx), ury, -90, 90, v, h)
        # Lower bowl
        lcy = split * 0.5
        lry = split * 0.5 - h * 0.5
        lrx = R - lx
        g.stroke_arc(lx, lcy, max(lrx, 72 * sx), lry, -90, 90, v, h)
        if is_eng:
            flared_foot(L + v * 0.5, cap, 56, 15, top=True)
            flared_foot(L + v * 0.5, 0, 56, 15, top=False)
        elif is_slab:
            slab(L + v * 0.5, cap, 68, 20, top=True)
            slab(L + v * 0.5, 0, 68, 20, top=False)

    elif ch == "E":
        g.rect(L, 0, L + v, cap)
        g.rect(L, cap - h, R, cap)
        mid_end = R - (65 if is_deco else 36) * sx
        g.rect(L, bar_y - h * 0.5, mid_end, bar_y + h * 0.5)
        g.rect(L, 0, R, h)
        if is_eng:
            flared_foot(L + v * 0.5, cap, 54, 10, top=True)
            flared_foot(L + v * 0.5, 0, 54, 10, top=False)
            # Delicate engraved vertical flare tips on top/bottom arms
            g.polygon([(R, cap), (R - 26 * sx, cap), (R - 54 * sx, cap - h), (R, cap - 110)])
            g.polygon([(R, 0), (R - 26 * sx, 0), (R - 54 * sx, h), (R, 110)])
        elif is_slab:
            slab(L + v * 0.5, cap, 68, 12, top=True)
            slab(L + v * 0.5, 0, 68, 12, top=False)
            # Bold vertical typewriter beaks on top, middle, bottom!
            g.rect(R - slab_t, cap - 155, R, cap)
            g.rect(R - slab_t, 0, R, 155)
            g.rect(mid_end - slab_t * 0.85, bar_y - 78, mid_end, bar_y + 78)

    elif ch == "F":
        g.rect(L, 0, L + v, cap)
        g.rect(L, cap - h, R, cap)
        mid_end = R - (65 if is_deco else 34) * sx
        g.rect(L, bar_y - h * 0.5, mid_end, bar_y + h * 0.5)
        if is_eng:
            flared_foot(L + v * 0.5, cap, 54, 10, top=True)
            flared_foot(L + v * 0.5, 0, 56, 72, top=False)
            g.polygon([(R, cap), (R - 26 * sx, cap), (R - 54 * sx, cap - h), (R, cap - 110)])
        elif is_slab:
            slab(L + v * 0.5, cap, 68, 12, top=True)
            slab(L + v * 0.5, 0, 68, 105, top=False)
            g.rect(R - slab_t, cap - 155, R, cap)
            g.rect(mid_end - slab_t * 0.85, bar_y - 78, mid_end, bar_y + 78)

    elif ch == "G":
        rx = (R - L) * 0.5
        ry = cap * 0.5 + ov
        cy = cap * 0.5
        if is_deco:
            # Pure geometric Art Deco G: compass circle + clean horizontal inward bar (no descending spur)
            g.stroke_arc(cx, cy, rx - v * 0.5, ry - h * 0.5, 36, 358, v, h)
            g.rect(R - v, 40, R, cap * 0.48)
            g.rect(cx - 24 * sx, cap * 0.48 - h, R, cap * 0.48)
        elif is_eng:
            g.stroke_arc(cx, cy, rx - v * 0.5, ry - h * 0.5, 42, 355, v, h)
            g.rect(R - v, 0, R, cap * 0.44)
            g.rect(cx + 8 * sx, cap * 0.44 - h, R + 18 * sx, cap * 0.44)
            # Clean attached engraved vertical finial at upper-right arc end
            g.rect(R - 72 * sx, cap - 165, R - 26 * sx, cap - 45)
        else:  # slab
            # Boxy squarish G with heavy top beak & slab crossbar!
            g.stroke_arc(cx, cy, rx - v * 0.5, ry - h * 0.5, 34, 358, v, h)
            g.rect(R - v, 0, R, cap * 0.45)
            g.rect(cx - 10 * sx, cap * 0.45 - slab_t, R + 36 * sx, cap * 0.45)
            g.rect(R - slab_t, cap - 200, R, cap - 45)

    elif ch == "H":
        g.rect(L, 0, L + v, cap)
        g.rect(R - v, 0, R, cap)
        g.rect(L, bar_y - h * 0.5, R, bar_y + h * 0.5)
        if is_eng:
            for x0 in (L + v * 0.5, R - v * 0.5):
                flared_foot(x0, cap, 52, 52, top=True)
                flared_foot(x0, 0, 52, 52, top=False)
        elif is_slab:
            for x0 in (L + v * 0.5, R - v * 0.5):
                slab(x0, cap, 68, 68, top=True)
                slab(x0, 0, 68, 68, top=False)

    elif ch == "I":
        g.rect(cx - v * 0.5, 0, cx + v * 0.5, cap)
        if is_deco:
            # Clean minimal Art Deco bars
            g.rect(cx - 125 * sx, cap - h, cx + 125 * sx, cap)
            g.rect(cx - 125 * sx, 0, cx + 125 * sx, h)
        elif is_eng:
            flared_foot(cx, cap, 145, 145, top=True)
            flared_foot(cx, 0, 145, 145, top=False)
        else:
            slab(cx, cap, 175, 175, top=True)
            slab(cx, 0, 175, 175, top=False)

    elif ch == "M":
        wL = 42.0 * sx
        wR = advance - 42.0 * sx
        sv = v * 0.90
        if is_deco:
            # Art Deco splayed / deep-V M touching almost the baseline!
            g.rect(wL, 0, wL + sv, cap)
            g.rect(wR - sv, 0, wR, cap)
            g.diag_bar(wL + sv * 0.5, cap, cx, 75, sv * 0.94)
            g.diag_bar(wR - sv * 0.5, cap, cx, 75, sv * 0.94)
        elif is_eng:
            g.rect(wL, 0, wL + sv * 0.78, cap)
            g.rect(wR - sv, 0, wR, cap)
            g.diag_bar(wL + sv * 0.45, cap, cx, 195, sv * 0.92)
            g.diag_bar(wR - sv * 0.5, cap, cx, 195, sv * 0.72)
            flared_foot(wL + sv * 0.4, 0, 44, 52, top=False)
            flared_foot(wR - sv * 0.5, 0, 52, 44, top=False)
            flared_foot(wL + sv * 0.4, cap, 44, 15, top=True)
            flared_foot(wR - sv * 0.5, cap, 15, 44, top=True)
        else:
            g.rect(wL + 16 * sx, 0, wL + 16 * sx + sv, cap)
            g.rect(wR - 16 * sx - sv, 0, wR - 16 * sx, cap)
            g.diag_bar(wL + 16 * sx + sv * 0.55, cap, cx, 190, sv * 0.90)
            g.diag_bar(wR - 16 * sx - sv * 0.55, cap, cx, 190, sv * 0.90)
            slab(wL + 16 * sx + sv * 0.5, cap, 56, 20, top=True)
            slab(wR - 16 * sx - sv * 0.5, cap, 20, 56, top=True)
            slab(wL + 16 * sx + sv * 0.5, 0, 56, 56, top=False)
            slab(wR - 16 * sx - sv * 0.5, 0, 56, 56, top=False)

    elif ch == "O":
        rx = (R - L) * 0.5
        ry = cap * 0.5 + ov
        g.ring(cx, cap * 0.5, rx, ry, v, h, k=k)

    elif ch == "Q":
        rx = (R - L) * 0.5
        ry = cap * 0.5 + ov
        g.ring(cx, cap * 0.5, rx, ry, v, h, k=k)
        if is_deco:
            # Crisp straight Art Deco diagonal slash right through the circle!
            g.diag_bar(cx + 15 * sx, 225, R + 18 * sx, -75, v * 0.90)
        elif is_eng:
            # Sweeping calligraphic curved hotel-plaque tail
            g.stroke_catmull(
                [(cx - 10 * sx, 95), (cx + 110 * sx, 40), (cx + 195 * sx, -62), (R + 30 * sx, -52)],
                v * 0.78, h * 0.95, start_cap="soft", end_cap="soft", taper_end=0.65,
            )
        else:
            # Mechanical angled typewriter tail with flat slab end
            g.stroke_catmull(
                [(cx + 25 * sx, 155), (cx + 135 * sx, 15), (R + 24 * sx, -58)],
                v * 0.90, h * 0.90, start_cap="butt", end_cap="butt",
            )
            g.rect(R - 52 * sx, -92, R + 34 * sx, -26)

    elif ch == "R":
        g.rect(L, 0, L + v, cap)
        split = cap * (0.50 if is_deco else 0.45)
        bx = cx + 18 * sx
        g.rect(L, cap - h, bx, cap)
        g.rect(L, split, bx, split + h)
        bcy = (split + h * 0.5 + cap - h * 0.5) * 0.5
        bry = (cap - split - h) * 0.5
        brx = R - bx
        g.stroke_arc(bx, bcy, max(brx, 70 * sx), bry, -90, 90, v, h)
        if is_deco:
            # Pure straight geometric Art Deco diagonal leg
            g.diag_bar(cx + 20 * sx, split + h * 0.5, R - v * 0.35, 0, v * 1.04)
        elif is_eng:
            # Graceful curved flared leg
            g.stroke_catmull(
                [(cx + 25 * sx, split + h * 0.3), (R - 80 * sx, split * 0.55), (R - 25 * sx, 38), (R + 18 * sx, 12)],
                v * 0.96, h, start_cap="butt", end_cap="soft", taper_end=0.72,
            )
            flared_foot(L + v * 0.5, cap, 54, 15, top=True)
            flared_foot(L + v * 0.5, 0, 56, 68, top=False)
        else:
            g.diag_bar(cx + 24 * sx, split + h * 0.45, R - 34 * sx, 0, v * 0.98)
            slab(L + v * 0.5, cap, 68, 15, top=True)
            slab(L + v * 0.5, 0, 68, 86, top=False)
            slab(R - 36 * sx, 0, 52, 68, top=False)

    # ====================== LOWERCASE ======================
    elif ch == "a":
        if is_deco:
            # ICONIC FUTURA / GRAND BUDAPEST single-story pure circular geometric 'a'!
            rx = ((lcR - v * 0.25) - lcL) * 0.52
            ry = xh * 0.5 + ov
            bx = lcL + rx
            g.ring(bx, xh * 0.5, rx, ry, v, h, k=k)
            g.rect(lcR - v, 0, lcR, xh)
        elif is_eng:
            # Refined two-story humanist 'a' with high contrast & gentle exit flick
            stem_x = lcR - v * 0.5
            g.stroke_cubic_chain(
                [
                    ((lcL + 36 * sx, xh - 75), (lcL + 95 * sx, xh + ov), (stem_x - 2, xh + ov), (stem_x, xh - 165)),
                    ((stem_x, xh - 165), (stem_x, 220), (stem_x, 85), (stem_x, 38)),
                    ((stem_x, 38), (stem_x + 4, 4), (stem_x + 28 * sx, -6), (lcR + 28 * sx, 16)),
                ],
                v, h, start_cap="soft", end_cap="soft", taper_end=0.68,
            )
            bowl_top = xh * 0.56
            g.stroke_cubic_chain(
                [
                    ((stem_x - 4, bowl_top), (lcL - 8, bowl_top + 12), (lcL - 8, -ov), (cx - 14 * sx, -ov)),
                    ((cx - 14 * sx, -ov), (stem_x - 36 * sx, -ov), (stem_x - 8, 52), (stem_x, 125)),
                ],
                v * 0.92, h * 0.94,
            )
        else:  # slab
            # Vintage typewriter two-story 'a' with prominent ball terminal & heavy slab foot!
            stem_x = lcR - v * 0.5
            g.rect(lcR - v, 0, lcR, xh - 160)
            g.stroke_cubic_chain(
                [((lcL + 42 * sx, xh - 78), (lcL + 95 * sx, xh + ov), (stem_x, xh + ov), (stem_x, xh - 160))],
                v, h,
            )
            ball_terminal(lcL + 44 * sx, xh - 92, r=52)
            bowl_top = xh * 0.53
            g.stroke_cubic_chain(
                [
                    ((stem_x - 4, bowl_top), (lcL - 4, bowl_top + 10), (lcL - 4, -ov), (cx - 10 * sx, -ov)),
                    ((cx - 10 * sx, -ov), (stem_x - 28 * sx, -ov), (stem_x - 8, 52), (stem_x, 120)),
                ],
                v * 0.94, h * 0.94,
            )
            slab(stem_x, 0, 12, 74, top=False)

    elif ch == "b":
        stem_x = lcL + v * 0.5
        g.rect(lcL, 0, lcL + v, 800)
        rx = (lcR - (lcL + v * 0.25)) * 0.52
        ry = xh * 0.5 + ov
        bx = lcR - rx
        g.ring(bx, xh * 0.5, rx, ry, v * 0.96, h * 0.96, k=k)
        if is_eng:
            wedge_top_left(lcL, 800, 74)
        elif is_slab:
            slab(stem_x, 800, 72, 16, top=True)
            slab(stem_x, 0, 68, 12, top=False)

    elif ch == "c":
        rx = (lcR - lcL) * 0.5
        ry = xh * 0.5 + ov
        g.stroke_arc(cx, xh * 0.5, rx - v * 0.5, ry - h * 0.5, 38, 322, v, h)
        if is_slab:
            ball_terminal(lcR - 44 * sx, xh - 95, r=48)

    elif ch == "d":
        stem_x = lcR - v * 0.5
        g.rect(lcR - v, 0, lcR, 800)
        rx = ((lcR - v * 0.25) - lcL) * 0.52
        ry = xh * 0.5 + ov
        bx = lcL + rx
        g.ring(bx, xh * 0.5, rx, ry, v * 0.96, h * 0.96, k=k)
        if is_eng:
            wedge_top_left(lcR - v, 800, 74)
            flared_foot(stem_x, 0, 8, 54, top=False)
        elif is_slab:
            slab(stem_x, 800, 72, 14, top=True)
            slab(stem_x, 0, 14, 72, top=False)

    elif ch == "e":
        rx = (lcR - lcL) * 0.5
        ry = xh * 0.5 + ov
        cy = xh * 0.5
        ey = xh * (0.54 if is_deco else 0.50)
        g.stroke_arc(cx, cy, rx - v * 0.5, ry - h * 0.5, 4, 326, v, h)
        g.rect(lcL + v * 0.45, ey - h * 0.5, lcR - v * 0.1, ey + h * 0.5)

    elif ch == "f":
        sx_f = cx - 22 * sx
        g.stroke_cubic_chain(
            [
                ((sx_f, 0), (sx_f, 260), (sx_f, 540), (sx_f, 678)),
                ((sx_f, 678), (sx_f, 788), (sx_f + 56 * sx, 806), (lcR + 12 * sx, 786)),
            ],
            v, h, start_cap="butt", end_cap="butt" if is_deco else "soft",
        )
        g.rect(lcL - 8, xh - h, lcR - 10 * sx, xh)
        if is_eng:
            flared_foot(sx_f, 0, 82, 108, top=False)
        elif is_slab:
            ball_terminal(lcR + 4 * sx, 774, r=50)
            slab(sx_f, 0, 96, 132, top=False)

    elif ch == "g":
        stem_x = lcR - v * 0.5
        if is_deco:
            # Pure circular Futura single-story g
            rx = ((lcR - v * 0.25) - lcL) * 0.52
            ry = xh * 0.5 + ov
            bx = lcL + rx
            g.ring(bx, xh * 0.5, rx, ry, v, h, k=k)
            g.stroke_cubic_chain(
                [
                    ((stem_x, xh), (stem_x, 340), (stem_x, 60), (stem_x, -68)),
                    ((stem_x, -68), (stem_x, -190), (cx + 15 * sx, -210), (lcL + 14 * sx, -172)),
                ],
                v, h,
            )
        elif is_eng:
            # Classic Viennese TWO-STORY spectacle 'g'!! Immediately iconic & distinct!
            # Upper oval bowl
            g.ring(cx - 14 * sx, 392, 152 * sx, 148, v * 0.86, h * 0.92, k=0.57)
            # Elegant little ear at top-right
            g.stroke_cubic_chain(
                [((cx + 102 * sx, 496), (cx + 150 * sx, 535), (lcR + 12 * sx, 540), (lcR + 24 * sx, 515))],
                v * 0.65, h * 0.85, end_cap="soft",
            )
            # Neck curving left-down into lower loop
            g.stroke_cubic_chain(
                [((cx - 95 * sx, 285), (lcL + 10 * sx, 230), (lcL + 22 * sx, 165), (cx - 12 * sx, 152))],
                v * 0.78, h * 0.92,
            )
            # Closed lower spectacle loop!
            g.ring(cx + 4 * sx, -28, 184 * sx, 142, v * 0.84, h * 0.92, k=0.58)
        else:  # slab
            # Bold slab typewriter g with right slab ear & curved ball-terminal hook
            rx = ((lcR - v * 0.25) - lcL) * 0.52
            ry = xh * 0.49 + ov
            bx = lcL + rx
            g.ring(bx, xh * 0.51, rx, ry, v * 0.95, h * 0.94, k=k)
            g.stroke_cubic_chain(
                [
                    ((stem_x, xh), (stem_x, 340), (stem_x, 60), (stem_x, -66)),
                    ((stem_x, -66), (stem_x, -190), (cx + 15 * sx, -210), (lcL + 30 * sx, -168)),
                ],
                v, h,
            )
            slab(stem_x, xh, 12, 68, top=True)
            ball_terminal(lcL + 38 * sx, -158, r=50)

    elif ch == "h":
        x1 = lcL + v * 0.5
        x2 = lcR - v * 0.5
        g.rect(lcL, 0, lcL + v, 800)
        g.stroke_cubic_chain(
            [
                ((x1, xh - 145), (x1 + 18 * sx, xh + ov), (x2 - 12 * sx, xh + ov), (x2, xh - 145)),
                ((x2, xh - 145), (x2, 220), (x2, 100), (x2, 0)),
            ],
            v, h,
        )
        if is_eng:
            wedge_top_left(lcL, 800, 74)
            flared_foot(x1, 0, 44, 44, top=False)
            flared_foot(x2, 0, 44, 48, top=False)
        elif is_slab:
            slab(x1, 800, 72, 14, top=True)
            slab(x1, 0, 68, 62, top=False)
            slab(x2, 0, 62, 68, top=False)

    elif ch == "i":
        sx_i = cx + (8 * sx if is_deco else 0)
        g.rect(sx_i - v * 0.5, 0, sx_i + v * 0.5, xh)
        dot(sx_i, 696, r=50)
        if is_deco:
            # Ultra-clean minimal Art Deco stem (no bottom bar, subtle top-left notch)
            g.rect(sx_i - 92 * sx, xh - h, sx_i + v * 0.5, xh)
        elif is_eng:
            wedge_top_left(sx_i - v * 0.5, xh, 88)
            flared_foot(sx_i, 0, 120, 128, top=False)
        else:
            slab(sx_i, xh, 134, v * 0.5, top=True)
            slab(sx_i, 0, 146, 152, top=False)

    elif ch == "j":
        sx_j = cx + 48 * sx
        g.stroke_cubic_chain(
            [
                ((sx_j, xh), (sx_j, 260), (sx_j, 40), (sx_j, -78)),
                ((sx_j, -78), (sx_j, -195), (cx - 10 * sx, -210), (lcL - 4 * sx, -178)),
            ],
            v, h, start_cap="butt", end_cap="butt" if is_deco else "soft",
        )
        dot(sx_j, 696, r=50)
        if is_deco:
            g.rect(sx_j - 105 * sx, xh - h, sx_j + v * 0.5, xh)
        elif is_eng:
            wedge_top_left(sx_j - v * 0.5, xh, 96)
        else:
            slab(sx_j, xh, 145, v * 0.5, top=True)
            ball_terminal(lcL + 6 * sx, -168, r=48)

    elif ch == "l":
        sx_l = cx - 8 * sx
        if is_deco:
            # Sleek Futura curved-tail sans 'l' (zero top serif!)
            g.stroke_cubic_chain(
                [
                    ((sx_l, 800), (sx_l, 560), (sx_l, 240), (sx_l, 118)),
                    ((sx_l, 118), (sx_l, 18), (sx_l + 52 * sx, -4), (lcR + 8 * sx, 8)),
                ],
                v, h,
            )
        elif is_eng:
            g.rect(sx_l - v * 0.5, 0, sx_l + v * 0.5, 800)
            wedge_top_left(sx_l - v * 0.5, 800, 94)
            flared_foot(sx_l, 0, 118, 142, top=False)
        else:
            g.rect(sx_l - v * 0.5, 0, sx_l + v * 0.5, 800)
            slab(sx_l, 800, 138, v * 0.5, top=True)
            slab(sx_l, 0, 144, 156, top=False)

    elif ch == "m":
        wL = 42.0 * sx
        wR = advance - 42.0 * sx
        sv = v * 0.86
        sh = h * 0.86
        x1 = wL + sv * 0.5
        x2 = cx
        x3 = wR - sv * 0.5
        g.rect(wL, 0, wL + sv, xh)
        for xa, xb in ((x1, x2), (x2, x3)):
            g.stroke_cubic_chain(
                [
                    ((xa, xh - 140), (xa + 12, xh + ov), (xb - 12, xh + ov), (xb, xh - 140)),
                    ((xb, xh - 140), (xb, 220), (xb, 100), (xb, 0)),
                ],
                sv, sh,
            )
        if is_eng:
            wedge_top_left(wL, xh, 54)
            for xx in (x1, x2, x3):
                flared_foot(xx, 0, 32, 32, top=False)
        elif is_slab:
            slab(x1, xh, 52, 8, top=True)
            for xx in (x1, x2, x3):
                slab(xx, 0, 48, 48, top=False)

    elif ch == "n":
        x1 = lcL + v * 0.5
        x2 = lcR - v * 0.5
        g.rect(lcL, 0, lcL + v, xh)
        g.stroke_cubic_chain(
            [
                ((x1, xh - 145), (x1 + 18 * sx, xh + ov), (x2 - 12 * sx, xh + ov), (x2, xh - 145)),
                ((x2, xh - 145), (x2, 220), (x2, 100), (x2, 0)),
            ],
            v, h,
        )
        if is_eng:
            wedge_top_left(lcL, xh, 72)
            flared_foot(x1, 0, 48, 48, top=False)
            flared_foot(x2, 0, 48, 52, top=False)
        elif is_slab:
            slab(x1, xh, 74, 10, top=True)
            slab(x1, 0, 74, 70, top=False)
            slab(x2, 0, 70, 74, top=False)

    elif ch == "o":
        rx = (lcR - lcL) * 0.5
        ry = xh * 0.5 + ov
        g.ring(cx, xh * 0.5, rx, ry, v, h, k=k)

    elif ch == "p":
        stem_x = lcL + v * 0.5
        g.rect(lcL, -200, lcL + v, xh)
        rx = (lcR - (lcL + v * 0.25)) * 0.52
        ry = xh * 0.5 + ov
        bx = lcR - rx
        g.ring(bx, xh * 0.5, rx, ry, v * 0.96, h * 0.96, k=k)
        if is_eng:
            wedge_top_left(lcL, xh, 72)
            flared_foot(stem_x, -200, 52, 68, top=False)
        elif is_slab:
            slab(stem_x, xh, 72, 12, top=True)
            slab(stem_x, -200, 74, 88, top=False)

    elif ch == "r":
        sx_r = lcL + 44 * sx + v * 0.5
        g.rect(sx_r - v * 0.5, 0, sx_r + v * 0.5, xh)
        g.stroke_cubic_chain(
            [((sx_r, xh - 155), (sx_r + 18 * sx, xh + ov), (lcR - 45 * sx, xh + ov), (lcR + 12 * sx, xh - 32))],
            v, h, start_cap="butt", end_cap="butt" if is_deco else "soft",
        )
        if is_eng:
            wedge_top_left(sx_r - v * 0.5, xh, 76)
            flared_foot(sx_r, 0, 78, 106, top=False)
        elif is_slab:
            ball_terminal(lcR + 4 * sx, xh - 52, r=52)
            slab(sx_r, xh, 92, 12, top=True)
            slab(sx_r, 0, 96, 134, top=False)

    elif ch == "s":
        g.stroke_cubic_chain(
            [
                ((lcR - 14 * sx, xh - 68), (lcR - 50 * sx, xh + ov), (lcL + 10 * sx, xh + ov), (lcL + 12 * sx, xh - 118)),
                ((lcL + 12 * sx, xh - 118), (lcL + 14 * sx, xh * 0.52), (lcR - 10 * sx, xh * 0.54), (lcR - 8 * sx, 128)),
                ((lcR - 8 * sx, 128), (lcR - 6 * sx, -ov), (lcL + 42 * sx, -ov), (lcL + 6 * sx, 66)),
            ],
            v * 0.96, h * 0.92,
        )
        if is_slab:
            g.rect(lcR - 64 * sx, xh - 115, lcR - 14 * sx, xh - 10)
            g.rect(lcL + 8 * sx, 10, lcL + 58 * sx, 115)

    elif ch == "t":
        sx_t = cx - 22 * sx
        g.stroke_cubic_chain(
            [
                ((sx_t, 710), (sx_t, 480), (sx_t, 220), (sx_t, 118)),
                ((sx_t, 118), (sx_t, 12), (sx_t + 60 * sx, -ov), (lcR + 8 * sx, 18)),
            ],
            v, h,
        )
        g.rect(lcL - 8, xh - h, lcR - 6 * sx, xh)

    elif ch == "u":
        x1 = lcL + v * 0.5
        x2 = lcR - v * 0.5
        g.rect(lcR - v, 0, lcR, xh)
        g.stroke_cubic_chain(
            [
                ((x1, xh), (x1, 340), (x1, 220), (x1, 145)),
                ((x1, 145), (x1 + 10 * sx, -ov), (x2 - 16 * sx, -ov), (x2, 145)),
            ],
            v, h,
        )
        if is_eng:
            wedge_top_left(lcL, xh, 66)
            wedge_top_left(lcR - v, xh, 66)
            flared_foot(x2, 0, 8, 52, top=False)
        elif is_slab:
            slab(x1, xh, 72, 14, top=True)
            slab(x2, xh, 68, 14, top=True)
            slab(x2, 0, 14, 72, top=False)

    elif ch == "v":
        g.diag_bar(lcL + v * 0.45, xh, cx - 10 * sx, 0, v * 0.96)
        g.diag_bar(lcR - v * 0.45, xh, cx + 10 * sx, 0, v * 0.96)

    elif ch == "x":
        g.diag_bar(lcL + v * 0.45, xh, lcR - v * 0.45, 0, v * 0.94)
        g.diag_bar(lcR - v * 0.45, xh, lcL + v * 0.45, 0, v * 0.94)

    elif ch == "y":
        g.diag_bar(lcL + v * 0.45, xh, cx - 4 * sx, 0, v * 0.94)
        g.diag_bar(lcR - v * 0.45, xh, lcL + 42 * sx, -210, v * 0.94)

    # ====================== DIGITS ======================
    elif ch == "0":
        rx = (R - L) * 0.49
        ry = cap * 0.5 + ov
        g.ring(cx, cap * 0.5, rx, ry, v, h, k=k)
        if is_deco:
            # Iconic Art Deco tall diamond center!
            g.diamond(cx, cap * 0.5, 48 * sx, 74)
        elif is_eng:
            # Refined round dot
            g.oval(cx, cap * 0.5, 44 * sx, 44)
        else:
            # Crisp full diagonal typewriter slash!
            g.diag_bar(L + 42 * sx, 75, R - 42 * sx, cap - 75, v * 0.68)

    elif ch == "1":
        sx_1 = cx + 16 * sx
        g.rect(sx_1 - v * 0.5, 0, sx_1 + v * 0.5, cap)
        if is_deco:
            # Crisp angled Art Deco beak, no bulky base? Wait: clean minimal base bar for coding clarity
            g.polygon([
                (sx_1 - 142 * sx, cap - 118),
                (sx_1 - 142 * sx, cap - 118 - h),
                (sx_1 + v * 0.5, cap - h),
                (sx_1 + v * 0.5, cap),
                (sx_1 - 8 * sx, cap),
            ])
            g.rect(L + 26 * sx, 0, R - 10 * sx, h)
        elif is_eng:
            wedge_top_left(sx_1 - v * 0.5, cap, 132)
            flared_foot(sx_1, 0, 155, 135, top=False)
        else:
            slab(sx_1, cap, 148, v * 0.5, top=True)
            slab(sx_1, 0, 168, 152, top=False)

    # ====================== SYMBOLS / LIGATURES ======================
    elif ch == "{":
        mx = cx + 22 * sx
        if is_deco:
            # Sharp geometric Art Deco chevron curly brace!
            g.stroke_cubic_chain(
                [
                    ((R - 14 * sx, 760), (cx - 10 * sx, 760), (mx - 68 * sx, 725), (mx - 68 * sx, 590)),
                    ((mx - 68 * sx, 590), (mx - 68 * sx, 430), (mx - 68 * sx, 385), (L + 8 * sx, 320)),
                ],
                v * 0.86, h * 0.86,
            )
            g.stroke_cubic_chain(
                [
                    ((L + 8 * sx, 320), (mx - 68 * sx, 255), (mx - 68 * sx, 210), (mx - 68 * sx, 50)),
                    ((mx - 68 * sx, 50), (mx - 68 * sx, -85), (cx - 10 * sx, -120), (R - 14 * sx, -120)),
                ],
                v * 0.86, h * 0.86,
            )
        else:
            g.stroke_cubic_chain(
                [
                    ((R - 16 * sx, 760), (cx - 14 * sx, 760), (mx - 62 * sx, 710), (mx - 62 * sx, 560)),
                    ((mx - 62 * sx, 560), (mx - 62 * sx, 410), (mx - 62 * sx, 355), (L + 10 * sx, 320)),
                ],
                v * 0.82, h * 0.88,
            )
            g.stroke_cubic_chain(
                [
                    ((L + 10 * sx, 320), (mx - 62 * sx, 285), (mx - 62 * sx, 230), (mx - 62 * sx, 80)),
                    ((mx - 62 * sx, 80), (mx - 62 * sx, -70), (cx - 14 * sx, -120), (R - 16 * sx, -120)),
                ],
                v * 0.82, h * 0.88,
            )

    elif ch == "}":
        mx = cx - 22 * sx
        g.stroke_cubic_chain(
            [
                ((L + 16 * sx, 760), (cx + 14 * sx, 760), (mx + 62 * sx, 710), (mx + 62 * sx, 560)),
                ((mx + 62 * sx, 560), (mx + 62 * sx, 410), (mx + 62 * sx, 355), (R - 10 * sx, 320)),
            ],
            v * 0.84, h * 0.86,
        )
        g.stroke_cubic_chain(
            [
                ((R - 10 * sx, 320), (mx + 62 * sx, 285), (mx + 62 * sx, 230), (mx + 62 * sx, 80)),
                ((mx + 62 * sx, 80), (mx + 62 * sx, -70), (cx + 14 * sx, -120), (L + 16 * sx, -120)),
            ],
            v * 0.84, h * 0.86,
        )

    elif ch == "[":
        g.rect(cx - 75 * sx, -120, cx - 75 * sx + v * 0.85, 760)
        g.rect(cx - 75 * sx, 760 - h * 0.95, R - 26 * sx, 760)
        g.rect(cx - 75 * sx, -120, R - 26 * sx, -120 + h * 0.95)

    elif ch == "]":
        g.rect(cx + 75 * sx - v * 0.85, -120, cx + 75 * sx, 760)
        g.rect(L + 26 * sx, 760 - h * 0.95, cx + 75 * sx, 760)
        g.rect(L + 26 * sx, -120, cx + 75 * sx, -120 + h * 0.95)

    elif ch == "(":
        g.stroke_cubic_chain(
            [((cx + 85 * sx, 765), (cx - 95 * sx, 560), (cx - 95 * sx, 80), (cx + 85 * sx, -125))],
            v * 0.86, h * 0.86,
        )

    elif ch == ")":
        g.stroke_cubic_chain(
            [((cx - 85 * sx, 765), (cx + 95 * sx, 560), (cx + 95 * sx, 80), (cx - 85 * sx, -125))],
            v * 0.86, h * 0.86,
        )

    elif ch == "-":
        g.rect(L + 14 * sx, 300 - h * 0.45, R - 14 * sx, 300 + h * 0.45)
    elif ch == "—":
        g.rect(18 * sx, 300 - h * 0.45, advance - 18 * sx, 300 + h * 0.45)
    elif ch == ":":
        dot(cx, 430, r=48)
        dot(cx, 62, r=48)
    elif ch == ",":
        dot(cx + 6 * sx, 60, r=46)
        g.stroke_cubic_chain(
            [((cx + 22 * sx, 42), (cx + 24 * sx, -30), (cx - 12 * sx, -96), (cx - 60 * sx, -126))],
            v * 0.68, h * 0.72, end_cap="soft",
        )
    elif ch == ".":
        dot(cx, 54, r=48)
    elif ch == "'":
        g.rect(cx - v * 0.40, 540, cx + v * 0.40, 740)
    elif ch == "/":
        g.diag_bar(L + 48 * sx, -95, R - 48 * sx, 765, v * 0.84)
    elif ch == "->":
        g = GlyphCanvas(advance * 2)
        g.rect(L, 300 - h * 0.44, advance * 2 - L - 60, 300 + h * 0.44)
        tip_x = advance * 2 - L - 16
        g.capsule((tip_x - 210, 495), (tip_x, 300), max(h * 0.96, 62), cap="soft")
        g.capsule((tip_x - 210, 105), (tip_x, 300), max(h * 0.96, 62), cap="soft")
        return g
    elif ch == "=>":
        g = GlyphCanvas(advance * 2)
        tip_x = advance * 2 - L - 16
        g.rect(L, 385 - h * 0.44, tip_x - 105, 385 + h * 0.44)
        g.rect(L, 215 - h * 0.44, tip_x - 105, 215 + h * 0.44)
        g.capsule((tip_x - 220, 510), (tip_x, 300), max(h * 0.96, 62), cap="soft")
        g.capsule((tip_x - 220, 90), (tip_x, 300), max(h * 0.96, 62), cap="soft")
        return g
    elif ch == "!=":
        g = GlyphCanvas(advance * 2)
        g.rect(L + 30, 385 - h * 0.44, advance * 2 - L - 30, 385 + h * 0.44)
        g.rect(L + 30, 215 - h * 0.44, advance * 2 - L - 30, 215 + h * 0.44)
        g.diag_bar(advance - 130, 40, advance + 130, 560, v * 0.82)
        return g

    return g


def _draw_cursive(ch: str, advance: int = 600) -> GlyphCanvas:
    """True cursive handwriting italic prototype with calligraphic nib modulation."""
    g = GlyphCanvas(advance)
    sx = advance / 600.0
    v = 76.0
    thin = 46.0
    nib = 35.0

    def cstroke(pts, cap_s="round", cap_e="round", ts=0.72, te=0.72, tension=0.52):
        g.stroke_catmull(
            [(x * sx, y) for x, y in pts],
            v_stem=v,
            nib_angle_deg=nib,
            thin_stem=thin,
            start_cap=cap_s,
            end_cap=cap_e,
            taper_start=ts,
            taper_end=te,
            tension=tension,
        )

    if ch == " ":
        return g
    elif ch == "G":
        cstroke([(495, 625), (415, 725), (245, 705), (120, 500), (105, 200),
                 (225, 10), (415, 30), (485, 185), (495, 325), (340, 330)], ts=0.8, te=0.85)
    elif ch == "B":
        cstroke([(230, 705), (175, 420), (120, 30), (72, 10)], ts=0.85, te=0.68)
        cstroke([(130, 665), (275, 725), (465, 695), (505, 555), (410, 415), (235, 385)], ts=0.68, te=0.8)
        cstroke([(240, 385), (455, 365), (520, 210), (430, 35), (220, 5), (125, 30)], ts=0.8, te=0.68)
    elif ch == "a":
        cstroke([(440, 445), (350, 535), (200, 495), (110, 315), (118, 125),
                 (220, 8), (355, 75), (445, 335), (475, 515)], ts=0.78, te=0.78)
        cstroke([(475, 515), (430, 295), (392, 95), (425, 12), (518, 65)], ts=0.85, te=0.62)
    elif ch == "b":
        cstroke([(145, 505), (255, 685), (320, 795), (265, 815), (195, 680),
                 (145, 380), (110, 95), (210, 5), (370, 75), (445, 255),
                 (420, 445), (305, 515), (165, 420)], ts=0.65, te=0.75)
    elif ch == "c":
        cstroke([(455, 455), (365, 530), (215, 495), (118, 320), (125, 120),
                 (240, 10), (405, 38), (495, 95)], ts=0.72, te=0.62)
    elif ch == "d":
        cstroke([(445, 435), (355, 530), (205, 495), (112, 310), (120, 120),
                 (225, 6), (365, 80), (445, 340)], ts=0.75, te=0.75)
        cstroke([(515, 795), (465, 520), (402, 110), (428, 12), (528, 70)], ts=0.78, te=0.62)
    elif ch == "e":
        cstroke([(125, 235), (310, 295), (455, 405), (430, 522), (295, 530),
                 (145, 415), (105, 200), (165, 28), (325, 8), (485, 88)], ts=0.72, te=0.62)
    elif ch == "f":
        cstroke([(475, 745), (415, 815), (320, 775), (275, 550), (205, 140),
                 (155, -135), (90, -210), (35, -175)], ts=0.72, te=0.68)
        cstroke([(145, 495), (325, 515), (465, 525)], ts=0.72, te=0.72)
    elif ch == "g":
        cstroke([(448, 445), (355, 535), (205, 495), (118, 315), (132, 130),
                 (240, 25), (375, 105), (455, 360), (480, 515)], ts=0.75, te=0.78)
        cstroke([(480, 515), (425, 220), (365, -70), (265, -205), (135, -195),
                 (105, -105), (215, -35), (495, 95)], ts=0.85, te=0.60)
    elif ch == "h":
        cstroke([(135, 515), (255, 705), (315, 805), (255, 815), (195, 665),
                 (140, 320), (95, 18)], ts=0.65, te=0.82)
        cstroke([(145, 290), (255, 495), (380, 525), (420, 410), (365, 120),
                 (395, 15), (520, 82)], ts=0.65, te=0.62)
    elif ch == "i":
        cstroke([(155, 425), (270, 520), (310, 515), (240, 215), (225, 55),
                 (295, 10), (435, 85)], ts=0.65, te=0.62)
        g.oval(355 * sx, 685, 42 * sx, 42, k=0.56)
    elif ch == "j":
        cstroke([(195, 435), (325, 520), (365, 510), (295, 160), (235, -110),
                 (150, -208), (65, -180)], ts=0.65, te=0.65)
        g.oval(405 * sx, 685, 42 * sx, 42, k=0.56)
    elif ch == "l":
        cstroke([(170, 505), (295, 695), (355, 805), (295, 815), (235, 675),
                 (175, 295), (170, 75), (245, 8), (415, 88)], ts=0.65, te=0.62)
    elif ch == "m":
        cstroke([(52, 415), (115, 515), (95, 275), (65, 20)], ts=0.65, te=0.82)
        cstroke([(95, 295), (175, 495), (265, 525), (285, 420), (245, 210), (220, 20)], ts=0.65, te=0.82)
        cstroke([(255, 295), (345, 495), (435, 525), (460, 420), (415, 130), (435, 18), (545, 82)], ts=0.65, te=0.62)
    elif ch == "n":
        cstroke([(95, 415), (175, 515), (145, 275), (105, 18)], ts=0.65, te=0.82)
        cstroke([(150, 290), (255, 495), (375, 525), (415, 415), (360, 120), (390, 15), (520, 82)], ts=0.65, te=0.62)
    elif ch == "o":
        cstroke([(355, 528), (205, 490), (110, 310), (125, 115), (245, 8),
                 (395, 55), (475, 235), (455, 435), (355, 528)], ts=0.82, te=0.82)
    elif ch == "p":
        cstroke([(125, 425), (200, 520), (135, 120), (75, -205)], ts=0.65, te=0.78)
        cstroke([(175, 345), (285, 515), (415, 525), (485, 385), (450, 165),
                 (325, 15), (190, 45)], ts=0.72, te=0.72)
    elif ch == "r":
        cstroke([(115, 415), (210, 525), (265, 515), (225, 315), (165, 18)], ts=0.65, te=0.82)
        cstroke([(225, 330), (320, 495), (435, 525), (500, 465)], ts=0.72, te=0.68)
    elif ch == "s":
        cstroke([(440, 465), (355, 530), (225, 495), (195, 385), (310, 275),
                 (425, 175), (385, 45), (245, 8), (110, 55)], ts=0.72, te=0.68)
    elif ch == "t":
        cstroke([(355, 735), (295, 410), (235, 100), (285, 12), (445, 78)], ts=0.78, te=0.62)
        cstroke([(135, 505), (320, 525), (465, 532)], ts=0.72, te=0.72)
    elif ch == "u":
        cstroke([(105, 420), (185, 520), (150, 210), (165, 45), (265, 12),
                 (390, 145), (465, 515)], ts=0.65, te=0.78)
        cstroke([(465, 515), (415, 225), (388, 65), (428, 12), (530, 80)], ts=0.82, te=0.62)
    elif ch == "v":
        cstroke([(105, 420), (180, 515), (170, 240), (225, 20), (355, 195), (465, 515), (520, 485)], ts=0.65, te=0.68)
    elif ch == "x":
        cstroke([(115, 425), (215, 515), (320, 260), (405, 25), (515, 85)], ts=0.65, te=0.62)
        cstroke([(475, 485), (315, 265), (120, 15)], ts=0.72, te=0.72)
    elif ch == "y":
        cstroke([(105, 420), (185, 520), (155, 205), (175, 45), (275, 15), (395, 150), (468, 515)], ts=0.65, te=0.78)
        cstroke([(468, 515), (410, 200), (345, -80), (245, -205), (125, -195), (102, -108), (210, -35), (490, 95)], ts=0.82, te=0.60)
    elif ch == "/":
        cstroke([(150, -85), (315, 340), (465, 755)], ts=0.85, te=0.85)
    elif ch == ".":
        g.oval(245 * sx, 54, 44 * sx, 44, k=0.56)
    elif ch == ",":
        g.oval(255 * sx, 62, 42 * sx, 42, k=0.56)
        cstroke([(275, 45), (260, -45), (185, -125)], ts=0.78, te=0.60)
    elif ch == "'":
        cstroke([(365, 735), (325, 630), (285, 535)], ts=0.88, te=0.65)
    elif ch == "—":
        cstroke([(45, 295), (300, 305), (555, 315)], ts=0.82, te=0.82)
    else:
        g = draw_glyph_sample(ch, "artdeco", advance)
        g.shear(-11.0, pivot_y=270.0)
        return g
    return g


# ---------------------------------------------------------------------------
# Cairo rendering helpers
# ---------------------------------------------------------------------------

def render_glyph_cairo(
    ctx: cairo.Context,
    g: GlyphCanvas,
    x: float,
    y_baseline: float,
    scale: float,
    color: tuple[float, float, float],
) -> None:
    ctx.save()
    ctx.translate(x, y_baseline)
    ctx.scale(scale, -scale)
    ctx.set_source_rgb(*color)
    ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
    ctx.new_path()
    for contour in g.contours:
        for cmd in contour:
            op = cmd[0]
            if op == "M":
                ctx.move_to(*cmd[1])
            elif op == "L":
                ctx.line_to(*cmd[1])
            elif op == "C":
                ctx.curve_to(*cmd[1], *cmd[2], *cmd[3])
            elif op == "Z":
                ctx.close_path()
    ctx.fill()
    ctx.restore()


def render_text_tokens(
    ctx: cairo.Context,
    tokens: list[tuple[str, str, tuple[float, float, float]]],
    x: float,
    y_baseline: float,
    font_px: float,
    advance: int = 600,
) -> float:
    scale = font_px / 1000.0
    cur_x = x
    for text, style, color in tokens:
        if text in ("->", "=>", "!="):
            g = draw_glyph_sample(text, style, advance)
            render_glyph_cairo(ctx, g, cur_x, y_baseline, scale, color)
            cur_x += g.width * scale
        else:
            for ch in text:
                g = draw_glyph_sample(ch, style, advance)
                render_glyph_cairo(ctx, g, cur_x, y_baseline, scale, color)
                cur_x += g.width * scale
    return cur_x


def draw_label(
    ctx: cairo.Context,
    text: str,
    x: float,
    y: float,
    size: float = 18.0,
    color: tuple[float, float, float] = (0.35, 0.22, 0.28),
    bold: bool = False,
) -> None:
    ctx.save()
    ctx.select_font_face(
        "DejaVu Sans",
        cairo.FONT_SLANT_NORMAL,
        cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL,
    )
    ctx.set_font_size(size)
    ctx.set_source_rgb(*color)
    ctx.move_to(x, y)
    ctx.show_text(text)
    ctx.restore()


def draw_rounded_card(
    ctx: cairo.Context,
    x: float,
    y: float,
    w: float,
    h: float,
    r: float,
    fill: tuple[float, float, float],
    stroke: tuple[float, float, float] | None = None,
    stroke_w: float = 2.0,
) -> None:
    ctx.save()
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()
    ctx.set_source_rgb(*fill)
    ctx.fill_preserve()
    if stroke is not None:
        ctx.set_source_rgb(*stroke)
        ctx.set_line_width(stroke_w)
        ctx.stroke()
    else:
        ctx.new_path()
    ctx.restore()


BG_CREAM    = (0.976, 0.945, 0.922)
CARD_LIGHT  = (1.000, 0.988, 0.976)
CARD_TINT   = (0.955, 0.914, 0.900)
CARD_DARK   = (0.145, 0.102, 0.153)
ROSE_PINK   = (0.898, 0.627, 0.667)
GOLD_BRASS  = (0.769, 0.588, 0.278)
BURGUNDY    = (0.439, 0.137, 0.220)
INK_DARK    = (0.173, 0.118, 0.165)
INK_MUTED   = (0.460, 0.365, 0.415)
SYN_CREAM   = (0.965, 0.933, 0.902)
SYN_PINK    = (0.953, 0.678, 0.725)
SYN_GOLD    = (0.945, 0.784, 0.455)
SYN_MINT    = (0.635, 0.855, 0.780)
SYN_COMMENT = (0.725, 0.615, 0.745)


def build_aesthetic_comparison(out_path: Path) -> None:
    W, H = 1960, 1980
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)

    ctx.set_source_rgb(*BG_CREAM)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()

    # Header
    ctx.set_source_rgb(*BURGUNDY)
    ctx.rectangle(0, 0, W, 126)
    ctx.fill()
    ctx.set_source_rgb(*GOLD_BRASS)
    ctx.rectangle(0, 126, W, 6)
    ctx.fill()

    draw_label(ctx, "BUDAPEST MONO — 3 DISTINCT AESTHETIC DIRECTIONS", 64, 58, 30, (0.98, 0.94, 0.88), bold=True)
    draw_label(
        ctx,
        "Compare silhouette, stroke contrast, a/g/E/R/Q/0/l construction, and serifs — plus the paired Cursive Italic below",
        64, 98, 19, ROSE_PINK,
    )

    styles_meta = [
        (
            "artdeco",
            "OPTION 1 — Grand Art Deco Geometric (Futura / 1930s Lobby Brass)",
            "Pure compass-circle bowls, monolinear weight, single-story circular 'a', high-waisted E/F/H/B, sharp A/M, diamond dots & diamond '0', zero serifs.",
        ),
        (
            "engraved",
            "OPTION 2 — Viennese Engraved Semi-Serif (Boutique Hotel Plaque)",
            "High stroke contrast (thick stems, crisp thin horizontals), chiseled wedge serifs, two-story humanist 'a', spectacle two-story 'g', flared terminals, dotted '0'.",
        ),
        (
            "slab",
            "OPTION 3 — Mendl's Vintage Slab-Serif (Continental Typewriter)",
            "Bold full-width rectangular slabs on every stem, heavy vertical beaks on E/F/G/s, boxy squarish bowls, ball terminals on a/c/f/g/r, slashed '0'.",
        ),
    ]

    card_x = 52
    card_w = W - 104
    card_h = 468
    gap = 26
    y0 = 158

    for idx, (st_key, title, desc) in enumerate(styles_meta):
        cy = y0 + idx * (card_h + gap)
        draw_rounded_card(ctx, card_x, cy, card_w, card_h, 14, CARD_LIGHT, ROSE_PINK, 2.5)
        draw_rounded_card(ctx, card_x + 20, cy + 20, 8, card_h - 40, 4, BURGUNDY if idx == 0 else GOLD_BRASS)

        draw_label(ctx, title, card_x + 48, cy + 50, 24, BURGUNDY, bold=True)
        draw_label(ctx, desc, card_x + 48, cy + 80, 16, INK_MUTED)

        # Big zoomed signature glyph strip fitting cleanly inside 1020px box!
        draw_rounded_card(ctx, card_x + 46, cy + 100, 1020, 148, 10, CARD_TINT)
        draw_label(ctx, "KEY SIGNATURE GLYPHS (ZOOMED):", card_x + 62, cy + 124, 13, INK_MUTED, bold=True)
        render_text_tokens(
            ctx,
            [("AEGRQ agirl 01", st_key, BURGUNDY)],
            card_x + 68, cy + 218, font_px=104,
        )

        # Medium specimen word + full character strip
        render_text_tokens(
            ctx,
            [("Grand Budapest", st_key, INK_DARK)],
            card_x + 52, cy + 332, font_px=76,
        )
        render_text_tokens(
            ctx,
            [
                ("0O 1lI  abdefghimnors  ", st_key, INK_DARK),
                ("->", st_key, BURGUNDY),
                (" ", st_key, INK_DARK),
                ("=>", st_key, BURGUNDY),
                (" ", st_key, INK_DARK),
                ("!=", st_key, BURGUNDY),
            ],
            card_x + 52, cy + 418, font_px=46,
        )

        # Right side: Dark terminal realistic code block
        bx = card_x + 1094
        by = cy + 100
        bw = card_w - 1122
        bh = card_h - 124
        draw_rounded_card(ctx, bx, by, bw, bh, 10, CARD_DARK, GOLD_BRASS, 1.5)

        code_px = 34
        render_text_tokens(
            ctx,
            [("// grand budapest hotel", "cursive", SYN_COMMENT)],
            bx + 26, by + 56, font_px=code_px,
        )
        render_text_tokens(
            ctx,
            [
                ("fn ", st_key, SYN_PINK),
                ("guest", st_key, SYN_CREAM),
                ("(", st_key, SYN_GOLD),
                ("id", st_key, SYN_CREAM),
                (": ", st_key, SYN_GOLD),
                ("01", st_key, SYN_MINT),
                (") ", st_key, SYN_GOLD),
                ("->", st_key, SYN_PINK),
                (" {", st_key, SYN_GOLD),
            ],
            bx + 26, by + 116, font_px=code_px,
        )
        render_text_tokens(
            ctx,
            [
                ("  // ", "cursive", SYN_COMMENT),
                ("mendl's box", "cursive", SYN_COMMENT),
            ],
            bx + 26, by + 174, font_px=code_px,
        )
        render_text_tokens(
            ctx,
            [
                ("  if ", st_key, SYN_PINK),
                ("age ", st_key, SYN_CREAM),
                ("!=", st_key, SYN_GOLD),
                (" 0 ", st_key, SYN_MINT),
                ("=>", st_key, SYN_PINK),
                (" [a,g,l]", st_key, SYN_CREAM),
            ],
            bx + 26, by + 234, font_px=code_px,
        )
        render_text_tokens(
            ctx,
            [
                ("  return ", st_key, SYN_PINK),
                ("EARG", st_key, SYN_MINT),
                (".", st_key, SYN_GOLD),
                ("Q", st_key, SYN_CREAM),
            ],
            bx + 26, by + 290, font_px=code_px,
        )
        render_text_tokens(
            ctx,
            [("}", st_key, SYN_GOLD)],
            bx + 26, by + 332, font_px=code_px,
        )

    # Bottom card: Cursive Handwriting Italic Showcase
    iy = y0 + 3 * (card_h + gap)
    ih = 304
    draw_rounded_card(ctx, card_x, iy, card_w, ih, 14, CARD_DARK, GOLD_BRASS, 2.5)
    draw_label(
        ctx,
        "PAIRED CURSIVE HANDWRITING ITALIC (Works with Option 1, 2, or 3)",
        card_x + 40, iy + 46, 23, SYN_GOLD, bold=True,
    )
    draw_label(
        ctx,
        "True fountain-pen calligraphic lowercase (single-story a, looped b/h/l, descender f/g/j/y) — for comments, keywords & docstrings.",
        card_x + 40, iy + 78, 16, ROSE_PINK,
    )
    render_text_tokens(
        ctx,
        [("Grand Budapest — cursive italic", "cursive", SYN_CREAM)],
        card_x + 44, iy + 174, font_px=76,
    )
    render_text_tokens(
        ctx,
        [("a b c d e f g h i j l m n o p r s t u v x y", "cursive", SYN_PINK)],
        card_x + 44, iy + 260, font_px=50,
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    surf.write_to_png(str(out_path))


if __name__ == "__main__":
    out_dir = ROOT / "specimen" / "previews"
    p1 = out_dir / "aesthetic_styles.png"
    build_aesthetic_comparison(p1)
    print("Generated:", p1)
