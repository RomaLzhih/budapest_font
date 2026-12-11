"""Upright figures 0-9 (plus stylistic zero variants) in Viennese Engraved style."""

from __future__ import annotations

from budapest.drawing import GlyphCanvas
from budapest.metrics import StyleConfig


def build_digits(s: StyleConfig) -> dict[str, GlyphCanvas]:
    glyphs: dict[str, GlyphCanvas] = {}
    v = s.v_stem
    h = s.h_stem
    cap = float(s.fig_height)
    ov = float(s.overshoot)
    L = s.left + 4
    R = s.right - 4
    cx = s.cx
    k = s.superellipse_k
    sf = s.serif_flare
    sh = s.serif_height
    tip_h = s.serif_tip_h

    def flare(xc: float, y: float, left_e: float, right_e: float, top: bool = False) -> None:
        g.flared_serif(xc, y, v, left_e, right_e, top=top, tip_h=tip_h, flare_h=sh)

    # 0 — default: Viennese round-dotted zero
    def _zero_base() -> GlyphCanvas:
        z = GlyphCanvas(s.advance)
        rx = (R - L) * 0.49
        ry = cap * 0.5 + ov
        z.ring(cx, cap * 0.5, rx, ry, v, h, k=k)
        return z

    g = _zero_base()
    dot_r = 50.0 if not s.is_bold else 60.0
    g.oval(cx, cap * 0.5, dot_r, dot_r)
    glyphs["zero"] = g

    # zero.ss01 — Slashed zero
    g = _zero_base()
    g.diag_bar(L + 44, 72, R - 44, cap - 72, v * 0.62)
    glyphs["zero.ss01"] = g

    # zero.ss02 — Art Deco diamond-dot zero
    g = _zero_base()
    g.diamond(cx, cap * 0.5, 48 if not s.is_bold else 56, 74 if not s.is_bold else 84)
    glyphs["zero.ss02"] = g

    # 1 — full-bodied engraved wedge top + broad flared foot (W ~ 414)
    g = GlyphCanvas(s.advance)
    sx1 = cx + 22
    g.rect(sx1 - v * 0.5, 0, sx1 + v * 0.5, cap)
    g.wedge_top_left(sx1 - v * 0.5, cap, 168, drop=92)
    flare(sx1, 0, 212, 198, top=False)
    g.center_x_in_cell()
    glyphs["one"] = g

    # 2 — poised arched top + clean diagonal + engraved base bar inside [L, R]
    g = GlyphCanvas(s.advance)
    sl = L + v * 0.5
    sr = R - v * 0.5
    g.stroke_cubic_chain(
        [
            ((sl + 8, cap - 178), (sl + 16, cap + ov - h * 0.44), (sr - 6, cap + ov - h * 0.44), (sr - 2, cap - 198)),
            ((sr - 2, cap - 198), (sr - 2, cap - 342), (sl + 105, 185), (L + v * 0.44, h * 0.42)),
        ],
        v * 0.96, h * 0.98, start_cap="soft", end_cap="butt",
    )
    g.rect(L, 0, R, h)
    g.arm_flare(R, 0, h, direction="up", side="right", width=50, drop=102)
    glyphs["two"] = g

    # 3 — balanced double open bowls strictly inside [L, R]
    g = GlyphCanvas(s.advance)
    mid_y = cap * 0.535
    g.stroke_cubic_chain(
        [
            ((sl + 18, cap - 130), (sl + 66, cap + ov - h * 0.46), (sr - 14, cap + ov - h * 0.46), (sr - 14, cap - 172)),
            ((sr - 14, cap - 172), (sr - 14, mid_y + 16), (cx + 12, mid_y), (cx - 48, mid_y)),
        ],
        v * 0.94, h * 0.96, start_cap="soft", end_cap="butt",
    )
    g.stroke_cubic_chain(
        [
            ((cx - 48, mid_y), (cx + 28, mid_y), (sr, mid_y - 38), (sr, mid_y * 0.48)),
            ((sr, mid_y * 0.48), (sr, -ov + h * 0.46), (sl + 52, -ov + h * 0.46), (sl + 8, 138)),
        ],
        v * 0.98, h * 0.98, start_cap="butt", end_cap="soft",
    )
    glyphs["three"] = g

    # 4 — architectural open-top triangle + crisp crossbar + flared stem foot
    g = GlyphCanvas(s.advance)
    sx4 = R - 86
    bar_y = 228.0
    g.rect(sx4 - v * 0.5, 0, sx4 + v * 0.5, cap)
    g.rect(L, bar_y - h * 0.5, R, bar_y + h * 0.5)
    g.diag_bar(L + v * 0.42, bar_y, sx4 - v * 0.25, cap, v * 0.90)
    flare(sx4, 0, 96, 86, top=False)
    glyphs["four"] = g

    # 5 — engraved top flag + generous lower bowl strictly inside [L, R]
    g = GlyphCanvas(s.advance)
    g.rect(L + 22, cap - h, R - 8, cap)
    g.arm_flare(R - 8, cap, h, direction="down", side="right", width=48, drop=92)
    g.rect(L + 22, cap * 0.49 - h * 0.32, L + 22 + v * 0.92, cap)
    g.stroke_cubic_chain(
        [
            ((L + 22 + v * 0.46, cap * 0.50), (cx - 10, cap * 0.58), (sr, cap * 0.54), (sr, 224)),
            ((sr, 224), (sr, -ov + h * 0.46), (sl + 52, -ov + h * 0.46), (sl + 6, 132)),
        ],
        v * 0.96, h * 0.98, start_cap="butt", end_cap="soft",
    )
    glyphs["five"] = g

    # 6 — sweeping curved back + full-width round lower bowl
    g = GlyphCanvas(s.advance)
    bowl_cy = 225.0
    bowl_ry = 225.0 + ov
    bowl_rx = (R - L) * 0.5
    g.ring(cx, bowl_cy, bowl_rx, bowl_ry, v * 0.96, h * 0.96, k=k)
    g.stroke_cubic_chain(
        [
            ((L + v * 0.48, bowl_cy), (L + v * 0.48, 515), (cx - 10, cap + ov), (R - 44, cap - 34)),
        ],
        v * 0.96, h * 0.96, start_cap="butt", end_cap="soft",
    )
    glyphs["six"] = g

    # 7 — full top bar with left engraved flare + graceful diagonal sweep
    g = GlyphCanvas(s.advance)
    g.rect(L, cap - h, R, cap)
    g.arm_flare(L, cap, h, direction="down", side="left", width=52, drop=110)
    g.stroke_cubic_chain(
        [((R - v * 0.45, cap - h * 0.4), (R - 110, 440), (cx - 42, 220), (L + 112, 0))],
        v * 0.98, h * 0.98, start_cap="butt", end_cap="butt",
    )
    glyphs["seven"] = g

    # 8 — poised upper oval + wider lower oval
    g = GlyphCanvas(s.advance)
    split = cap * 0.53
    urx = (R - L) * 0.44
    ury = (cap - split) * 0.5 + h * 0.35 + ov * 0.5
    g.ring(cx, (split + cap) * 0.5, urx, ury, v * 0.94, h * 0.94, k=k)
    lrx = (R - L) * 0.50
    lry = split * 0.5 + h * 0.35 + ov * 0.5
    g.ring(cx, split * 0.5, lrx, lry, v * 0.96, h * 0.96, k=k)
    glyphs["eight"] = g

    # 9 — full-width upper bowl + sweeping curved tail
    g = GlyphCanvas(s.advance)
    bowl_cy = cap - 225.0
    bowl_ry = 225.0 + ov
    bowl_rx = (R - L) * 0.5
    g.ring(cx, bowl_cy, bowl_rx, bowl_ry, v * 0.96, h * 0.96, k=k)
    g.stroke_cubic_chain(
        [
            ((R - v * 0.48, bowl_cy), (R - v * 0.48, 205), (cx + 10, -ov), (L + 44, 34)),
        ],
        v * 0.96, h * 0.96, start_cap="butt", end_cap="soft",
    )
    glyphs["nine"] = g

    return glyphs
