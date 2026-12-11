"""Upright lowercase a-z in Viennese Engraved Semi-Serif style (v0.2.1).

Strictly optically balanced inside the 600-unit monospace cell:
- ZERO negative sidebearings or edge collisions (every glyph stays cleanly
  inside [34, 566], with standard letters centered at [50, 550]).
- Symmetric LSB/RSB across all letters so words flow effortlessly as unified
  shapes and real word spaces read cleanly without fake mid-word gaps.
"""

from __future__ import annotations

from budapest.drawing import GlyphCanvas
from budapest.metrics import StyleConfig


def build_lowercase(s: StyleConfig) -> dict[str, GlyphCanvas]:
    glyphs: dict[str, GlyphCanvas] = {}
    v = s.v_stem
    h = s.h_stem
    hv = v * 0.5
    xh = float(s.x_height)
    asc = float(s.asc_height)
    desc = float(s.desc_depth)
    ov = float(s.overshoot)
    L = s.lc_left     # 52 (Reg) / 46 (Bold)
    R = s.lc_right    # 548 (Reg) / 554 (Bold)
    cx = s.cx         # 300
    k = s.superellipse_k
    sh = s.serif_height
    tip_h = s.serif_tip_h
    dot_r = 60.0 if not s.is_bold else 72.0

    # Subtle screen-crisp Viennese wedge reach that NEVER overflows left boundary!
    wr = 24.0 if not s.is_bold else 22.0
    stem_L = L + 12.0  # Stems with left wedge sit at x=64, so wedge lands cleanly at x=40!

    def flare(xc: float, y: float, left_e: float, right_e: float, top: bool = False, sw: float | None = None) -> None:
        g.flared_serif(xc, y, v if sw is None else sw, left_e, right_e, top=top, tip_h=tip_h, flare_h=sh)

    def _right_bowl(g_: GlyphCanvas, x_stem_in: float, x_right: float, y0: float, y1: float) -> None:
        cy_b = (y0 + y1) * 0.5
        xr_c = x_right - hv * 0.96
        top_y = y1 + ov - h * 0.48
        bot_y = y0 - ov + h * 0.48
        g_.stroke_cubic_chain(
            [
                ((x_stem_in, y1 - 92), (x_stem_in + 62, top_y), (xr_c, top_y), (xr_c, cy_b)),
                ((xr_c, cy_b), (xr_c, bot_y), (x_stem_in + 62, bot_y), (x_stem_in, y0 + 92)),
            ],
            v * 0.96, h * 0.96, taper_start=0.80, taper_end=0.80, taper_span=0.14,
        )

    def _left_bowl(g_: GlyphCanvas, x_left: float, x_stem_in: float, y0: float, y1: float) -> None:
        cy_b = (y0 + y1) * 0.5
        xl_c = x_left + hv * 0.96
        top_y = y1 + ov - h * 0.48
        bot_y = y0 - ov + h * 0.48
        g_.stroke_cubic_chain(
            [
                ((x_stem_in, y1 - 92), (x_stem_in - 62, top_y), (xl_c, top_y), (xl_c, cy_b)),
                ((xl_c, cy_b), (xl_c, bot_y), (x_stem_in - 62, bot_y), (x_stem_in, y0 + 92)),
            ],
            v * 0.96, h * 0.96, taper_start=0.80, taper_end=0.80, taper_span=0.14,
        )

    # a — balanced two-story humanist 'a' strictly inside [L, R]
    g = GlyphCanvas(s.advance)
    stem_x = R - hv - 6
    g.rect(stem_x - hv, 0, stem_x + hv, xh - 172)
    g.stroke_cubic_chain(
        [((L + hv + 12, xh - 82), (L + hv + 58, xh + ov - h * 0.42), (stem_x, xh + ov - h * 0.42), (stem_x, xh - 172))],
        v, h, start_cap="soft", end_cap="butt",
    )
    bowl_top = xh * 0.56
    bowl_bot = -ov + h * 0.46
    g.stroke_cubic_chain(
        [
            ((stem_x - 2, bowl_top), (L + hv, bowl_top + 14), (L + hv, bowl_bot), (cx - 16, bowl_bot)),
            ((cx - 16, bowl_bot), (stem_x - 58, bowl_bot), (stem_x - 10, 62), (stem_x, 134)),
        ],
        v * 0.95, h * 0.96, taper_end=0.80, taper_span=0.16,
    )
    flare(stem_x, 0, hv, hv + 10, top=False)
    glyphs["a"] = g

    # b — clean ascender with contained wedge + smooth bowl
    g = GlyphCanvas(s.advance)
    g.rect(stem_L, 0, stem_L + v, asc)
    _right_bowl(g, stem_L + v * 0.55, R, 0, xh)
    g.wedge_top_left(stem_L, asc, wr)
    glyphs["b"] = g

    # c — balanced humanist open bowl, centered cleanly in cell!
    g = GlyphCanvas(s.advance)
    rx = (R - L) * 0.5
    ry = xh * 0.5 + ov
    g.stroke_arc(cx, xh * 0.5, rx - hv, ry - h * 0.5, 40, 320, v, h, start_cap="soft", end_cap="soft")
    g.center_x_in_cell()
    glyphs["c"] = g

    # d — smooth bowl + ascender with contained wedge & balanced foot
    g = GlyphCanvas(s.advance)
    d_right = R - 10.0
    stem_x = d_right - hv
    g.rect(d_right - v, 0, d_right, asc)
    _left_bowl(g, L, d_right - v * 0.55, 0, xh)
    g.wedge_top_left(d_right - v, asc, wr)
    flare(stem_x, 0, hv, hv + 14, top=False)
    glyphs["d"] = g

    # e — full-width humanist oval with crisp crossbar buried cleanly inside outer arc
    g = GlyphCanvas(s.advance)
    rx = (R - L) * 0.5
    ry = xh * 0.5 + ov
    ey = xh * 0.50
    g.stroke_arc(cx, xh * 0.5, rx - hv, ry - h * 0.5, -10, 328, v, h, start_cap="butt", end_cap="soft")
    g.rect(L + hv, ey - h * 0.5, R - hv * 0.85, ey + h * 0.5)
    glyphs["e"] = g

    # f — optically centered stem + broad crossbar & generous arch
    g = GlyphCanvas(s.advance)
    fx = cx - 22
    g.stroke_cubic_chain(
        [
            ((fx, 0), (fx, 280), (fx, 560), (fx, 682)),
            ((fx, 682), (fx, 782), (fx + 52, asc + 10), (R - 50, asc - 10)),
        ],
        v, h, start_cap="butt", end_cap="soft",
    )
    g.rect(L + 40, xh - h, R - 40, xh)
    flare(fx, 0, 140, 148, top=False)
    g.center_x_in_cell()
    glyphs["f"] = g

    # g — FULL-WIDTH open-counter Viennese two-story spectacle 'g' strictly inside [L, R]!
    g = GlyphCanvas(s.advance)
    u_rx = (R - L) * 0.40
    u_cx = cx - 18
    u_cy = 420.0
    u_ry = 150.0
    g.ring(u_cx, u_cy, u_rx, u_ry, v * 0.86, h * 0.86, k=0.575)
    # Crisp upper-right ear ending cleanly inside R (smooth curve, zero self-intersection)
    g.stroke_cubic_chain(
        [((u_cx + u_rx * 0.52, 526), (u_cx + u_rx * 0.84, xh - 4), (R - 64, xh - 2), (R - 36, xh - 8))],
        v * 0.72, h * 0.80, end_cap="soft",
    )
    # Clean left neck curving seamlessly into the top of the lower loop!
    g.stroke_cubic_chain(
        [((u_cx - u_rx * 0.62, 304), (L + 24, 245), (L + 28, 128), (cx - 10, 68))],
        v * 0.80, h * 0.86,
    )
    l_rx = (R - L) * 0.495
    l_ry = 150.0
    l_cy = -52.0
    g.ring(cx, l_cy, l_rx, l_ry, v * 0.86, h * 0.86, k=0.585)
    glyphs["g"] = g

    # g.ss03 — stylistic alternate: clean single-story open-hook 'g'
    g = GlyphCanvas(s.advance)
    stem_x = R - hv
    g.stroke_cubic_chain(
        [
            ((stem_x, xh), (stem_x, 340), (stem_x, 60), (stem_x, -68)),
            ((stem_x, -68), (stem_x, desc), (cx + 15, desc - 8), (L + hv, desc + 36)),
        ],
        v, h, start_cap="butt", end_cap="soft",
    )
    _left_bowl(g, L, R - v * 0.55, 24, xh)
    glyphs["g.ss03"] = g

    # h — full-width ascender + arch + balanced feet inside [42, 558]
    g = GlyphCanvas(s.advance)
    x1 = stem_L + hv
    x2 = R - 10 - hv
    g.rect(stem_L, 0, stem_L + v, asc)
    g.stroke_cubic_chain(
        [
            ((x1, xh - 148), (x1 + 20, xh + ov - h * 0.3), (x2 - 12, xh + ov - h * 0.3), (x2, xh - 148)),
            ((x2, xh - 148), (x2, 220), (x2, 100), (x2, 0)),
        ],
        v, h,
    )
    g.wedge_top_left(stem_L, asc, wr)
    flare(x1, 0, hv + 16, hv + 16, top=False)
    flare(x2, 0, hv + 16, hv + 16, top=False)
    glyphs["h"] = g

    # i — full-bodied monospace 'i' (W ~ 424, harmonized with n/o/e/r!)
    g = GlyphCanvas(s.advance)
    ix = cx + 18
    g.rect(ix - hv, 0, ix + hv, xh)
    g.dot_oval(ix - 6, 718, r=dot_r)
    g.wedge_top_left(ix - hv, xh, 176, drop=78)
    flare(ix, 0, 214, 206, top=False)
    g.center_x_in_cell()
    glyphs["i"] = g

    # j — full-bodied monospace 'j' (W ~ 408, matching i/l/t!)
    g = GlyphCanvas(s.advance)
    jx = cx + 82
    g.stroke_cubic_chain(
        [
            ((jx, xh), (jx, 260), (jx, 40), (jx, -76)),
            ((jx, -76), (jx, desc), (cx - 12, desc - 8), (L + 42, desc + 32)),
        ],
        v, h, start_cap="butt", end_cap="soft",
    )
    g.dot_oval(jx - 6, 718, r=dot_r)
    g.wedge_top_left(jx - hv, xh, 196, drop=78)
    g.center_x_in_cell()
    glyphs["j"] = g

    # k — tall ascender + balanced diagonals
    g = GlyphCanvas(s.advance)
    g.rect(stem_L, 0, stem_L + v, asc)
    join_y = xh * 0.44
    g.diag_bar(stem_L + v * 0.82, join_y - 24, R - 10 - hv, xh, v * 0.92)
    g.diag_bar(cx - 24, join_y + 32, R - 10 - hv, 0, v * 0.98)
    g.wedge_top_left(stem_L, asc, wr)
    flare(stem_L + hv, 0, hv + 16, hv + 18, top=False)
    flare(R - 10 - hv, 0, hv + 12, hv + 14, top=False)
    glyphs["k"] = g

    # l — full-bodied monospace 'l' (W ~ 430, harmonized with i/t/f/r!)
    g = GlyphCanvas(s.advance)
    lx = cx + 6
    g.rect(lx - hv, 0, lx + hv, asc)
    g.wedge_top_left(lx - hv, asc, 176, drop=80)
    flare(lx, 0, 206, 222, top=False)
    g.center_x_in_cell()
    glyphs["l"] = g

    # m — crisp three-legged 'm' contained cleanly inside [46, 554]
    g = GlyphCanvas(s.advance)
    wL = 54.0 if not s.is_bold else 44.0
    wR = s.advance - wL
    sv = v * 0.80
    sh_m = h * 0.90
    x1 = wL + sv * 0.5
    x2 = cx
    x3 = wR - sv * 0.5
    g.rect(wL, 0, wL + sv, xh)
    for xa, xb in ((x1, x2), (x2, x3)):
        g.stroke_cubic_chain(
            [
                ((xa, xh - 146), (xa + 12, xh + ov - sh_m * 0.3), (xb - 12, xh + ov - sh_m * 0.3), (xb, xh - 146)),
                ((xb, xh - 146), (xb, 220), (xb, 100), (xb, 0)),
            ],
            sv, sh_m,
        )
    g.wedge_top_left(wL, xh, 12)
    for xx in (x1, x2, x3):
        flare(xx, 0, sv * 0.5 + 8, sv * 0.5 + 8, top=False, sw=sv)
    glyphs["m"] = g

    # n — full-width arch cleanly inside [42, 558]
    g = GlyphCanvas(s.advance)
    x1 = stem_L + hv
    x2 = R - 10 - hv
    g.rect(stem_L, 0, stem_L + v, xh)
    g.stroke_cubic_chain(
        [
            ((x1, xh - 148), (x1 + 20, xh + ov - h * 0.3), (x2 - 12, xh + ov - h * 0.3), (x2, xh - 148)),
            ((x2, xh - 148), (x2, 220), (x2, 100), (x2, 0)),
        ],
        v, h,
    )
    g.wedge_top_left(stem_L, xh, wr)
    flare(x1, 0, hv + 16, hv + 16, top=False)
    flare(x2, 0, hv + 16, hv + 16, top=False)
    glyphs["n"] = g

    # o — full-width humanist oval [L, R]
    g = GlyphCanvas(s.advance)
    rx = (R - L) * 0.5
    ry = xh * 0.5 + ov
    g.ring(cx, xh * 0.5, rx, ry, v, h, k=k)
    glyphs["o"] = g

    # p — descender + smooth bowl inside [42, 548]
    g = GlyphCanvas(s.advance)
    stem_x = stem_L + hv
    g.rect(stem_L, desc, stem_L + v, xh)
    _right_bowl(g, stem_L + v * 0.55, R, 0, xh)
    g.wedge_top_left(stem_L, xh, wr)
    flare(stem_x, desc, hv + 16, hv + 36, top=False)
    glyphs["p"] = g

    # q — smooth bowl + descender inside [52, 556]
    g = GlyphCanvas(s.advance)
    q_right = R - 10.0
    stem_x = q_right - hv
    g.rect(q_right - v, desc, q_right, xh)
    _left_bowl(g, L, q_right - v * 0.55, 0, xh)
    flare(stem_x, desc, hv + 36, hv + 16, top=False)
    glyphs["q"] = g

    # r — compact, poised European proportion (W ~ 424, matching i/l/t/f!)
    g = GlyphCanvas(s.advance)
    rx_s = L + 92 + hv
    g.rect(rx_s - hv, 0, rx_s + hv, xh)
    g.stroke_cubic_chain(
        [((rx_s, xh - 165), (rx_s + 36, xh + ov - h * 0.36), (R - 104, xh + ov - h * 0.36), (R - 72, xh - 42))],
        v, h, start_cap="butt", end_cap="soft", taper_start=0.80, taper_span=0.18,
    )
    g.wedge_top_left(rx_s - hv, xh, 64, drop=76)
    flare(rx_s, 0, 96, 134, top=False)
    g.center_x_in_cell()
    glyphs["r"] = g

    # s — spine inset by hv so outer contour lands EXACTLY on [L, R]!
    g = GlyphCanvas(s.advance)
    sl = L + hv
    sr = R - hv
    s_top = xh - 134 if not s.is_bold else xh - 154
    s_bot = 142.0 if not s.is_bold else 160.0
    s_k1 = 0.51 if not s.is_bold else 0.47
    s_k2 = 0.55 if not s.is_bold else 0.59
    yt_s = xh + ov - h * 0.46
    yb_s = -ov + h * 0.46
    g.stroke_cubic_chain(
        [
            ((sr - 10, xh - 76), (sr - 50, yt_s), (sl + 10, yt_s), (sl + 10, s_top)),
            ((sl + 10, s_top), (sl + 12, xh * s_k1), (sr - 6, xh * s_k2), (sr - 4, s_bot)),
            ((sr - 4, s_bot), (sr - 2, yb_s), (sl + 46, yb_s), (sl + 2, 74)),
        ],
        v * 0.96, h * 0.96, start_cap="soft", end_cap="soft",
    )
    glyphs["s"] = g

    # t — optically centered stem + broad crossbar & hook inside [64, 536]
    g = GlyphCanvas(s.advance)
    tx = cx - 34
    g.stroke_cubic_chain(
        [
            ((tx, 720), (tx, 480), (tx, 220), (tx, 124)),
            ((tx, 124), (tx, 10), (tx + 54, -ov + h * 0.35), (R - 54, 20)),
        ],
        v, h, start_cap="butt", end_cap="soft",
    )
    g.rect(L + 38, xh - h, R - 38, xh)
    g.center_x_in_cell()
    glyphs["t"] = g

    # u — full-width twin stems with contained wedges inside [42, 558]
    g = GlyphCanvas(s.advance)
    x1 = stem_L + hv
    x2 = R - 10 - hv
    g.rect(R - 10 - v, 0, R - 10, xh)
    u_spring = 154.0 if not s.is_bold else 168.0
    g.stroke_cubic_chain(
        [
            ((x1, xh), (x1, 340), (x1, 220), (x1, u_spring)),
            ((x1, u_spring), (x1 + 18, -ov + h * 0.38), (x2 - 22, -ov + h * 0.38), (x2, u_spring)),
        ],
        v, h, taper_end=0.80, taper_span=0.16,
    )
    g.wedge_top_left(stem_L, xh, wr)
    g.wedge_top_left(R - 10 - v, xh, wr)
    flare(x2, 0, hv, hv + 16, top=False)
    glyphs["u"] = g

    # v — uniform-density diagonals strictly inside [L, R]
    g = GlyphCanvas(s.advance)
    rw = v * 0.90
    g.polygon([(L, xh), (L + v * 1.02, xh), (cx + 28, 0), (cx - 28, 0)])
    g.polygon([(R, xh), (R - rw, xh), (cx - 14, 0), (cx + 28, 0)])
    flare(L + v * 0.51, xh, hv, hv + 12, top=True)
    flare(R - rw * 0.5, xh, rw * 0.5 + 12, rw * 0.5, top=True, sw=rw)
    glyphs["v"] = g

    # w — balanced four-stroke 'w' inside [38, 562]
    g = GlyphCanvas(s.advance)
    wL = 42.0 if not s.is_bold else 34.0
    wR = s.advance - wL
    wv = v * 0.86
    wh = v * 0.80
    q1 = wL + (wR - wL) * 0.25
    q3 = wL + (wR - wL) * 0.75
    peak_y = xh * 0.76
    g.diag_bar(wL + wv * 0.5, xh, q1, 0, wv)
    g.diag_bar(q1, 0, cx, peak_y, wh)
    g.diag_bar(cx, peak_y, q3, 0, wv)
    g.diag_bar(q3, 0, wR - wh * 0.5, xh, wh)
    flare(wL + wv * 0.5, xh, wv * 0.5 + 4, wv * 0.5 + 8, top=True, sw=wv)
    flare(wR - wh * 0.5, xh, wh * 0.5 + 8, wh * 0.5 + 4, top=True, sw=wh)
    glyphs["w"] = g

    # x — uniform-density crossing diagonals strictly inside [L, R]
    g = GlyphCanvas(s.advance)
    rw = v * 0.90
    g.diag_bar(L + hv, xh, R - hv, 0, v * 0.98)
    g.diag_bar(R - rw * 0.5, xh, L + rw * 0.5, 0, rw)
    flare(L + hv, xh, hv, hv + 12, top=True)
    flare(R - hv, 0, hv + 12, hv, top=False)
    flare(R - rw * 0.5, xh, rw * 0.5 + 12, rw * 0.5, top=True, sw=rw)
    flare(L + rw * 0.5, 0, rw * 0.5, rw * 0.5 + 12, top=False, sw=rw)
    glyphs["x"] = g

    # y — balanced arms curving cleanly into descender inside [L, R]
    g = GlyphCanvas(s.advance)
    rw = v * 0.90
    g.diag_bar(L + hv, xh, cx - 6, 22, v * 0.96)
    g.stroke_cubic_chain(
        [
            ((R - rw * 0.5, xh), (cx + 72, 260), (cx - 10, 20), (cx - 72, -135)),
            ((cx - 72, -135), (cx - 104, desc), (L + 72, desc - 6), (L + 42, desc + 16)),
        ],
        rw, h * 0.96, start_cap="butt", end_cap="soft",
    )
    flare(L + hv, xh, hv, hv + 12, top=True)
    flare(R - rw * 0.5, xh, rw * 0.5 + 12, rw * 0.5, top=True, sw=rw)
    glyphs["y"] = g

    # z — crisp horizontal bars with subtle engraved arm flares
    g = GlyphCanvas(s.advance)
    g.rect(L, xh - h, R, xh)
    g.rect(L, 0, R, h)
    g.diag_bar(R - v * 0.52, xh - h * 0.4, L + v * 0.52, h * 0.4, v * 0.98)
    g.arm_flare(L, xh, h, direction="down", side="left", width=48, drop=96)
    g.arm_flare(R, 0, h, direction="up", side="right", width=48, drop=96)
    glyphs["z"] = g

    return glyphs
