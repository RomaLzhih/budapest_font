"""Upright capitals A-Z of Grand Mono Paris (1900 Art Nouveau / Belle Époque)."""

from __future__ import annotations

from grandmono.drawing import GlyphCanvas
from grandmono.edges import level_width
from grandmono.metrics import StyleConfig
from grandmono.paris.kit import Atelier
from grandmono.paris.lowercase import double_curve


def build_uppercase(s: StyleConfig) -> dict[str, GlyphCanvas]:
    p = Atelier(s)
    pick, fl = p.pick, p.flare
    p.v, p.h = p.v * 1.04, p.h * 1.02
    p.r, p.bar = p.v * 1.04, p.h * 1.04
    v, h, hv = p.v, p.h, p.v / 2
    W, c, ov, C = p.W, p.c, p.ov, p.cap
    L, R = pick(88.0, 74.0), W - pick(88.0, 74.0)
    OL, OR, pr = pick(46.0, 36.0), W - pick(46.0, 36.0), p.R
    m = C * 0.585  # chic high Parisian waistline
    G: dict[str, GlyphCanvas] = {}

    # A : Eiffel-tower curved legs + sweeping arched Art Nouveau crossbar + planted feet!
    g = p.canvas()
    ax = pick(60.0, 48.0)
    p.band(
        g,
        [(c - 12, C + 6, -112), (ax + 116, C * 0.48, -116), (ax, 0.0, -124)],
        [(c + 12, C - 40, -112), (ax + 116 + p.tr, C * 0.48, -116), (ax + p.tr * 1.15, 0.0, -124)],
        square=1.02,
    )
    p.band(
        g,
        [(c - 12, C + 6, -68), (W - ax - 116 - p.tl, C * 0.48, -64), (W - ax - p.tl * 1.1, 0.0, -56)],
        [(c + 16, C + 6, -68), (W - ax - 116, C * 0.48, -64), (W - ax, 0.0, -56)],
        square=1.02,
    )
    p.arched_bar(g, ax + 56, W - ax - 56, C * 0.30, arch=42.0, t=h * 1.02)
    # Planted baseline feet (y=0..h) so Aogonek sits solidly inside the foot ink!
    g.rect(ax - 16, 0.0, ax + p.tr + 52, h * 0.96)
    g.rect(W - ax - p.tl - 46, 0.0, W - ax + 16, h * 0.96)
    G["A"] = g

    # B D P R : corset-waisted vertical pillars + high-waisted blossom bowls
    g = p.canvas()
    p.corset_stem(g, L, L + v, 0.0, C, top_l=fl, bot_l=fl)
    p.cap_half(g, L + hv, OR - 26, m - h * 0.5, C, p.r, h)
    p.cap_half(g, L + hv, OR, 0.0, m + h * 0.5, p.r, h)
    G["B"] = g

    g = p.canvas()
    p.corset_stem(g, L, L + v, 0.0, C, top_l=fl, bot_l=fl)
    p.cap_half(g, L + hv, OR, 0.0, C, p.r, h)
    G["D"] = g

    g = p.canvas()
    p.corset_stem(g, L, L + v, 0.0, C, top_l=fl, bot_l=fl, bot_r=fl * 0.85)
    p.cap_half(g, L + hv, OR - 8, C * 0.44, C, p.r, h)
    G["P"] = g

    g = p.canvas()
    yr = C * 0.47
    p.corset_stem(g, L, L + v, 0.0, C, top_l=fl, bot_l=fl, bot_r=fl * 0.85)
    p.cap_half(g, L + hv, OR - 20, yr, C, p.r, h)
    p.trace(
        g,
        [(c - 10, yr + h * 0.5, -52, v * 0.96), (OR - 104, 108, -58, v * 0.98), (OR - 8, 22, 16, h * 1.06)],
        square=1.02, cut_end=True,
    )
    G["R"] = g

    # C G O Q S : high-waisted Parisian blossoms, seamless tangent pearls, silk-ribbon Q
    cy = C * 0.53
    cp_x, cp_y, cp_r = OR - pick(48.0, 58.0), C - 114, pr * pick(0.94, 0.86)
    po, pi = p.pearl_join(cp_x, cp_y, cp_r, 42.0, 132.0)
    g = p.canvas()
    p.band(
        g,
        [po, (c + 10, C + ov, 180), (OL, cy, -90), (c + 16, -ov, 0), (OR - 10, 106, 46)],
        [pi, (c + 6, C + ov - h, 180), (OL + p.r, cy, -90), (c + 20, h - ov, 0), (OR - 10 - h * 0.7, 138, 52)],
        square=1.04,
    )
    p.bead(g, cp_x, cp_y, cp_r)
    G["C"] = g

    g = p.canvas()
    gx, gy = OR - 10, C * 0.46
    p.band(
        g,
        [po, (c + 10, C + ov, 180), (OL, cy, -90), (c + 10, -ov, 0), (gx, 168, 90)],
        [pi, (c + 6, C + ov - h, 180), (OL + p.r, cy, -90), (c + 16, h - ov, 0), (gx - v, 174, 90)],
        square=1.04,
    )
    p.bead(g, cp_x, cp_y, cp_r)
    p.corset_stem(g, gx - v, gx, 168.0, gy, top_l=fl * 0.8, top_r=fl * 0.42)
    p.arched_bar(g, c - 14, gx + 10, gy - h * 0.5, arch=18.0, t=h * 1.02)
    G["G"] = g

    g = p.canvas()
    p.blossom_ring(g, OL, OR, -ov, C + ov, p.r, h)
    G["O"] = g

    g = p.canvas()
    p.blossom_ring(g, OL, OR, -ov, C + ov, p.r, h)
    p.trace(
        g,
        [(c - 56, 80, 12, h * 0.98), (c + 42, -68, -28, v * 0.78), (OR - 2, -104, 18, h * 0.96)],
        square=1.02, cut_start=True, cut_end=True,
    )
    G["Q"] = g

    G["S"] = double_curve(p, OL + 10, OR - 10, -ov, C + ov, pr * 0.94)

    # E F L T Z : iconic Paris Métro arched canopies & planted upturned lower bars (yMin=0, Eogonek-safe!)
    arm_r = W - pick(64.0, 58.0)
    for name in "EF":
        g = p.canvas()
        p.corset_stem(g, L, L + v, 0.0, C, top_l=fl, bot_l=fl, bot_r=fl * 0.85 if name == "F" else 0.0)
        p.arched_bar(g, L, arm_r, C - h * 0.5 - 10.0, arch=30.0, t=h * 1.04)
        p.bead(g, arm_r - pick(22.0, 26.0), C - 56, pr * pick(0.70, 0.66))
        p.arched_bar(g, L, arm_r - 58, m, arch=22.0, t=h * 1.00)
        if name == "E":
            p.arched_bar(g, L, arm_r, h * 0.5, arch=22.0, t=h * 1.04)
            p.bead(g, arm_r - pick(20.0, 26.0), 48, pr * pick(0.70, 0.66))
        G[name] = g

    g = p.canvas()
    p.corset_stem(g, L + 6, L + 6 + v, 0.0, C, top_l=fl, top_r=fl * 0.85, bot_l=fl)
    p.arched_bar(g, L + 6, arm_r, h * 0.5, arch=22.0, t=h * 1.04)
    p.bead(g, arm_r - pick(20.0, 26.0), 50, pr * pick(0.72, 0.66))
    G["L"] = g

    # T : iconic Paris Métro arched canopy T
    g = p.canvas()
    tx = pick(42.0, 34.0)
    p.corset_stem(g, c - hv, c + hv, 0.0, C, bot_l=pick(118, 102), bot_r=pick(118, 102))
    p.arched_bar(g, tx, W - tx, C - h * 0.5 - 16.0, arch=40.0, t=h * 1.06)
    tp_off = pick(34.0, 38.0)
    tp_r = pr * pick(0.70, 0.64)
    p.bead(g, tx + tp_off, C - 68, tp_r)
    p.bead(g, W - tx - tp_off, C - 68, tp_r)
    G["T"] = g

    g = p.canvas()
    zx = OL + 12
    p.arched_bar(g, zx, W - zx, C - h * 0.5 - 10.0, arch=30.0, t=h * 1.04)
    p.arched_bar(g, zx, W - zx, h * 0.5, arch=22.0, t=h * 1.04)
    wd = level_width((W - zx - 34, C - h), (zx + 34, h), p.tl)
    g.polygon(p.slope((W - zx - wd * 0.45, C - h * 0.5 - 6.0), (zx + wd * 0.45, h * 0.5), wd))
    G["Z"] = g

    # H I J K M N U V W X Y
    g = p.canvas()
    p.corset_stem(g, L, L + v, 0.0, C, top_l=fl, top_r=fl * 0.72, bot_l=fl, bot_r=fl * 0.72)
    p.corset_stem(g, R - v, R, 0.0, C, top_l=fl * 0.72, top_r=fl, bot_l=fl * 0.72, bot_r=fl)
    p.arched_bar(g, L + v * 0.5, R - v * 0.5, m, arch=34.0, t=h * 1.04)
    G["H"] = g

    g = p.canvas()
    p.corset_stem(g, c - hv, c + hv, 0.0, C, top_l=pick(136, 118), top_r=pick(136, 118), bot_l=pick(136, 118), bot_r=pick(136, 118))
    G["I"] = g

    g = p.canvas()
    jx = R - 8
    jp_x, jp_y, jp_r = OL + pick(48.0, 60.0), 104, pr * pick(0.92, 0.86)
    po, pi = p.pearl_join(jp_x, jp_y, jp_r, 222.0, 132.0)
    p.corset_stem(g, jx - v, jx, 150.0, C, top_l=fl * 1.08, top_r=fl)
    p.band(
        g,
        [(jx, 194, -90), (c - 6, -ov, 180), po],
        [(jx - v, 198, -90), (c - 2, h - ov, 180), pi],
        square=1.04,
    )
    p.bead(g, jp_x, jp_y, jp_r)
    G["J"] = g

    g = p.canvas()
    p.corset_stem(g, L, L + v, 0.0, C, top_l=fl, top_r=fl * 0.68, bot_l=fl, bot_r=fl * 0.68)
    ky = C * 0.45
    p.trace(g, [(OR - 46, C - 24, -138, h * 1.06), (L + v * 0.45, ky - 14, -142, h * 1.02)], square=1.0)
    p.bead(g, OR - 46, C - 44, pr * 0.78)
    p.trace(g, [(L + v * 0.86, ky + 56, -54, v * 0.96), (OR - 104, 102, -54, v * 0.96), (OR - 14, 22, 16, h * 1.04)], square=1.02, cut_end=True)
    G["K"] = g

    g = p.canvas()
    mx = pick(74.0, 62.0)
    wm = v * pick(0.84, 0.74)
    p.corset_stem(g, mx, mx + wm * 0.62, 0.0, C, top_l=fl * 0.70, bot_l=fl * 0.78, bot_r=fl * 0.70)
    p.corset_stem(g, W - mx - wm, W - mx, 0.0, C, top_r=fl * 0.70, bot_l=fl * 0.70, bot_r=fl * 0.78)
    p.zigzag(g, [mx + wm * 0.35, c, W - mx - wm * 0.5], [C, C * 0.14, C], [p.tl * 0.86, p.tr * 1.02], pick(42, 56))
    G["M"] = g

    g = p.canvas()
    nx = L
    p.corset_stem(g, nx, nx + p.tr * 1.06, 0.0, C, top_l=fl * 0.82, bot_l=fl * 0.92, bot_r=fl * 0.92)
    p.corset_stem(g, W - nx - p.tr * 1.06, W - nx, 0.0, C, top_l=fl * 0.92, top_r=fl * 0.82, bot_r=fl * 0.72)
    wd = level_width((nx + p.tr * 0.55, C), (W - nx - p.tr * 0.55, 0), p.tl * 0.96)
    g.polygon(p.slope((nx + p.tr * 0.55, C), (W - nx - p.tr * 0.55, 0.0), wd))
    G["N"] = g

    g = p.canvas()
    ux = L
    p.corset_stem(g, ux, ux + v, 180.0, C, top_l=fl, top_r=fl * 0.74)
    p.corset_stem(g, W - ux - p.tr * 1.15, W - ux, 180.0, C, top_l=fl * 0.82, top_r=fl)
    p.band(
        g,
        [(ux, 232, -90), (c, -ov, 0), (W - ux, 232, 90)],
        [(ux + v, 236, -90), (c, h - ov, 0), (W - ux - p.tr * 1.15, 236, 90)],
        square=1.04,
    )
    G["U"] = g

    g = p.canvas()
    p.zigzag(g, [OL + 14, c, OR - 14], [C, 0.0, C], [p.tl, p.tr], pick(44, 58))
    p.arched_bar(g, OL - 4, OL + v + 36, C - h * 0.5, arch=12, t=h * 0.96)
    p.arched_bar(g, OR - v - 16, OR + 4, C - h * 0.5, arch=12, t=h * 0.96)
    G["V"] = g

    g = p.canvas()
    wx = pick(42.0, 32.0)
    wl, wr = p.tl * 0.84, p.tr * 0.96
    p.zigzag(g, [wx, (wx + c) / 2, c, (c + W - wx) / 2, W - wx], [C, 0.0, C * 0.88, 0.0, C], [wl, wr, wl, wr], pick(38, 52))
    G["W"] = g

    g = p.canvas()
    xx = OL + 18
    w1 = level_width((xx, C), (W - xx, 0), p.tl)
    w2 = level_width((W - xx, C), (xx, 0), p.tr)
    g.polygon(p.slope((xx + w1 * 0.45, C), (W - xx - w1 * 0.45, 0), w1))
    g.polygon(p.slope((W - xx - w2 * 0.45, C), (xx + w2 * 0.45, 0), w2))
    p.arched_bar(g, xx - 16, xx + w1 + 20, C - h * 0.5, arch=12, t=h * 0.96)
    p.arched_bar(g, W - xx - w1 - 20, W - xx + 16, h * 0.5, arch=12, t=h * 0.96)
    G["X"] = g

    g = p.canvas()
    yx = OL + 14
    fork = C * 0.44
    p.corset_stem(g, c - hv, c + hv, 0.0, fork + 32, bot_l=pick(114, 98), bot_r=pick(114, 98))
    w1 = level_width((yx + 28, C), (c, fork), p.tl)
    w2 = level_width((W - yx - 28, C), (c, fork), p.tr)
    g.polygon(p.slope((yx + w1 * 0.45, C), (c - 4, fork - 12), w1))
    g.polygon(p.slope((W - yx - w2 * 0.45, C), (c + 4, fork - 12), w2))
    p.arched_bar(g, yx - 10, yx + w1 + 24, C - h * 0.5, arch=12, t=h * 0.96)
    p.arched_bar(g, W - yx - w2 - 24, W - yx + 10, C - h * 0.5, arch=12, t=h * 0.96)
    G["Y"] = g

    return G
