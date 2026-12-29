"""Multi-cell programming ligatures for Budapest Mono.

Uses the strict fixed-pitch spacer technique: every ligature glyph has
advance width = one cell (preserving isFixedPitch=1 everywhere), while its vector
artwork spans x in [-(N-1)*advance, advance] over the preceding (N-1) empty LIG cells.
"""

from __future__ import annotations

import math

from budapest.drawing import GlyphCanvas
from budapest.metrics import StyleConfig


def _make_liga(advance: int, cells: int, draw_fn) -> GlyphCanvas:
    """Build an N-cell ligature in local [0, N*advance], then shift to [-(N-1)*advance, advance]."""
    g = GlyphCanvas(advance)
    draw_fn(g, float(cells * advance))
    if cells > 1:
        g.translate(-float((cells - 1) * advance), 0.0)
    return g


def build_ligatures(
    s: StyleConfig,
    base_glyphs: dict[str, GlyphCanvas],
) -> dict[str, GlyphCanvas]:
    glyphs: dict[str, GlyphCanvas] = {}
    adv = s.advance
    k = adv / 600.0  # the distances below were set in a 600 cell and stretch with it
    v = s.v_stem
    h = s.h_stem
    om = s.op_mid  # 300.0
    bar_t = h * 0.94
    L = s.left
    dot_r = 64.0 if not s.is_bold else 76.0
    dot_y = 66.0 if not s.is_bold else 76.0

    # Empty one-cell spacer glyph for multi-cell calt ligatures
    glyphs["LIG"] = GlyphCanvas(adv)

    def _arrow_head_right(g: GlyphCanvas, tip_x: float, cy: float = om, size: float = 200.0) -> None:
        g.strokes([
            ((tip_x - size * 1.05, cy + size), (tip_x, cy)),
            ((tip_x - size * 1.05, cy - size), (tip_x, cy)),
        ], bar_t * 1.04)

    def _arrow_head_left(g: GlyphCanvas, tip_x: float, cy: float = om, size: float = 200.0) -> None:
        g.strokes([
            ((tip_x + size * 1.05, cy + size), (tip_x, cy)),
            ((tip_x + size * 1.05, cy - size), (tip_x, cy)),
        ], bar_t * 1.04)

    # ---- Arrows (2-cell) ----
    # ->
    def _r_arrow(g: GlyphCanvas, W: float) -> None:
        tip = W - L - 14
        g.rect(L + 8, om - bar_t * 0.48, tip - 42, om + bar_t * 0.48)
        _arrow_head_right(g, tip, om, 198.0)

    glyphs["hyphen_greater.liga"] = _make_liga(adv, 2, _r_arrow)

    # <-
    def _l_arrow(g: GlyphCanvas, W: float) -> None:
        tip = L + 14
        g.rect(tip + 42, om - bar_t * 0.48, W - L - 8, om + bar_t * 0.48)
        _arrow_head_left(g, tip, om, 198.0)

    glyphs["less_hyphen.liga"] = _make_liga(adv, 2, _l_arrow)

    # =>
    def _fat_r_arrow(g: GlyphCanvas, W: float) -> None:
        tip = W - L - 14
        g.rect(L + 8, om + 82 - bar_t * 0.46, tip - 102, om + 82 + bar_t * 0.46)
        g.rect(L + 8, om - 82 - bar_t * 0.46, tip - 102, om - 82 + bar_t * 0.46)
        _arrow_head_right(g, tip, om, 212.0)

    glyphs["equal_greater.liga"] = _make_liga(adv, 2, _fat_r_arrow)

    # ~>
    def _wave_r_arrow(g: GlyphCanvas, W: float) -> None:
        tip = W - L - 14
        end_x = tip - 46
        mid1 = L + (end_x - L) * 0.33
        mid2 = L + (end_x - L) * 0.67
        g.stroke_cubic_chain(
            [
                ((L + 8, om - 28), (L + 115 * k, om + 110), (mid1 + 25 * k, om - 110), (mid2, om + 28)),
                ((mid2, om + 28), (mid2 + 95 * k, om + 95), (end_x - 65 * k, om - 45), (end_x, om)),
            ],
            v * 0.80, h * 0.96, start_cap="soft", end_cap="butt",
        )
        _arrow_head_right(g, tip, om, 198.0)

    glyphs["asciitilde_greater.liga"] = _make_liga(adv, 2, _wave_r_arrow)

    # ---- Long Arrows (3-cell) ----
    # -->
    glyphs["hyphen_hyphen_greater.liga"] = _make_liga(adv, 3, _r_arrow)
    # <--
    glyphs["less_hyphen_hyphen.liga"] = _make_liga(adv, 3, _l_arrow)
    # ==>
    glyphs["equal_equal_greater.liga"] = _make_liga(adv, 3, _fat_r_arrow)
    # <==
    def _fat_l_arrow(g: GlyphCanvas, W: float) -> None:
        tip = L + 14
        g.rect(tip + 102, om + 82 - bar_t * 0.46, W - L - 8, om + 82 + bar_t * 0.46)
        g.rect(tip + 102, om - 82 - bar_t * 0.46, W - L - 8, om - 82 + bar_t * 0.46)
        _arrow_head_left(g, tip, om, 212.0)

    glyphs["less_equal_equal.liga"] = _make_liga(adv, 3, _fat_l_arrow)

    # <->
    def _both_arrow(g: GlyphCanvas, W: float) -> None:
        tl = L + 14
        tr = W - L - 14
        g.rect(tl + 42, om - bar_t * 0.48, tr - 42, om + bar_t * 0.48)
        _arrow_head_left(g, tl, om, 194.0)
        _arrow_head_right(g, tr, om, 194.0)

    glyphs["less_hyphen_greater.liga"] = _make_liga(adv, 3, _both_arrow)

    # <=>
    def _fat_both_arrow(g: GlyphCanvas, W: float) -> None:
        tl = L + 14
        tr = W - L - 14
        g.rect(tl + 102, om + 82 - bar_t * 0.46, tr - 102, om + 82 + bar_t * 0.46)
        g.rect(tl + 102, om - 82 - bar_t * 0.46, tr - 102, om - 82 + bar_t * 0.46)
        _arrow_head_left(g, tl, om, 208.0)
        _arrow_head_right(g, tr, om, 208.0)

    glyphs["less_equal_greater.liga"] = _make_liga(adv, 3, _fat_both_arrow)

    # ---- Equality & Comparisons ----
    # ==
    def _eq2(g: GlyphCanvas, W: float) -> None:
        g.rect(L + 8, om + 86 - bar_t * 0.48, W - L - 8, om + 86 + bar_t * 0.48)
        g.rect(L + 8, om - 86 - bar_t * 0.48, W - L - 8, om - 86 + bar_t * 0.48)

    glyphs["equal_equal.liga"] = _make_liga(adv, 2, _eq2)

    # ===
    def _eq3(g: GlyphCanvas, W: float) -> None:
        for dy in (-142, 0, 142):
            g.rect(L + 8, om + dy - bar_t * 0.46, W - L - 8, om + dy + bar_t * 0.46)

    glyphs["equal_equal_equal.liga"] = _make_liga(adv, 3, _eq3)

    # !=
    def _neq2(g: GlyphCanvas, W: float) -> None:
        _eq2(g, W)
        g.diag_bar(W * 0.5 - 126, om - 255, W * 0.5 + 126, om + 255, v * 0.80)

    glyphs["exclam_equal.liga"] = _make_liga(adv, 2, _neq2)

    # !==
    def _neq3(g: GlyphCanvas, W: float) -> None:
        _eq3(g, W)
        g.diag_bar(W * 0.5 - 148, om - 275, W * 0.5 + 148, om + 275, v * 0.82)

    glyphs["exclam_equal_equal.liga"] = _make_liga(adv, 3, _neq3)

    # <=
    def _lte(g: GlyphCanvas, W: float) -> None:
        cx_m = W * 0.5
        hw = 270.0 * k
        g.strokes([
            ((cx_m + hw, om + 235), (cx_m - hw, om + 62)),
            ((cx_m + hw, om - 110), (cx_m - hw, om + 62)),
        ], bar_t * 1.04)
        g.rect(cx_m - hw, om - 224, cx_m + hw, om - 224 + bar_t * 0.96)

    glyphs["less_equal.liga"] = _make_liga(adv, 2, _lte)

    # >=
    def _gte(g: GlyphCanvas, W: float) -> None:
        cx_m = W * 0.5
        hw = 270.0 * k
        g.strokes([
            ((cx_m - hw, om + 235), (cx_m + hw, om + 62)),
            ((cx_m - hw, om - 110), (cx_m + hw, om + 62)),
        ], bar_t * 1.04)
        g.rect(cx_m - hw, om - 224, cx_m + hw, om - 224 + bar_t * 0.96)

    glyphs["greater_equal.liga"] = _make_liga(adv, 2, _gte)

    # <> (diamond)
    def _diamond_op(g: GlyphCanvas, W: float) -> None:
        cx_m = W * 0.5
        hw = 330.0 * k
        hh = 215.0
        g.strokes([
            ((cx_m - hw, om), (cx_m, om + hh)),
            ((cx_m, om + hh), (cx_m + hw, om)),
            ((cx_m + hw, om), (cx_m, om - hh)),
            ((cx_m, om - hh), (cx_m - hw, om)),
        ], bar_t * 1.02)

    glyphs["less_greater.liga"] = _make_liga(adv, 2, _diamond_op)

    # |> (pipe right)
    def _pipe_r(g: GlyphCanvas, W: float) -> None:
        x0 = L + 95 * k
        tip = W - L - 60 * k
        g.strokes([
            ((x0, om + 225), (tip, om)),
            ((x0, om - 225), (tip, om)),
            ((x0, om - 225), (x0, om + 225)),
        ], bar_t * 1.02)

    glyphs["bar_greater.liga"] = _make_liga(adv, 2, _pipe_r)

    # <| (pipe left)
    def _pipe_l(g: GlyphCanvas, W: float) -> None:
        x1 = W - L - 95 * k
        tip = L + 60 * k
        g.strokes([
            ((x1, om + 225), (tip, om)),
            ((x1, om - 225), (tip, om)),
            ((x1, om - 225), (x1, om + 225)),
        ], bar_t * 1.02)

    glyphs["less_bar.liga"] = _make_liga(adv, 2, _pipe_l)

    # >> and << (tightly kerned chevrons)
    def _shr(g: GlyphCanvas, W: float) -> None:
        cx_m = W * 0.5
        for off in (-155 * k, 155 * k):
            g.strokes([
                ((cx_m + off - 175 * k, om + 205), (cx_m + off + 175 * k, om)),
                ((cx_m + off - 175 * k, om - 205), (cx_m + off + 175 * k, om)),
            ], bar_t * 1.02)

    glyphs["greater_greater.liga"] = _make_liga(adv, 2, _shr)

    def _shl(g: GlyphCanvas, W: float) -> None:
        cx_m = W * 0.5
        for off in (-155 * k, 155 * k):
            g.strokes([
                ((cx_m + off + 175 * k, om + 205), (cx_m + off - 175 * k, om)),
                ((cx_m + off + 175 * k, om - 205), (cx_m + off - 175 * k, om)),
            ], bar_t * 1.02)

    glyphs["less_less.liga"] = _make_liga(adv, 2, _shl)

    # := (walrus / assign — optically aligned colon + equal!)
    def _walrus(g: GlyphCanvas, W: float) -> None:
        g.dot_oval(240 * k, om + 115, r=dot_r)
        g.dot_oval(240 * k, om - 115, r=dot_r)
        g.rect(455 * k, om + 86 - bar_t * 0.48, W - L - 8, om + 86 + bar_t * 0.48)
        g.rect(455 * k, om - 86 - bar_t * 0.48, W - L - 8, om - 86 + bar_t * 0.48)

    glyphs["colon_equal.liga"] = _make_liga(adv, 2, _walrus)

    # :: and ::: (balanced operator-centered double/triple colons)
    def _col2(g: GlyphCanvas, W: float) -> None:
        for xx in (W * 0.5 - 155 * k, W * 0.5 + 155 * k):
            g.dot_oval(xx, om + 135, r=dot_r)
            g.dot_oval(xx, om - 135, r=dot_r)

    glyphs["colon_colon.liga"] = _make_liga(adv, 2, _col2)

    def _col3(g: GlyphCanvas, W: float) -> None:
        for xx in (W * 0.5 - 310 * k, W * 0.5, W * 0.5 + 310 * k):
            g.dot_oval(xx, om + 135, r=dot_r)
            g.dot_oval(xx, om - 135, r=dot_r)

    glyphs["colon_colon_colon.liga"] = _make_liga(adv, 3, _col3)

    # ---- Logic, Math, Ranges & Comments ----
    # && (tightly coupled double ampersand)
    def _amp2(g: GlyphCanvas, W: float) -> None:
        g.merge(base_glyphs["ampersand"], dx=55 * k)
        g.merge(base_glyphs["ampersand"], dx=adv - 55 * k)

    glyphs["ampersand_ampersand.liga"] = _make_liga(adv, 2, _amp2)

    # || (paired vertical bars)
    def _bar2(g: GlyphCanvas, W: float) -> None:
        bw = v * 0.42
        for xx in (W * 0.5 - 138 * k, W * 0.5 + 138 * k):
            g.rect(xx - bw, -165, xx + bw, 795)

    glyphs["bar_bar.liga"] = _make_liga(adv, 2, _bar2)

    # ?? (nullish coalescing — crisp paired questions)
    def _q2(g: GlyphCanvas, W: float) -> None:
        g.merge(base_glyphs["question"], dx=52 * k)
        g.merge(base_glyphs["question"], dx=adv - 52 * k)

    glyphs["question_question.liga"] = _make_liga(adv, 2, _q2)

    # ?. (optional chaining — gently closer dot)
    def _qdot(g: GlyphCanvas, W: float) -> None:
        g.merge(base_glyphs["question"], dx=42 * k)
        g.merge(base_glyphs["period"], dx=adv - 82 * k)

    glyphs["question_period.liga"] = _make_liga(adv, 2, _qdot)

    # ++ (joined double plus)
    def _plus2(g: GlyphCanvas, W: float) -> None:
        g.rect(L + 24, om - bar_t * 0.5, W - L - 24, om + bar_t * 0.5)
        for xx in (W * 0.5 - 185 * k, W * 0.5 + 185 * k):
            g.rect(xx - bar_t * 0.52, om - 196, xx + bar_t * 0.52, om + 196)

    glyphs["plus_plus.liga"] = _make_liga(adv, 2, _plus2)

    # -- (seamless em-bar for decrement / CLI flags)
    def _minus2(g: GlyphCanvas, W: float) -> None:
        g.rect(L + 12, om - bar_t * 0.48, W - L - 12, om + bar_t * 0.48)

    glyphs["hyphen_hyphen.liga"] = _make_liga(adv, 2, _minus2)

    # ** (tightly paired Viennese stars)
    def _star2(g: GlyphCanvas, W: float) -> None:
        g.merge(base_glyphs["asterisk"], dx=55 * k)
        g.merge(base_glyphs["asterisk"], dx=adv - 55 * k)

    glyphs["asterisk_asterisk.liga"] = _make_liga(adv, 2, _star2)

    # // (paired slanted comment slashes)
    def _slash2(g: GlyphCanvas, W: float) -> None:
        g.diag_bar(L + 145 * k, -105, W * 0.5 + 60 * k, 775, v * 0.76)
        g.diag_bar(W * 0.5 - 60 * k, -105, W - L - 145 * k, 775, v * 0.76)

    glyphs["slash_slash.liga"] = _make_liga(adv, 2, _slash2)

    # /* and */ (comment delimiters — balanced pairing)
    def _comment_open(g: GlyphCanvas, W: float) -> None:
        g.merge(base_glyphs["slash"], dx=40 * k)
        g.merge(base_glyphs["asterisk"], dx=adv - 45 * k)

    glyphs["slash_asterisk.liga"] = _make_liga(adv, 2, _comment_open)

    def _comment_close(g: GlyphCanvas, W: float) -> None:
        g.merge(base_glyphs["asterisk"], dx=45 * k)
        g.merge(base_glyphs["slash"], dx=adv - 40 * k)

    glyphs["asterisk_slash.liga"] = _make_liga(adv, 2, _comment_close)

    # <!-- (HTML comment open — 4 cells!)
    def _html_comment(g: GlyphCanvas, W: float) -> None:
        tip = L + 16
        _arrow_head_left(g, tip, om, 198.0)
        g.rect(tip + 46, om - bar_t * 0.48, W - L - 12, om + bar_t * 0.48)
        # Clean vertical bar accent over the shaft marking the '!'
        g.rect(adv + 240 * k, om - 185, adv + 240 * k + v * 0.78, om + 185)

    glyphs["less_exclam_hyphen_hyphen.liga"] = _make_liga(adv, 4, _html_comment)

    # .. / ... / ..= (range operators)
    def _dots2(g: GlyphCanvas, W: float) -> None:
        for xx in (W * 0.5 - 176 * k, W * 0.5 + 176 * k):
            g.dot_oval(xx, dot_y, r=dot_r)

    glyphs["period_period.liga"] = _make_liga(adv, 2, _dots2)

    def _dots3(g: GlyphCanvas, W: float) -> None:
        for xx in (W * 0.5 - 332 * k, W * 0.5, W * 0.5 + 332 * k):
            g.dot_oval(xx, dot_y, r=dot_r)

    glyphs["period_period_period.liga"] = _make_liga(adv, 3, _dots3)

    def _dots_eq(g: GlyphCanvas, W: float) -> None:
        for xx in (300 * k, 620 * k):
            g.dot_oval(xx, dot_y, r=dot_r)
        g.rect(940 * k, om + 86 - bar_t * 0.48, W - L - 12, om + 86 + bar_t * 0.48)
        g.rect(940 * k, om - 86 - bar_t * 0.48, W - L - 12, om - 86 + bar_t * 0.48)

    glyphs["period_period_equal.liga"] = _make_liga(adv, 3, _dots_eq)

    return glyphs
