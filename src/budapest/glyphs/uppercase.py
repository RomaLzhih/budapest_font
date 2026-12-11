"""Upright uppercase A-Z in Viennese Engraved Semi-Serif style.

Every glyph is optically balanced to fill the 600-unit monospace cell evenly,
with crisp vertical/horizontal stroke contrast and bracketed flared terminals.
"""

from __future__ import annotations

from budapest.drawing import GlyphCanvas
from budapest.metrics import StyleConfig


def build_uppercase(s: StyleConfig) -> dict[str, GlyphCanvas]:
    glyphs: dict[str, GlyphCanvas] = {}
    v = s.v_stem
    h = s.h_stem
    cap = float(s.cap_height)
    ov = float(s.overshoot)
    L = s.left
    R = s.right
    cx = s.cx
    mid = s.cap_mid
    k = s.superellipse_k
    sf = s.serif_flare
    sh = s.serif_height
    tip_h = s.serif_tip_h

    def flare(xc: float, y: float, left_e: float, right_e: float, top: bool = False, sw: float | None = None) -> None:
        g.flared_serif(xc, y, v if sw is None else sw, left_e, right_e, top=top, tip_h=tip_h, flare_h=sh)

    # A — engraved balanced diagonals + flared feet
    g = GlyphCanvas(s.advance)
    left_w = v * 0.90
    right_w = v * 1.02
    g.polygon([(L, 0), (L + left_w, 0), (cx + 14, cap), (cx - 32, cap)])
    g.polygon([(R, 0), (R - right_w, 0), (cx - 24, cap), (cx + 32, cap)])
    by = cap * 0.33
    t = by / cap
    xl = (L + left_w * 0.4) * (1 - t) + cx * t
    xr = (R - right_w * 0.4) * (1 - t) + cx * t
    g.rect(xl, by - h * 0.48, xr, by + h * 0.48)
    flare(L + left_w * 0.5, 0, sf * 0.85, sf * 1.20, top=False, sw=left_w)
    flare(R - right_w * 0.5, 0, sf * 1.20, sf * 0.85, top=False, sw=right_w)
    glyphs["A"] = g

    # B — poised upper bowl + broader lower bowl strictly inside [L, R]
    g = GlyphCanvas(s.advance)
    g.rect(L, 0, L + v, cap)
    split = cap * 0.525
    ux = cx + 16
    lx = cx + 26
    # Overlap horizontal bars +16 into arc start to eliminate hairline seam
    g.rect(L, cap - h, ux + 16, cap)
    g.rect(L, split - h * 0.5, lx + 10, split + h * 0.5)
    g.rect(L, 0, lx + 16, h)
    ucy = (split + cap) * 0.5
    ury = (cap - split) * 0.5 - h * 0.5
    urx = (R - 18) - ux - v * 0.5
    g.stroke_arc(ux, ucy, max(urx, 60), ury, -90, 90, v, h)
    lcy = split * 0.5
    lry = split * 0.5 - h * 0.5
    lrx = R - lx - v * 0.5
    g.stroke_arc(lx, lcy, max(lrx, 72), lry, -90, 90, v, h)
    flare(L + v * 0.5, cap, sf * 1.1, v * 0.5, top=True)
    flare(L + v * 0.5, 0, sf * 1.1, v * 0.5, top=False)
    glyphs["B"] = g

    # C — full-width humanist oval arc with smooth soft-capped terminals
    g = GlyphCanvas(s.advance)
    rx = (R - L) * 0.5
    ry = cap * 0.5 + ov
    g.stroke_arc(cx, cap * 0.5, rx - v * 0.5, ry - h * 0.5, 36, 324, v, h, start_cap="soft", end_cap="soft")
    g.center_x_in_cell()
    glyphs["C"] = g

    # D — crisp stem with engraved left serifs + sweeping full-height oval bowl
    g = GlyphCanvas(s.advance)
    g.rect(L, 0, L + v, cap)
    bx = cx - 8
    g.rect(L, cap - h, bx + 16, cap)
    g.rect(L, 0, bx + 16, h)
    g.stroke_arc(bx, cap * 0.5, R - bx - v * 0.5, cap * 0.5 - h * 0.5, -90, 90, v, h)
    flare(L + v * 0.5, cap, sf * 1.1, v * 0.5, top=True)
    flare(L + v * 0.5, 0, sf * 1.1, v * 0.5, top=False)
    glyphs["D"] = g

    # E — Viennese engraved arm flares + poised crossbar
    g = GlyphCanvas(s.advance)
    g.rect(L, 0, L + v, cap)
    g.rect(L, cap - h, R, cap)
    mid_end = R - 38
    g.rect(L, mid - h * 0.5, mid_end, mid + h * 0.5)
    g.rect(L, 0, R, h)
    flare(L + v * 0.5, cap, sf * 1.1, v * 0.5, top=True)
    flare(L + v * 0.5, 0, sf * 1.1, v * 0.5, top=False)
    g.arm_flare(R, cap, h, direction="down", side="right", width=52, drop=106)
    g.arm_flare(R, 0, h, direction="up", side="right", width=52, drop=106)
    glyphs["E"] = g

    # F — matching E with flared foot
    g = GlyphCanvas(s.advance)
    g.rect(L, 0, L + v, cap)
    g.rect(L, cap - h, R, cap)
    g.rect(L, mid - h * 0.5, R - 34, mid + h * 0.5)
    flare(L + v * 0.5, cap, sf * 1.1, v * 0.5, top=True)
    flare(L + v * 0.5, 0, sf * 1.1, sf * 1.45, top=False)
    g.arm_flare(R, cap, h, direction="down", side="right", width=52, drop=106)
    glyphs["F"] = g

    # G — smooth oval bowl + crisp flush crossbar
    g = GlyphCanvas(s.advance)
    rx = (R - L) * 0.5
    ry = cap * 0.5 + ov
    g.stroke_arc(cx, cap * 0.5, rx - v * 0.5, ry - h * 0.5, 38, 356, v, h, start_cap="soft", end_cap="butt")
    g.rect(cx + 4, cap * 0.44 - h, R - v * 0.25, cap * 0.44)
    glyphs["G"] = g

    # H — balanced twin stems with engraved flares
    g = GlyphCanvas(s.advance)
    g.rect(L, 0, L + v, cap)
    g.rect(R - v, 0, R, cap)
    g.rect(L, mid - h * 0.5, R, mid + h * 0.5)
    for x0 in (L + v * 0.5, R - v * 0.5):
        flare(x0, cap, sf * 1.05, sf * 1.05, top=True)
        flare(x0, 0, sf * 1.05, sf * 1.05, top=False)
    glyphs["H"] = g

    # I — full-bodied top/bottom engraved bars (W ~ 420)
    g = GlyphCanvas(s.advance)
    g.rect(cx - v * 0.5, 0, cx + v * 0.5, cap)
    flare(cx, cap, 210, 210, top=True)
    flare(cx, 0, 210, 210, top=False)
    glyphs["I"] = g

    # J — poised right stem curving smoothly to baseline left, centered cleanly
    g = GlyphCanvas(s.advance)
    jx = R - 52 - v * 0.5
    g.stroke_cubic_chain(
        [
            ((jx, cap), (jx, 480), (jx, 240), (jx, 155)),
            ((jx, 155), (jx, -ov + h * 0.4), (cx - 10, -ov + h * 0.4), (L + v * 0.55, 48)),
        ],
        v, h, start_cap="butt", end_cap="soft",
    )
    flare(jx, cap, 128, 92, top=True)
    g.center_x_in_cell()
    glyphs["J"] = g

    # K — crisp vertical stem + high-contrast diagonal arms
    g = GlyphCanvas(s.advance)
    g.rect(L, 0, L + v, cap)
    join_y = cap * 0.44
    g.diag_bar(L + v * 0.85, join_y - 32, R - h * 0.65, cap, h * 1.26)
    g.diag_bar(cx - 32, join_y + 38, R - v * 0.42, 0, v * 1.04)
    flare(L + v * 0.5, cap, sf * 1.05, sf * 1.05, top=True)
    flare(L + v * 0.5, 0, sf * 1.05, sf * 1.2, top=False)
    flare(R - v * 0.42, 0, sf * 0.85, sf * 0.95, top=False)
    glyphs["K"] = g

    # L — upright spine + bottom arm with Viennese upward flare
    g = GlyphCanvas(s.advance)
    g.rect(L + 14, 0, L + 14 + v, cap)
    g.rect(L + 14, 0, R, h)
    flare(L + 14 + v * 0.5, cap, sf * 1.1, sf * 1.2, top=True)
    flare(L + 14 + v * 0.5, 0, sf * 1.1, v * 0.5, top=False)
    g.arm_flare(R, 0, h, direction="up", side="right", width=54, drop=114)
    glyphs["L"] = g

    # M — engraved contrast: lighter left/right-up diagonals, bold right stem
    g = GlyphCanvas(s.advance)
    wL = 44.0 if not s.is_bold else 38.0
    wR = s.advance - wL
    sv = v * 0.90
    g.rect(wL, 0, wL + sv * 0.78, cap)
    g.rect(wR - sv, 0, wR, cap)
    g.diag_bar(wL + sv * 0.44, cap, cx, 185, sv * 0.92)
    g.diag_bar(wR - sv * 0.50, cap, cx, 185, sv * 0.72)
    flare(wL + sv * 0.39, cap, sf * 0.9, sv * 0.39, top=True, sw=sv * 0.78)
    flare(wR - sv * 0.5, cap, sv * 0.5, sf * 0.9, top=True, sw=sv)
    flare(wL + sv * 0.39, 0, sf * 0.9, sf * 1.05, top=False, sw=sv * 0.78)
    flare(wR - sv * 0.5, 0, sf * 1.05, sf * 0.9, top=False, sw=sv)
    glyphs["M"] = g

    # N — lighter upright stems + rich diagonal stroke
    g = GlyphCanvas(s.advance)
    ns = v * 0.86
    g.rect(L, 0, L + ns, cap)
    g.rect(R - ns, 0, R, cap)
    g.diag_bar(L + ns * 0.55, cap, R - ns * 0.55, 0, v * 1.02)
    flare(L + ns * 0.5, cap, sf * 0.95, ns * 0.5, top=True, sw=ns)
    flare(L + ns * 0.5, 0, sf * 0.95, sf * 1.15, top=False, sw=ns)
    flare(R - ns * 0.5, cap, sf * 1.15, sf * 0.95, top=True, sw=ns)
    glyphs["N"] = g

    # O — full-width humanist oval ring
    g = GlyphCanvas(s.advance)
    rx = (R - L) * 0.5
    ry = cap * 0.5 + ov
    g.ring(cx, cap * 0.5, rx, ry, v, h, k=k)
    glyphs["O"] = g

    # P — poised upper bowl strictly inside [L, R]
    g = GlyphCanvas(s.advance)
    g.rect(L, 0, L + v, cap)
    split = cap * 0.44
    bx = cx + 18
    g.rect(L, cap - h, bx + 16, cap)
    g.rect(L, split, bx + 16, split + h)
    bcy = (split + h * 0.5 + cap - h * 0.5) * 0.5
    bry = (cap - split - h) * 0.5
    g.stroke_arc(bx, bcy, max(R - bx - v * 0.5, 70), bry, -90, 90, v, h)
    flare(L + v * 0.5, cap, sf * 1.1, v * 0.5, top=True)
    flare(L + v * 0.5, 0, sf * 1.1, sf * 1.45, top=False)
    glyphs["P"] = g

    # Q — O with signature sweeping calligraphic hotel-plaque tail contained cleanly
    g = GlyphCanvas(s.advance)
    rx = (R - L) * 0.5
    ry = cap * 0.5 + ov
    g.ring(cx, cap * 0.5, rx, ry, v, h, k=k)
    g.stroke_cubic_chain(
        [((cx - 8, 92), (cx + 96, 62), (cx + 150, -48), (R - 20, -46))],
        v * 0.78, h * 0.94, start_cap="soft", end_cap="soft", taper_end=0.72,
    )
    glyphs["Q"] = g

    # R — poised bowl + graceful curved Viennese leg strictly inside [L, R]
    g = GlyphCanvas(s.advance)
    g.rect(L, 0, L + v, cap)
    split = cap * 0.45
    bx = cx + 16
    g.rect(L, cap - h, bx + 16, cap)
    g.rect(L, split, bx + 16, split + h)
    bcy = (split + h * 0.5 + cap - h * 0.5) * 0.5
    bry = (cap - split - h) * 0.5
    g.stroke_arc(bx, bcy, max(R - bx - v * 0.5, 70), bry, -90, 90, v, h)
    g.stroke_cubic_chain(
        [((cx + 18, split + h * 0.25), (R - 94, split * 0.55), (R - 72, 60), (R - 30, 14))],
        v * 0.95, h, start_cap="butt", end_cap="soft", taper_end=0.78,
    )
    flare(L + v * 0.5, cap, sf * 1.1, v * 0.5, top=True)
    flare(L + v * 0.5, 0, sf * 1.1, sf * 1.35, top=False)
    glyphs["R"] = g

    # S — spine inset by v*0.5 so outer contour lands cleanly on [L, R]!
    g = GlyphCanvas(s.advance)
    sl = L + v * 0.5
    sr = R - v * 0.5
    s_top = cap - 166 if not s.is_bold else cap - 188
    s_bot = 176.0 if not s.is_bold else 198.0
    yt_S = cap + ov - h * 0.46
    yb_S = -ov + h * 0.46
    g.stroke_cubic_chain(
        [
            ((sr - 14, cap - 98), (sr - 58, yt_S), (sl + 12, yt_S), (sl + 12, s_top)),
            ((sl + 12, s_top), (sl + 14, cap * 0.53), (sr - 8, cap * 0.55), (sr - 6, s_bot)),
            ((sr - 6, s_bot), (sr - 4, yb_S), (sl + 56, yb_S), (sl + 6, 98)),
        ],
        v * 0.96, h * 0.96, start_cap="soft", end_cap="soft",
    )
    glyphs["S"] = g

    # T — full-width crossbar with symmetric downward engraved arm flares + flared foot
    g = GlyphCanvas(s.advance)
    tL = L - 12
    tR = R + 12
    g.rect(cx - v * 0.5, 0, cx + v * 0.5, cap)
    g.rect(tL, cap - h, tR, cap)
    g.arm_flare(tL, cap, h, direction="down", side="left", width=54, drop=114)
    g.arm_flare(tR, cap, h, direction="down", side="right", width=54, drop=114)
    flare(cx, 0, 118, 118, top=False)
    glyphs["T"] = g

    # U — twin stems curving smoothly into round base
    g = GlyphCanvas(s.advance)
    x1 = L + v * 0.5
    x2 = R - v * 0.5
    g.stroke_cubic_chain(
        [
            ((x1, cap), (x1, 460), (x1, 300), (x1, 210)),
            ((x1, 210), (x1, -ov), (x2, -ov), (x2, 210)),
            ((x2, 210), (x2, 300), (x2, 460), (x2, cap)),
        ],
        v, h,
    )
    flare(x1, cap, sf * 1.05, sf * 1.05, top=True)
    flare(x2, cap, sf * 1.05, sf * 1.05, top=True)
    glyphs["U"] = g

    # V — balanced diagonals for uniform paragraph gray
    g = GlyphCanvas(s.advance)
    rw = v * 0.90
    g.polygon([(L, cap), (L + v * 1.02, cap), (cx + 28, 0), (cx - 28, 0)])
    g.polygon([(R, cap), (R - rw, cap), (cx - 14, 0), (cx + 28, 0)])
    flare(L + v * 0.51, cap, sf * 0.85, sf * 1.10, top=True)
    flare(R - rw * 0.5, cap, sf * 1.10, sf * 0.85, top=True, sw=rw)
    glyphs["V"] = g

    # W — clean four-stroke W with balanced rhythm
    g = GlyphCanvas(s.advance)
    wL = 34.0 if not s.is_bold else 28.0
    wR = s.advance - wL
    wv = v * 0.88
    wh = v * 0.82
    q1 = wL + (wR - wL) * 0.25
    q3 = wL + (wR - wL) * 0.75
    peak_y = cap * 0.74
    g.diag_bar(wL + wv * 0.5, cap, q1, 0, wv)
    g.diag_bar(q1, 0, cx, peak_y, wh)
    g.diag_bar(cx, peak_y, q3, 0, wv)
    g.diag_bar(q3, 0, wR - wh * 0.5, cap, wh)
    flare(wL + wv * 0.5, cap, sf * 0.78, sf * 0.78, top=True, sw=wv)
    flare(wR - wh * 0.5, cap, sf * 0.78, sf * 0.78, top=True, sw=wh)
    glyphs["W"] = g

    # X — balanced diagonals
    g = GlyphCanvas(s.advance)
    rw = v * 0.92
    g.diag_bar(L + v * 0.51, cap, R - v * 0.51, 0, v * 1.00)
    g.diag_bar(R - rw * 0.5, cap, L + rw * 0.5, 0, rw)
    flare(L + v * 0.51, cap, sf * 0.85, sf * 1.05, top=True)
    flare(R - v * 0.51, 0, sf * 1.05, sf * 0.85, top=False)
    flare(R - rw * 0.5, cap, sf * 1.05, sf * 0.85, top=True, sw=rw)
    flare(L + rw * 0.5, 0, sf * 0.85, sf * 1.05, top=False, sw=rw)
    glyphs["X"] = g

    # Y — balanced upper arms + flared lower stem
    g = GlyphCanvas(s.advance)
    rw = v * 0.92
    split_y = cap * 0.44
    g.rect(cx - v * 0.5, 0, cx + v * 0.5, split_y + 20)
    g.diag_bar(L + v * 0.51, cap, cx - 6, split_y, v * 0.98)
    g.diag_bar(R - rw * 0.5, cap, cx + 6, split_y, rw)
    flare(L + v * 0.51, cap, sf * 0.85, sf * 1.10, top=True)
    flare(R - rw * 0.5, cap, sf * 1.10, sf * 0.85, top=True, sw=rw)
    flare(cx, 0, 118, 118, top=False)
    glyphs["Y"] = g

    # Z — crisp horizontal bars with opposite Viennese arm flares + bold diagonal
    g = GlyphCanvas(s.advance)
    g.rect(L, cap - h, R, cap)
    g.rect(L, 0, R, h)
    g.diag_bar(R - v * 0.56, cap - h * 0.4, L + v * 0.56, h * 0.4, v * 1.04)
    g.arm_flare(L, cap, h, direction="down", side="left", width=52, drop=110)
    g.arm_flare(R, 0, h, direction="up", side="right", width=52, drop=110)
    glyphs["Z"] = g

    return glyphs
