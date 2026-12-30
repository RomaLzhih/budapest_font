"""Box Drawing (U+2500-257F), Block Elements (U+2580-259F), and Powerline glyphs.

All strokes span exact cell boundaries x in [0, advance] and y in [descender, ascender]
so terminal TUI borders, progress bars, and statuslines tile. All members but Budapest let
them reach a little past the cell (BLEED), which closes the gaps some renderers leave.
"""

from __future__ import annotations

from grandmono.drawing import GlyphCanvas, _transform_contour
from grandmono.metrics import StyleConfig

BLEED = 20.0  # design units

# Direction codes: 0=none, 1=light, 2=heavy, 3=double
# Standard Unicode Box Drawing table (up, right, down, left)
_BOX_LINES: dict[int, tuple[int, int, int, int]] = {
    0x2500: (0, 1, 0, 1),  # ─
    0x2501: (0, 2, 0, 2),  # ━
    0x2502: (1, 0, 1, 0),  # │
    0x2503: (2, 0, 2, 0),  # ┃
    0x250C: (0, 1, 1, 0),  # ┌
    0x250D: (0, 2, 1, 0),  # ┍
    0x250E: (0, 1, 2, 0),  # ┎
    0x250F: (0, 2, 2, 0),  # ┏
    0x2510: (0, 0, 1, 1),  # ┐
    0x2511: (0, 0, 1, 2),  # ┑
    0x2512: (0, 0, 2, 1),  # ┒
    0x2513: (0, 0, 2, 2),  # ┓
    0x2514: (1, 1, 0, 0),  # └
    0x2515: (1, 2, 0, 0),  # ┕
    0x2516: (2, 1, 0, 0),  # ┖
    0x2517: (2, 2, 0, 0),  # ┗
    0x2518: (1, 0, 0, 1),  # ┘
    0x2519: (1, 0, 0, 2),  # ┙
    0x251A: (2, 0, 0, 1),  # ┚
    0x251B: (2, 0, 0, 2),  # ┛
    0x251C: (1, 1, 1, 0),  # ├
    0x251D: (1, 2, 1, 0),  # ┝
    0x251E: (2, 1, 1, 0),  # ┞
    0x251F: (1, 1, 2, 0),  # ┟
    0x2520: (2, 1, 2, 0),  # ┠
    0x2521: (2, 2, 1, 0),  # ┡
    0x2522: (1, 2, 2, 0),  # ┢
    0x2523: (2, 2, 2, 0),  # ┣
    0x2524: (1, 0, 1, 1),  # ┤
    0x2525: (1, 0, 1, 2),  # ┥
    0x2526: (2, 0, 1, 1),  # ┦
    0x2527: (1, 0, 2, 1),  # ┧
    0x2528: (2, 0, 2, 1),  # ┨
    0x2529: (2, 0, 1, 2),  # ┩
    0x252A: (1, 0, 2, 2),  # ┪
    0x252B: (2, 0, 2, 2),  # ┫
    0x252C: (0, 1, 1, 1),  # ┬
    0x252D: (0, 1, 1, 2),  # ┭
    0x252E: (0, 2, 1, 1),  # ┮
    0x252F: (0, 2, 1, 2),  # ┯
    0x2530: (0, 1, 2, 1),  # ┰
    0x2531: (0, 1, 2, 2),  # ┱
    0x2532: (0, 2, 2, 1),  # ┲
    0x2533: (0, 2, 2, 2),  # ┳
    0x2534: (1, 1, 0, 1),  # ┴
    0x2535: (1, 1, 0, 2),  # ┵
    0x2536: (1, 2, 0, 1),  # ┶
    0x2537: (1, 2, 0, 2),  # ┷
    0x2538: (2, 1, 0, 1),  # ┸
    0x2539: (2, 1, 0, 2),  # ┹
    0x253A: (2, 2, 0, 1),  # ┺
    0x253B: (2, 2, 0, 2),  # ┻
    0x253C: (1, 1, 1, 1),  # ┼
    0x253D: (1, 1, 1, 2),  # ┽
    0x253E: (1, 2, 1, 1),  # ┾
    0x253F: (1, 2, 1, 2),  # ┿
    0x2540: (2, 1, 1, 1),  # ╀
    0x2541: (1, 1, 2, 1),  # ╁
    0x2542: (2, 1, 2, 1),  # ╂
    0x2543: (2, 1, 1, 2),  # ╃
    0x2544: (2, 2, 1, 1),  # ╄
    0x2545: (1, 1, 2, 2),  # ╅
    0x2546: (1, 2, 2, 1),  # ╆
    0x2547: (2, 2, 1, 2),  # ╇
    0x2548: (1, 2, 2, 2),  # ╈
    0x2549: (2, 1, 2, 2),  # ╉
    0x254A: (2, 2, 2, 1),  # ╊
    0x254B: (2, 2, 2, 2),  # ╋
    # Double lines
    0x2550: (0, 3, 0, 3),  # ═
    0x2551: (3, 0, 3, 0),  # ║
    0x2552: (0, 3, 1, 0),  # ╒
    0x2553: (0, 1, 3, 0),  # ╓
    0x2554: (0, 3, 3, 0),  # ╔
    0x2555: (0, 0, 1, 3),  # ╕
    0x2556: (0, 0, 3, 1),  # ╖
    0x2557: (0, 0, 3, 3),  # ╗
    0x2558: (1, 3, 0, 0),  # ╘
    0x2559: (3, 1, 0, 0),  # ╙
    0x255A: (3, 3, 0, 0),  # ╚
    0x255B: (1, 0, 0, 3),  # ╛
    0x255C: (3, 0, 0, 1),  # ╜
    0x255D: (3, 0, 0, 3),  # ╝
    0x255E: (1, 3, 1, 0),  # ╞
    0x255F: (3, 1, 3, 0),  # ╟
    0x2560: (3, 3, 3, 0),  # ╠
    0x2561: (1, 0, 1, 3),  # ╡
    0x2562: (3, 0, 3, 1),  # ╢
    0x2563: (3, 0, 3, 3),  # ╣
    0x2564: (0, 3, 1, 3),  # ╤
    0x2565: (0, 1, 3, 1),  # ╥
    0x2566: (0, 3, 3, 3),  # ╦
    0x2567: (1, 3, 0, 3),  # ╧
    0x2568: (3, 1, 0, 1),  # ╨
    0x2569: (3, 3, 0, 3),  # ╩
    0x256A: (1, 3, 1, 3),  # ╪
    0x256B: (3, 1, 3, 1),  # ╫
    0x256C: (3, 3, 3, 3),  # ╬
    # Half lines
    0x2574: (0, 0, 0, 1),  # ╴
    0x2575: (1, 0, 0, 0),  # ╵
    0x2576: (0, 1, 0, 0),  # ╶
    0x2577: (0, 0, 1, 0),  # ╷
    0x2578: (0, 0, 0, 2),  # ╸
    0x2579: (2, 0, 0, 0),  # ╹
    0x257A: (0, 2, 0, 0),  # ╺
    0x257B: (0, 0, 2, 0),  # ╻
    0x257C: (0, 2, 0, 1),  # ╼
    0x257D: (1, 0, 2, 0),  # ╽
    0x257E: (0, 1, 0, 2),  # ╾
    0x257F: (2, 0, 1, 0),  # ╿
}


def _bleed(g: GlyphCanvas, s: StyleConfig, by: float) -> None:
    """Move every point that lies on an edge of the cell outwards.

    Neighbouring cells then overlap a little, so renderers that round cell
    positions leave no hairline gap between box-drawing glyphs.
    """
    w, y0, y1 = float(s.advance), float(s.descender), float(s.ascender)

    def out(v: float, low: float, high: float) -> float:
        return low - by if abs(v - low) < 1e-6 else high + by if abs(v - high) < 1e-6 else v

    g.contours = [_transform_contour(c, lambda p: (out(p[0], 0.0, w), out(p[1], y0, y1))) for c in g.contours]


def build_box_drawing_and_powerline(s: StyleConfig, bleed: float = 0.0) -> tuple[dict[str, GlyphCanvas], dict[int, str]]:
    """bleed: how far the box-drawing and block glyphs (U+2500-259F) reach past their cell."""
    glyphs: dict[str, GlyphCanvas] = {}
    cmap: dict[int, str] = {}

    W = float(s.advance)
    Y0 = float(s.descender)
    Y1 = float(s.ascender)
    H = Y1 - Y0
    cx = W * 0.5
    cy = (Y0 + Y1) * 0.5  # 320.0

    lw = s.hairline       # Light line width (~56)
    hw = s.box_heavy      # Heavy line width (~112)
    dw = lw * 0.78        # Individual rail width for double lines
    d_off = 76.0          # Center-to-rail offset for double lines

    def _draw_box_glyph(up: int, right: int, down: int, left: int) -> GlyphCanvas:
        g = GlyphCanvas(s.advance)
        # Center overlap extent so corners join crisply with zero notches
        v_hw = max(
            hw * 0.5 if 2 in (up, down) else (lw * 0.5 if 1 in (up, down) else 0.0),
            d_off + dw * 0.5 if 3 in (up, down) else 0.0,
        )
        h_hw = max(
            hw * 0.5 if 2 in (left, right) else (lw * 0.5 if 1 in (left, right) else 0.0),
            d_off + dw * 0.5 if 3 in (left, right) else 0.0,
        )

        # Up / Down
        for is_up, dir_val in ((True, up), (False, down)):
            if dir_val == 1:
                y0 = cy - h_hw if is_up else Y0
                y1 = Y1 if is_up else cy + h_hw
                g.rect(cx - lw * 0.5, y0, cx + lw * 0.5, y1)
            elif dir_val == 2:
                y0 = cy - h_hw if is_up else Y0
                y1 = Y1 if is_up else cy + h_hw
                g.rect(cx - hw * 0.5, y0, cx + hw * 0.5, y1)
            elif dir_val == 3:
                for sx in (-d_off, d_off):
                    if is_up:
                        if left == 0 and right == 0:
                            ext_lo = 0.0
                        elif (sx < 0 and left == 3) or (sx > 0 and right == 3):
                            ext_lo = -d_off
                        else:
                            ext_lo = d_off if (left == 3 or right == 3) else 0.0
                        g.rect(cx + sx - dw * 0.5, cy - ext_lo - dw * 0.5, cx + sx + dw * 0.5, Y1)
                    else:  # down
                        if left == 0 and right == 0:
                            ext_hi = 0.0
                        elif (sx < 0 and left == 3) or (sx > 0 and right == 3):
                            ext_hi = -d_off
                        else:
                            ext_hi = d_off if (left == 3 or right == 3) else 0.0
                        g.rect(cx + sx - dw * 0.5, Y0, cx + sx + dw * 0.5, cy + ext_hi + dw * 0.5)

        # Left / Right
        for is_right, dir_val in ((False, left), (True, right)):
            if dir_val == 1:
                x0 = (cx - v_hw) if is_right else 0.0
                x1 = W if is_right else (cx + v_hw)
                g.rect(x0, cy - lw * 0.5, x1, cy + lw * 0.5)
            elif dir_val == 2:
                x0 = (cx - v_hw) if is_right else 0.0
                x1 = W if is_right else (cx + v_hw)
                g.rect(x0, cy - hw * 0.5, x1, cy + hw * 0.5)
            elif dir_val == 3:
                for sy in (-d_off, d_off):
                    if up == 0 and down == 0:
                        ext = 0.0
                    elif (sy > 0 and up == 3) or (sy < 0 and down == 3):
                        ext = -d_off
                    else:
                        ext = d_off if (up == 3 or down == 3) else 0.0
                    if is_right:
                        g.rect(cx - ext - dw * 0.5, cy + sy - dw * 0.5, W, cy + sy + dw * 0.5)
                    else:
                        g.rect(0.0, cy + sy - dw * 0.5, cx + ext + dw * 0.5, cy + sy + dw * 0.5)
        return g

    for cp, dirs in _BOX_LINES.items():
        name = f"uni{cp:04X}"
        glyphs[name] = _draw_box_glyph(*dirs)
        cmap[cp] = name

    # Dashed lines (U+2504..250B, U+254C..254F)
    dashed_specs = [
        (0x2504, True, 3, lw), (0x2505, True, 3, hw),
        (0x2506, False, 3, lw), (0x2507, False, 3, hw),
        (0x2508, True, 4, lw), (0x2509, True, 4, hw),
        (0x250A, False, 4, lw), (0x250B, False, 4, hw),
        (0x254C, True, 2, lw), (0x254D, True, 2, hw),
        (0x254E, False, 2, lw), (0x254F, False, 2, hw),
    ]
    for cp, is_h, n, thick in dashed_specs:
        g = GlyphCanvas(s.advance)
        if is_h:
            seg = W / n
            for i in range(n):
                g.rect(i * seg + seg * 0.14, cy - thick * 0.5, (i + 1) * seg - seg * 0.14, cy + thick * 0.5)
        else:
            seg = H / n
            for i in range(n):
                g.rect(cx - thick * 0.5, Y0 + i * seg + seg * 0.14, cx + thick * 0.5, Y0 + (i + 1) * seg - seg * 0.14)
        name = f"uni{cp:04X}"
        glyphs[name] = g
        cmap[cp] = name

    # Rounded box corners ╭ ╮ ╯ ╰ (U+256D..2570)
    r_arc = 220.0
    rounded = [
        (0x256D, cx + r_arc, cy - r_arc, 90, 180, (cx + r_arc, cy, W, cy), (cx, Y0, cx, cy - r_arc)),
        (0x256E, cx - r_arc, cy - r_arc, 0, 90, (0, cy, cx - r_arc, cy), (cx, Y0, cx, cy - r_arc)),
        (0x256F, cx - r_arc, cy + r_arc, 270, 360, (0, cy, cx - r_arc, cy), (cx, cy + r_arc, cx, Y1)),
        (0x2570, cx + r_arc, cy + r_arc, 180, 270, (cx + r_arc, cy, W, cy), (cx, cy + r_arc, cx, Y1)),
    ]
    for cp, acx, acy, a0, a1, hseg, vseg in rounded:
        g = GlyphCanvas(s.advance)
        g.stroke_arc(acx, acy, r_arc, r_arc, a0, a1, lw, lw, start_cap="butt", end_cap="butt")
        g.rect(hseg[0], hseg[1] - lw * 0.5, hseg[2], hseg[3] + lw * 0.5)
        g.rect(vseg[0] - lw * 0.5, vseg[1], vseg[2] + lw * 0.5, vseg[3])
        name = f"uni{cp:04X}"
        glyphs[name] = g
        cmap[cp] = name

    # Box diagonals ╱ ╲ ╳ (U+2571..2573)
    for cp, d1, d2 in ((0x2571, True, False), (0x2572, False, True), (0x2573, True, True)):
        g = GlyphCanvas(s.advance)
        if d1:
            g.diag_bar(0, Y0, W, Y1, lw * 1.15)
        if d2:
            g.diag_bar(0, Y1, W, Y0, lw * 1.15)
        name = f"uni{cp:04X}"
        glyphs[name] = g
        cmap[cp] = name

    # ---------------- Block Elements (U+2580..259F) ----------------
    # U+2580 Upper half
    g = GlyphCanvas(s.advance)
    g.rect(0, cy, W, Y1)
    glyphs["uni2580"] = g
    cmap[0x2580] = "uni2580"

    # U+2581..2588 Lower 1/8 .. 8/8
    for i in range(1, 9):
        cp = 0x2580 + i
        g = GlyphCanvas(s.advance)
        g.rect(0, Y0, W, Y0 + H * (i / 8.0))
        name = f"uni{cp:04X}"
        glyphs[name] = g
        cmap[cp] = name

    # U+2589..258F Left 7/8 .. 1/8
    for i in range(1, 8):
        cp = 0x2588 + i
        frac = (8 - i) / 8.0
        g = GlyphCanvas(s.advance)
        g.rect(0, Y0, W * frac, Y1)
        name = f"uni{cp:04X}"
        glyphs[name] = g
        cmap[cp] = name

    # U+2590 Right half
    g = GlyphCanvas(s.advance)
    g.rect(cx, Y0, W, Y1)
    glyphs["uni2590"] = g
    cmap[0x2590] = "uni2590"

    # Shades ░ ▒ ▓ (U+2591..2593) — crisp halftone dot/grid patterns
    for cp, cols, rows, fill_ratio in (
        (0x2591, 4, 8, 0.42),
        (0x2592, 4, 8, 0.62),
        (0x2593, 4, 8, 0.80),
    ):
        g = GlyphCanvas(s.advance)
        cw = W / cols
        rh = H / rows
        for r in range(rows):
            for c in range(cols):
                if cp == 0x2591 and (r + c) % 2 == 1:
                    continue
                px = c * cw + cw * (1 - fill_ratio) * 0.5
                py = Y0 + r * rh + rh * (1 - fill_ratio) * 0.5
                g.rect(px, py, px + cw * fill_ratio, py + rh * fill_ratio)
        name = f"uni{cp:04X}"
        glyphs[name] = g
        cmap[cp] = name

    # U+2594 Upper 1/8, U+2595 Right 1/8
    g = GlyphCanvas(s.advance)
    g.rect(0, Y1 - H / 8.0, W, Y1)
    glyphs["uni2594"] = g
    cmap[0x2594] = "uni2594"

    g = GlyphCanvas(s.advance)
    g.rect(W * 7.0 / 8.0, Y0, W, Y1)
    glyphs["uni2595"] = g
    cmap[0x2595] = "uni2595"

    # Quadrants U+2596..259F (bitmask: 1=UL, 2=UR, 4=LL, 8=LR)
    quads = {
        0x2596: 4, 0x2597: 8, 0x2598: 1, 0x2599: 1 | 4 | 8,
        0x259A: 1 | 8, 0x259B: 1 | 2 | 4, 0x259C: 1 | 2 | 8,
        0x259D: 2, 0x259E: 2 | 4, 0x259F: 2 | 4 | 8,
    }
    for cp, mask in quads.items():
        g = GlyphCanvas(s.advance)
        if mask & 1:
            g.rect(0, cy, cx, Y1)
        if mask & 2:
            g.rect(cx, cy, W, Y1)
        if mask & 4:
            g.rect(0, Y0, cx, cy)
        if mask & 8:
            g.rect(cx, Y0, W, cy)
        name = f"uni{cp:04X}"
        glyphs[name] = g
        cmap[cp] = name

    # ---------------- Powerline Glyphs (U+E0A0..E0B7) ----------------

    # U+E0A0 Git branch icon
    g = GlyphCanvas(s.advance)
    bw = 56.0
    k = W / 600.0  # the symbols U+E0A0..E0A2 are drawn for a 600 cell
    x0, x1 = 145 * k, 445 * k
    g.rect(x0 - bw * 0.5, 110, x0 + bw * 0.5, 620)
    g.ring(x0, 630, 80, 80, bw * 0.85, bw * 0.85)
    g.ring(x0, 95, 80, 80, bw * 0.85, bw * 0.85)
    g.ring(x1, 510, 80, 80, bw * 0.85, bw * 0.85)
    g.stroke_cubic_chain(
        [((x1, 435), (x1, 250), (x0, 320), (x0, 175))],
        bw, bw,
    )
    glyphs["uniE0A0"] = g
    cmap[0xE0A0] = "uniE0A0"

    # U+E0A1 LN (Line number)
    g = GlyphCanvas(s.advance)
    g.rect(70 * k, 120, 70 * k + 55, 620)
    g.rect(70 * k, 120, 265 * k, 175)
    g.rect(320 * k, 120, 320 * k + 55, 620)
    g.rect(550 * k - 55, 120, 550 * k, 620)
    g.diag_bar(320 * k + 32, 620, 550 * k - 32, 120, 56)
    glyphs["uniE0A1"] = g
    cmap[0xE0A1] = "uniE0A1"

    # U+E0A2 Padlock
    g = GlyphCanvas(s.advance)
    g.round_rect(105 * k, 40, 495 * k, 390, 40)
    g.stroke_arc(cx, 390, 125 * k, 190, 0, 180, 56, 56)
    g.oval(cx, 225, 42, 42, hole=True)
    glyphs["uniE0A2"] = g
    cmap[0xE0A2] = "uniE0A2"

    # U+E0B0 Solid right triangle 
    g = GlyphCanvas(s.advance)
    g.polygon([(0, Y0), (W, cy), (0, Y1)])
    glyphs["uniE0B0"] = g
    cmap[0xE0B0] = "uniE0B0"

    # U+E0B1 Thin right chevron 
    g = GlyphCanvas(s.advance)
    g.capsule((18, Y1), (W - 24, cy), lw, cap="butt")
    g.capsule((18, Y0), (W - 24, cy), lw, cap="butt")
    glyphs["uniE0B1"] = g
    cmap[0xE0B1] = "uniE0B1"

    # U+E0B2 Solid left triangle 
    g = GlyphCanvas(s.advance)
    g.polygon([(W, Y0), (0, cy), (W, Y1)])
    glyphs["uniE0B2"] = g
    cmap[0xE0B2] = "uniE0B2"

    # U+E0B3 Thin left chevron 
    g = GlyphCanvas(s.advance)
    g.capsule((W - 18, Y1), (24, cy), lw, cap="butt")
    g.capsule((W - 18, Y0), (24, cy), lw, cap="butt")
    glyphs["uniE0B3"] = g
    cmap[0xE0B3] = "uniE0B3"

    # U+E0B4 Solid right semicircle pill 
    g = GlyphCanvas(s.advance)
    ry_p = H * 0.5
    k = 0.55228
    g.add_contour([
        ("M", (0, Y1)),
        ("C", (W * k, Y1), (W, cy + ry_p * k), (W, cy)),
        ("C", (W, cy - ry_p * k), (W * k, Y0), (0, Y0)),
        ("Z",),
    ])
    glyphs["uniE0B4"] = g
    cmap[0xE0B4] = "uniE0B4"

    # U+E0B6 Solid left semicircle pill 
    g = GlyphCanvas(s.advance)
    g.add_contour([
        ("M", (W, Y0)),
        ("C", (W - W * k, Y0), (0, cy - ry_p * k), (0, cy)),
        ("C", (0, cy + ry_p * k), (W - W * k, Y1), (W, Y1)),
        ("Z",),
    ])
    glyphs["uniE0B6"] = g
    cmap[0xE0B6] = "uniE0B6"

    for cp in range(0x2500, 0x25A0) if bleed else ():
        # the diagonals must keep their slope, and the shades never touch the edge
        if cp in cmap and not 0x2571 <= cp <= 0x2573 and not 0x2591 <= cp <= 0x2593:
            _bleed(glyphs[cmap[cp]], s, bleed)

    return glyphs, cmap
