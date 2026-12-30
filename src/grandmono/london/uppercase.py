"""Upright capitals A-Z, Þ and Ŋ of Grand Mono London (Oxford Gothic)."""

from __future__ import annotations

import math

from grandmono.drawing import GlyphCanvas
from grandmono.edges import level_width
from grandmono.london.kit import Lancet
from grandmono.london.lowercase import gothic_s
from grandmono.metrics import StyleConfig
from grandmono.nodes import Bar, meet


def build_uppercase(s: StyleConfig) -> dict[str, GlyphCanvas]:
    p = Lancet(s)
    pick = p.pick
    p.v, p.h = p.v * 1.04, p.h * 1.02
    p.r, p.bar = p.v * 1.02, p.h * 1.06
    v, h, hv = p.v, p.h, p.v / 2
    W, c, ov, C = p.W, p.c, p.ov, p.cap
    L, R = pick(82.0, 70.0), W - pick(82.0, 70.0)
    OL, OR = pick(42.0, 32.0), W - pick(42.0, 32.0)
    b, m = p.bar, C * 0.535
    G: dict[str, GlyphCanvas] = {}

    # A : cathedral spire A with pointed gothic crossbar
    g = p.canvas()
    ax = pick(46.0, 36.0)
    p.zigzag(g, [ax, c, W - ax], [C, 0.0, C], [p.tr, p.tl], pick(56, 72), flip=C)
    y = C * 0.28
    g.polygon([
        (ax + 78, y - b * 0.5), (c, y + 36), (W - ax - 78, y - b * 0.5),
        (W - ax - 78, y - b * 1.4), (c, y + 36 - b), (ax + 78, y - b * 1.4),
    ])
    G["A"] = g

    # B D P R : Westminster pillars + architectural half-lancets
    g = p.canvas()
    p.pillar(g, L, L + v, 0.0, C, head_spur="left", foot_spur="left")
    p.half_lancet(g, L, OR - 20, m - b * 0.5, C)
    p.half_lancet(g, L, OR, 0.0, m + b * 0.5)
    G["B"] = g

    g = p.canvas()
    p.pillar(g, L, L + v, 0.0, C, head_spur="left", foot_spur="left")
    p.half_lancet(g, L, OR, 0.0, C)
    G["D"] = g

    g = p.canvas()
    p.pillar(g, L, L + v, 0.0, C, head_spur="left", foot_spur="both")
    p.half_lancet(g, L, OR - 8, C * 0.42, C)
    G["P"] = g

    g = p.canvas()
    p.pillar(g, L, L + v, 0.0, C, head_spur="left", foot_spur="both")
    p.half_lancet(g, L, OR - 8, C * pick(0.21, 0.228), C * pick(0.79, 0.805))
    G["Thorn"] = g

    g = p.canvas()
    yr = C * 0.45
    p.pillar(g, L, L + v, 0.0, C, head_spur="left", foot_spur="both")
    p.half_lancet(g, L, OR - 18, yr, C)
    foot_mid = (OR - pick(76, 90), 0.0)
    leg_start = (c - 10, yr + h * 0.45)
    w = level_width(leg_start, foot_mid, p.tl)
    leg = Bar.from_ends(leg_start, foot_mid, w)
    if leg.left(yr) < L + v + 20:  # no slit between the stem and the leg: they part in a point
        leg = Bar(L + v, L + v + w, (foot_mid[0] - w / 2 - L - v) / -yr, yr)
    rise = L + hv + (OR - 18 - L - hv) * 0.56 + 1.0 - leg.right(yr)  # the leg leaves the bowl where its floor begins to rise
    if rise > 0:
        leg = Bar(leg.xl + rise, leg.xr + rise, leg.slope, leg.y0)
    y, high = leg_start[1], yr + h * 0.75  # both corners inside the floor of the bowl
    g.polygon([(leg.left(y), y), (leg.right(high), high), (leg.right(0.0), 0.0), (leg.left(0.0), 0.0)])
    G["R"] = g

    # C G O Q S : Westminster gothic lancet capitals
    roof, yh = 144.0, h * 1.14
    g = p.canvas()
    g.polygon([
        (OR - 6, C - roof * 0.88), (c + 8, C + ov), (OL, C + ov - roof),
        (OL, -ov + roof), (c + 12, -ov), (OR - 4, roof * 0.88),
        (OR - 4 - yh * 0.65, roof * 0.88 + yh * 0.72),
        (c + 8, yh - ov), (OL + p.r, -ov + roof + yh * 0.35),
        (OL + p.r, C + ov - roof - yh * 0.35), (c + 4, C + ov - yh),
        (OR - 6 - yh * 0.65, C - roof * 0.88 - yh * 0.72),
    ])
    G["C"] = g

    g = p.canvas()
    gx, gy = OR - 8, C * 0.45
    g.polygon([
        (OR - 6, C - roof * 0.88), (c + 8, C + ov), (OL, C + ov - roof),
        (OL, -ov + roof), (c + 10, -ov), (gx, roof * 0.75),
        (gx, gy), (c - 8, gy), (c - 8, gy - b), (gx - v, gy - b),
        (gx - v, roof * 0.75 + yh * 0.4), (c + 6, yh - ov),
        (OL + p.r, -ov + roof + yh * 0.35), (OL + p.r, C + ov - roof - yh * 0.35),
        (c + 4, C + ov - yh), (OR - 6 - yh * 0.65, C - roof * 0.88 - yh * 0.72),
    ])
    G["G"] = g

    g = p.canvas()
    p.lancet_ring(g, OL, OR, -ov, C + ov, p.r, h, roof=roof)
    G["O"] = g

    g = p.canvas()
    p.lancet_ring(g, OL, OR, -ov, C + ov, p.r, h, roof=roof)
    # Sharp gothic dagger tail through the ring, broadest below it (fits cleanly within RSB >= 32)
    hilt, tip = (c - 14, 104), (OR - 2, -112)
    dx, dy = tip[0] - hilt[0], tip[1] - hilt[1]
    half = v * pick(0.28, 0.25) / math.hypot(dx, dy)
    blade = lambda t, k: (hilt[0] + dx * t + dy * half * k, hilt[1] + dy * t - dx * half * k)  # noqa: E731
    g.polygon([hilt, blade(0.30, -0.8), blade(0.62, -1.0), tip, blade(0.62, 1.0), blade(0.30, 0.8), (c - 10, h - ov - 4)])
    G["Q"] = g

    G["S"] = gothic_s(p, OL + 8, OR - 8, -ov, C + ov, v * 0.96, h)

    # E F L T Z : gothic pillars + diamond-tipped spear arms
    arm_r = W - pick(58.0, 48.0)
    for name in "EF":
        g = p.canvas()
        p.pillar(g, L, L + v, 0.0, C, head_spur="left", foot_spur="both" if name == "F" else "left")
        p.arm(g, L + v * 0.8, arm_r, C, -1, right=(14.0, b * 1.1, 30.0, 52.0))
        p.spear(g, L + v * 0.8, arm_r - 14, m)
        if name == "E":
            p.arm(g, L + v * 0.8, arm_r + 4, 0.0, 1, right=(14.0, b * 1.1, 30.0, 52.0))
        G[name] = g

    g = p.canvas()
    p.pillar(g, L + 6, L + 6 + v, 0.0, C, head_spur="both", foot_spur="left")
    p.arm(g, L + 6 + v * 0.8, arm_r + 4, 0.0, 1, right=(14.0, b * 1.1, 30.0, 58.0))
    G["L"] = g

    g = p.canvas()
    tx = pick(48.0, 38.0)
    p.pillar(g, c - hv, c + hv, 0.0, C, head_spur="flat", foot_spur="both")
    beak = (16.0, b * 1.1, 30.0, 54.0)
    p.arm(g, tx, W - tx, C, -1, left=beak, right=beak)
    G["T"] = g

    g = p.canvas()
    zx = OL + 12
    p.zed(g, zx, W - zx, C, (22.0, 54.0, 32.0, 56.0))
    G["Z"] = g

    # H I J K M N U V W X Y
    g = p.canvas()
    p.pillar(g, L, L + v, 0.0, C, head_spur="both", foot_spur="both")
    p.pillar(g, R - v, R, 0.0, C, head_spur="both", foot_spur="both")
    g.rect(L, m - b * 0.5, R, m + b * 0.5)
    G["H"] = g

    g = p.canvas()
    p.pillar(g, c - hv, c + hv, 0.0, C, head_spur="flat", foot_spur="flat")
    i_ext = pick(152.0, 134.0)
    g.polygon([
        (c - hv - i_ext, C), (c + hv + i_ext, C),
        (c + hv + i_ext, C - b), (c + hv, C - b * 1.24),
        (c - hv, C - b * 1.24), (c - hv - i_ext, C - b),
    ])
    g.polygon([
        (c - hv - i_ext, 0.0), (c + hv + i_ext, 0.0),
        (c + hv + i_ext, b), (c + hv, b * 1.24),
        (c - hv, b * 1.24), (c - hv - i_ext, b),
    ])
    G["I"] = g

    g = p.canvas()
    jx = R - 2
    p.pillar(g, jx - v, jx, 140.0, C, head_spur="both", foot_spur="flat")
    g.polygon([
        (jx - v, 160), (jx, 160), (jx, 110), (c - 6, -ov), (OL + 12, 96),
        (OL + 12 + yh * 0.55, 96 + yh * 0.8), (c - 2, yh - ov), (jx - v, 110 + yh * 0.4),
    ])
    G["J"] = g

    g = p.canvas()
    p.pillar(g, L, L + v, 0.0, C, head_spur="both", foot_spur="both")
    ky = C * 0.45
    p.crotch(g, L + v, (OR - pick(82, 94), C), (L + v - 22, ky), (L + v + 22, ky + 96), (OR - pick(78, 92), 0.0))
    g.center_x_in_cell()
    G["K"] = g

    g = p.canvas()
    mx = pick(68.0, 58.0)
    wm = v * pick(0.82, 0.72)
    ms = pick(0.76, 0.68)
    p.pillar(g, mx, mx + wm, 0.0, C, head_spur="left", foot_spur="both", spur_scale=ms, apex=0.5)
    p.pillar(g, W - mx - wm, W - mx, 0.0, C, head_spur="right", foot_spur="both", spur_scale=ms)
    p.zigzag(g, [mx + wm * 0.5, c, W - mx - wm * 0.5], [C, C * 0.16, C], [p.tl * 0.82, p.tr * 0.74], pick(48, 62))
    G["M"] = g

    g = p.canvas()
    nx = L
    wn = v * 0.92
    p.pillar(g, nx, nx + wn, 0.0, C, head_spur="left", foot_spur="both")
    p.pillar(g, W - nx - wn, W - nx, 0.0, C, head_spur="both", foot_spur="right")
    wd = level_width((nx + wn * 0.55, C), (W - nx - wn * 0.55, 0), p.tl * 0.92)
    d = Bar.from_ends((nx + wn * 0.55, C), (W - nx - wn * 0.55, 0.0), wd)
    x, y = nx + wn * 0.65, C - 160.0  # its left edge starts inside the pillar, below the spur
    g.polygon([(x, C), (d.right(C), C), (d.right(0.0), 0.0), (d.left(0.0), 0.0), (d.left(y), y), (x, y)])
    G["N"] = g

    g = p.canvas()  # Ŋ : the right pillar of N breaks to the left below the line
    p.pillar(g, nx, nx + wn, 0.0, C, head_spur="left", foot_spur="both")
    r = W - nx
    g.polygon([*reversed(p.spur("head left", r - wn, C, wn)), (r - wn * 0.35, C), (r, C), *p.spur("head right", r, C, wn), *p.hook(r - wn, r, 300.0)])
    d = Bar.from_ends((nx + wn * 0.55, C), (r - wn * 0.5, -30.0), wd)
    right, left = meet(d, "right", Bar(r - 8.0, r), "left"), meet(d, "left", Bar(r - wn + 8.0, r), "left")
    g.polygon([(x, C), (d.right(C), C), right, (r - 8.0, left[1]), left, (d.left(y), y), (x, y)])
    G["Eng"] = g

    g = p.canvas()
    ux = L
    p.pillar(g, ux, ux + v, 150.0, C, head_spur="both", foot_spur="flat")
    p.pillar(g, W - ux - v, W - ux, 150.0, C, head_spur="both", foot_spur="flat")
    g.polygon([
        (ux, 174), (ux + v, 174), (ux + v, 128), (c, yh - ov),
        (W - ux - v, 128), (W - ux - v, 174), (W - ux, 174), (W - ux, 122),
        (c, -ov), (ux, 122),
    ])
    G["U"] = g

    g = p.canvas()
    p.zigzag(g, [OL + 10, c, OR - 10], [C, 0.0, C], [p.tl, p.tr], pick(58, 74))
    G["V"] = g

    g = p.canvas()
    wx = pick(42.0, 32.0)
    wl, wr = p.tl * 0.84, p.tr * 0.74
    p.zigzag(g, [wx, (wx + c) / 2, c, (c + W - wx) / 2, W - wx], [C, 0.0, C * 0.86, 0.0, C], [wl, wr, wl, wr], pick(48, 62))
    G["W"] = g

    g = p.canvas()
    xx = OL + 12
    w1 = level_width((xx, C), (W - xx, 0), p.tl)
    w2 = level_width((W - xx, C), (xx, 0), p.tr)
    g.polygon(p.slope((xx + w1 * 0.45, C), (W - xx - w1 * 0.45, 0), w1))
    g.polygon(p.slope((W - xx - w2 * 0.45, C), (xx + w2 * 0.45, 0), w2))
    G["X"] = g

    g = p.canvas()
    yx = OL + 10
    fork = C * 0.43
    w1 = level_width((yx + 28, C), (c, fork), p.tl)
    w2 = level_width((W - yx - 28, C), (c, fork), p.tr)
    left, right = Bar.from_ends((yx + w1 * 0.45, C), (c - 4, fork - 12), w1), Bar.from_ends((W - yx - w2 * 0.45, C), (c + 4, fork - 12), w2)
    stem, low = Bar(c - hv, c + hv), fork - 100
    g.polygon([
        (left.left(C), C), (left.right(C), C), meet(left, "right", right, "left"), (right.left(C), C), (right.right(C), C),
        meet(right, "right", stem, "right"), (c + hv, low), (c - hv, low), meet(left, "left", stem, "left"),
    ])
    p.pillar(g, c - hv, c + hv, 0.0, low + 40, head_spur="flat", foot_spur="both")
    G["Y"] = g

    return G
