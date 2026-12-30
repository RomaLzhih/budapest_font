"""Upright lowercase a-z, þ ð ŋ, dotless i, and single-story g.ss03 of Grand Mono London (Oxford Gothic)."""

from __future__ import annotations

from grandmono.drawing import GlyphCanvas
from grandmono.edges import level_width
from grandmono.london.kit import Lancet
from grandmono.metrics import StyleConfig
from grandmono.nodes import Bar, meet, slanting_bar


def gothic_s(p: Lancet, xl: float, xr: float, y0: float, y1: float, v: float, h: float) -> GlyphCanvas:
    """Continuous 1-piece Westminster Gothic S: pointed roof & floor + bold angled waist."""
    g = p.canvas()
    cx, H = (xl + xr) / 2, y1 - y0
    ym = y0 + H * 0.515
    yh = h * 1.14
    roof = min(112.0, H * 0.215)
    wl_in, wr_in = xl + v, xr - v
    tr_x, tr_y = xr - 10, y1 - roof * 0.86
    bl_x, bl_y = xl + 10, y0 + roof * 0.86
    g.polygon([
        (tr_x, tr_y),
        (tr_x - yh * 0.55, tr_y - yh * 0.78),
        (cx + 6, y1 - yh),
        (wl_in, y1 - roof - yh * 0.22),
        (wl_in, ym + 86.0),
        (xr, ym + 4.0),
        (xr, y0 + roof),
        (cx - 8, y0),
        (bl_x, bl_y),
        (bl_x + yh * 0.55, bl_y + yh * 0.78),
        (cx - 6, y0 + yh),
        (wr_in, y0 + roof + yh * 0.22),
        (wr_in, ym - 86.0),
        (xl, ym - 4.0),
        (xl, y1 - roof),
        (cx + 8, y1),
    ])
    return g


def build_lowercase(s: StyleConfig) -> dict[str, GlyphCanvas]:
    p = Lancet(s)
    v, h, hv, pick = p.v, p.h, p.v / 2, p.pick
    W, c, xh, asc, desc, ov = p.W, p.c, p.xh, p.asc, p.desc, p.ov
    S, SR, O, OR = p.S, p.SR, p.O, p.OR
    yt, yb = xh + ov, -ov
    yh = h * 1.14
    G: dict[str, GlyphCanvas] = {}

    # n h m u : Westminster broken-arch pillars
    for name, top in (("n", xh), ("h", asc)):
        g = p.canvas()
        p.pillar(g, S, S + v, 0.0, top, head_spur="left", foot_spur="right")
        p.broken_arch(g, S + v, SR, yt)
        G[name] = g

    g = p.canvas()
    left = pick(64.0, 56.0)
    w, hm = v * pick(0.76, 0.65), h * pick(0.95, 0.88)
    m_spur = pick(0.70, 0.64)
    p.pillar(g, left, left + w, 0.0, xh, head_spur="left", foot_spur="right", spur_scale=m_spur)
    for x0, x1, leave in ((left + w, c + w / 2, None), (c + w / 2, W - left, yt - 96.0 * 0.72)):
        p.broken_arch(g, x0, x1, yt, w, hm, roof=96.0, spur_scale=m_spur, leave=leave)
    G["m"] = g

    g = p.canvas()
    p.pillar(g, SR - v, SR, 0.0, xh, head_spur="left", foot_spur="right")
    p.broken_arch(g, S + v, SR, yt, turned=True)
    G["u"] = g

    g = g.copy()  # µ : its left pillar runs on to the foot of p
    p.pillar(g, S, S + v, desc, xh, head_spur="left", foot_spur="right")
    if 0.0 < (tip := W - S - v - (SR - S - v) * 0.54) - S - v < 10.0:  # in Bold the point of the arch lies a hair beside the pillar
        g.polygon([(S + 20.0, -80.0), (S + v, -80.0), (tip, yb), (tip, yb + 20.0), (S + 20.0, yb + 20.0)])
    G["mu"] = g

    # b d p q : gothic pillars + pointed lancet bowls
    for name, on_left, y0, y1 in (("b", True, 0.0, asc), ("p", True, desc, xh), ("d", False, 0.0, asc), ("q", False, desc, xh)):
        g = p.canvas()
        x = S if on_left else SR - v
        p.pillar(g, x, x + v, y0, y1, head_spur="left", foot_spur="right" if not on_left or y0 < 0 else "flat")
        p.lancet_bowl(g, x + v if on_left else x, OR if on_left else O)
        G[name] = g

    # þ ŋ : the pillar of b on the foot of p, and n on a hook
    g = p.canvas()
    p.pillar(g, S, S + v, desc, asc, head_spur="left", foot_spur="right")
    p.lancet_bowl(g, S + v, OR)
    G["thorn"] = g

    g = p.canvas()
    p.pillar(g, S, S + v, 0.0, xh, head_spur="left", foot_spur="right")
    p.broken_arch(g, S + v, SR, yt, foot=p.hook(SR - v, SR, 318.0))
    G["eng"] = g

    # o : Westminster pointed gothic lancet octagon
    g = p.canvas()
    p.lancet_ring(g, O, OR, yb, yt)
    G["o"] = g

    # ð : the right flank of the lancet runs on upwards and breaks over to the left, under a slanting bar
    g = p.canvas()
    p.lancet_ring(g, O, OR, yb, xh - 30)
    neck = Bar.between((c - 112, asc - 30), (OR - p.r * 0.42, xh * 0.74), h * pick(1.34, 1.24))
    x, y = OR - p.r, 196.0
    g.polygon([
        (neck.left(asc - 74), asc - 74), (neck.right(asc - 6), asc - 6), meet(neck, "right", Bar(x, OR), "right"), (OR, y), (x, y),
        meet(neck, "left", Bar(x, OR), "left"),
    ])
    slanting_bar(g, c + 22, asc - pick(136, 142), 128.0, h * pick(0.98, 0.92))
    G["eth"] = g

    # c : open pointed gothic lancet
    g = p.canvas()
    roof = 114.0
    g.polygon([
        (OR - 6, yt - roof * 0.92), (c + 8, yt), (O, yt - roof),
        (O, yb + roof), (c + 12, yb), (OR - 4, yb + roof * 0.88),
        (OR - 4 - yh * 0.65, yb + roof * 0.88 + yh * 0.72),
        (c + 8, yb + yh), (O + p.r, yb + roof + yh * 0.35),
        (O + p.r, yt - roof - yh * 0.35), (c + 4, yt - yh),
        (OR - 6 - yh * 0.65, yt - roof * 0.92 - yh * 0.72),
    ])
    G["c"] = g

    # e : pointed gothic lancet with slanted rising blackletter crossbar, which cuts off the right flank
    g = p.canvas()
    x0, x1 = O + p.r * 0.35, OR - p.r * 0.15
    under = lambda x: xh * 0.36 - p.bar * 0.5 + xh * 0.20 * (x - x0) / (x1 - x0)  # noqa: E731
    g.polygon([
        (OR, under(OR)), (OR, yt - roof), (c, yt), (O, yt - roof),
        (O, yb + roof), (c + 10, yb), (OR - 6, yb + roof * 0.86),
        (OR - 6 - yh * 0.6, yb + roof * 0.86 + yh * 0.7),
        (c + 6, yb + yh), (O + p.r, yb + roof + yh * 0.35),
        (O + p.r, yt - roof - yh * 0.35), (c, yt - yh),
        (OR - p.r, yt - roof - yh * 0.35), (OR - p.r, under(OR - p.r)),
    ])
    g.polygon([(x0, under(x0)), (OR, under(OR)), (OR, under(OR) + p.bar), (x0, under(x0) + p.bar)])
    G["e"] = g

    G["s"] = gothic_s(p, O + 10, OR - 10, yb, yt, v * 0.96, h)

    # a : broken-arch gothic hood cleanly fused with right pillar + pointed lancet lower bowl
    g = p.canvas()
    xr = SR - 4
    p.pillar(g, xr - v, xr, 0.0, yt - 112, head_spur="flat", foot_spur="right")
    g.polygon([
        (O + 16, yt - 112), (c - 4, yt), (xr, yt - 76),
        (xr, yt - 160), (xr - v, yt - 160),
        (xr - v, yt - 76 - yh * 0.42), (c - 8, yt - yh), (O + 16 + yh * 0.52, yt - 112 - yh * 0.8),
    ])
    p.lancet_bowl(g, xr - v, O, yb + ov, xh * 0.59)
    G["a"] = g

    # f : pointed gothic arch top + wide gothic foot & angled crossbar (width >= 400)
    g = p.canvas()
    x, top_f = c - 36, asc + 4
    p.pillar(g, x - hv, x + hv, 0.0, top_f - 170, head_spur="flat", foot_spur="both", spur_scale=1.25)
    g.polygon([
        (x - hv, top_f - 100), (x + 92, top_f), (x + 228, top_f - 76),
        (x + 228 - yh * 0.5, top_f - 76 - yh * 0.85), (x + 92, top_f - yh),
        (x + hv, top_f - 108 - yh * 0.4), (x + hv, top_f - 190), (x - hv, top_f - 190),
    ])
    g.polygon([
        (x - hv - 118, xh - p.bar), (x + hv + 152, xh - p.bar * 0.6),
        (x + hv + 152, xh + p.bar * 0.4), (x - hv - 118, xh),
    ])
    g.center_x_in_cell()
    G["f"] = g

    # t : cathedral spire top + angular gothic foot (single unified shaft+turn, width >= 400)
    g = p.canvas()
    x, top_t = c - 44, xh + 186.0
    p.pillar(g, x - hv, x + hv, 110.0, top_t, head_spur="left", foot_spur="flat")
    g.polygon([
        (x - hv, 134), (x + hv, 134), (x + hv, 74), (x + 98, yb + yh),
        (x + 216, yb + 68 + yh * 0.7), (x + 216 + yh * 0.4, yb + 68),
        (x + 92, yb), (x - hv, 74),
    ])
    g.polygon([
        (x - hv - 112, xh - p.bar), (x + hv + 154, xh - p.bar * 0.6),
        (x + hv + 154, xh + p.bar * 0.4), (x - hv - 112, xh),
    ])
    g.center_x_in_cell()
    G["t"] = g

    # dotlessi, i, l : proud gothic pillars with generous diamond-cut head & foot bars (width >= 400)
    foot_ext = pick(148.0, 132.0)
    head_ext = pick(138.0, 122.0)

    g = p.canvas()
    p.pillar(g, c - hv, c + hv, 0.0, xh, head_spur="flat", foot_spur="flat")
    # Crisp 5-corner broad-nib gothic top-left flag & symmetric 6-corner diamond-cut foot bar
    g.polygon([
        (c - hv - head_ext, xh - p.bar - 18), (c - hv, xh), (c + hv, xh),
        (c + hv, xh - p.bar), (c - hv - head_ext + p.bar * 0.4, xh - p.bar * 2.0 - 10),
    ])
    g.polygon([
        (c - hv - foot_ext, 0.0), (c + hv + foot_ext, 0.0),
        (c + hv + foot_ext, p.bar), (c + hv, p.bar * 1.24),
        (c - hv, p.bar * 1.24), (c - hv - foot_ext, p.bar),
    ])
    G["dotlessi"] = g

    gi = g.copy()
    p.diamond(gi, c, xh + pick(162, 170), *p.stud)
    G["i"] = gi

    g = p.canvas()
    p.pillar(g, c - hv, c + hv, 0.0, asc, head_spur="flat", foot_spur="flat")
    g.polygon([
        (c - hv - head_ext, asc - p.bar - 18), (c - hv, asc), (c + hv, asc),
        (c + hv, asc - p.bar), (c - hv - head_ext + p.bar * 0.4, asc - p.bar * 2.0 - 10),
    ])
    g.polygon([
        (c - hv - foot_ext, 0.0), (c + hv + foot_ext, 0.0),
        (c + hv + foot_ext, p.bar), (c + hv, p.bar * 1.24),
        (c - hv, p.bar * 1.24), (c - hv - foot_ext, p.bar),
    ])
    G["l"] = g

    # j : gothic pillar + sweeping angular descender hook + head flag (width >= 385, centered!)
    g = p.canvas()
    x = c + 94
    p.pillar(g, x - hv, x + hv, desc + 110, xh, head_spur="flat", foot_spur="flat")
    g.polygon([
        (x - hv - pick(156.0, 142.0), xh - p.bar - 18), (x - hv, xh), (x + hv, xh),
        (x + hv, xh - p.bar), (x - hv - pick(156.0, 142.0) + p.bar * 0.4, xh - p.bar * 2.0 - 10),
    ])
    g.polygon([
        (x - hv, desc + 132), (x + hv, desc + 132), (x + hv, desc + 76),
        (x - 118, desc), (x - 328, desc + 72),
        (x - 328 + yh * 0.45, desc + 72 + yh * 0.8), (x - 118, desc + yh), (x - hv, desc + 76 + yh * 0.35),
    ])
    p.diamond(g, x, xh + pick(162, 170), *p.stud)
    g.center_x_in_cell()
    G["j"] = g

    # r : gothic pillar with broad foot + sharp rising diamond gothic flag (width >= 400, centered!)
    g = p.canvas()
    rx = S + 18
    p.pillar(g, rx, rx + v, 0.0, xh, head_spur="left", foot_spur="flat")
    g.polygon([
        (rx - pick(54.0, 44.0), 0.0), (rx + v + pick(110.0, 96.0), 0.0),
        (rx + v + pick(110.0, 96.0), p.bar), (rx + v, p.bar * 1.24),
        (rx, p.bar * 1.24), (rx - pick(54.0, 44.0), p.bar),
    ])
    g.polygon([
        (rx + v * 0.4, xh - 122), (rx + v + 136, yt), (OR - 12, yt - 82),
        (OR - 12 - yh * 0.5, yt - 82 - yh * 0.85), (rx + v + 128, yt - yh),
        (rx + v * 0.4, xh - 122 - yh),
    ])
    g.center_x_in_cell()
    G["r"] = g

    # g : two-story Oxford lancet g with sculptural diamond ear
    g = p.canvas()
    by0, by1 = xh * 0.38, yt
    bl, br = O + 24, OR - 46
    p.lancet_ring(g, bl, br, by0, by1, v * 0.90, h * 0.88, roof=80.0)
    ex, ey = OR - 36, yt - 30
    g.polygon([(ex - 42, ey), (ex, ey + 30), (ex + 42, ey), (ex, ey - 30), (br, by1 - 80.0), (br - 68, ey - 56)])
    ly0, ly1 = desc - 2, by0 - 44
    p.lancet_ring(g, O + 4, OR - 4, ly0, ly1, v * 0.90, h * 0.86, roof=74.0)
    slant = (bl + v * 0.68 - O - 56) / (by0 - ly1 + 68)  # the link runs from the corner of the bowl into that of the loop
    g.polygon([
        (bl, by0 + 80), (bl, by0 + 96), (bl + 16, by0 + 96), (bl + 16 + v * 0.68, by0 + 52),
        (O + 72 - slant * 60, ly1 - 76), (O + 4, ly1 - 90), (O + 4, ly1 - 74),
    ])
    G["g"] = g

    # g.ss03 : single-story Oxford lancet g (pointed lancet bowl + sweeping gothic descender!)
    g = p.canvas()
    xr = SR - 4
    p.pillar(g, xr - v, xr, desc + 110, xh, head_spur="left", foot_spur="flat")
    p.lancet_bowl(g, xr - v, O, 18.0, xh)
    g.polygon([
        (xr - v, desc + 132), (xr, desc + 132), (xr, desc + 76),
        (c - 18, desc), (O + 16, desc + 74),
        (O + 16 + yh * 0.48, desc + 74 + yh * 0.80), (c - 14, desc + yh), (xr - v, desc + 76 + yh * 0.36),
    ])
    G["g.ss03"] = g

    # k : gothic pillar + sharp angled arms inside balanced sidebearings
    g = p.canvas()
    kx = S
    p.pillar(g, kx, kx + v, 0.0, asc, head_spur="left", foot_spur="right")
    ky = xh * 0.42
    p.crotch(g, kx + v, (OR - pick(76, 86), xh), (kx + v - 16, ky), (kx + v + 32, ky + 88), (OR - pick(74, 86), 0.0))
    g.center_x_in_cell()
    G["k"] = g

    # v w x y z
    g = p.canvas()
    p.zigzag(g, [O + 14, c, OR - 14], [xh, 0.0, xh], [p.tl, p.tr], p.flat)
    G["v"] = g

    g = p.canvas()
    wx = pick(42.0, 32.0)
    wl, wr = p.tl * 0.84, p.tr * 0.74
    p.zigzag(g, [wx, (wx + c) / 2, c, (c + W - wx) / 2, W - wx], [xh, 0.0, xh * 0.86, 0.0, xh], [wl, wr, wl, wr], pick(48, 62))
    G["w"] = g

    g = p.canvas()
    xx = O + 16
    w1 = level_width((xx, xh), (W - xx, 0), p.tl)
    w2 = level_width((W - xx, xh), (xx, 0), p.tr)
    g.polygon(p.slope((xx + w1 * 0.45, xh), (W - xx - w1 * 0.45, 0), w1))
    g.polygon(p.slope((W - xx - w2 * 0.45, xh), (xx + w2 * 0.45, 0), w2))
    G["x"] = g

    g = p.canvas()
    yx = O + 18
    w1 = level_width((yx + 24, xh), (c, 0), p.tl)
    w2 = level_width((W - yx - 24, xh), (c - 74, desc), p.tr)
    left, right = Bar.from_ends((yx + w1 * 0.45, xh), (c - 6, 10), w1), Bar.from_ends((W - yx - w2 * 0.45, xh), (c - 90, desc), w2)
    g.polygon([
        (left.left(xh), xh), (left.right(xh), xh), meet(left, "right", right, "left"), (right.left(xh), xh), (right.right(xh), xh),
        (right.right(desc), desc), (right.left(desc), desc), meet(left, "left", right, "left"),
    ])
    G["y"] = g

    g = p.canvas()
    zx = O + 18
    p.zed(g, zx, W - zx, xh, (26.0, 46.0, 30.0, 50.0))
    G["z"] = g

    return G
