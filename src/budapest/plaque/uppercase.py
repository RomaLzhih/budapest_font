"""Plaque upright capitals A-Z."""

from __future__ import annotations

from budapest.drawing import GlyphCanvas
from budapest.metrics import StyleConfig
from budapest.plaque.kit import FINE, SPURS, Corners, Graver, add, level_width, slab, spur, sub, unit
from budapest.plaque.lowercase import arm_and_leg, open_round, s_curve, saltire, zed

WAIST = 0.510  # height of the middle bar of B E F, over the cap height
LEFT_SPUR, RIGHT_SPUR = (spur(), None), (None, spur())  # as a stem's end: left or right corner; as a bar's: lower or upper


def build_uppercase(s: StyleConfig) -> dict[str, GlyphCanvas]:
    p = Graver(s)
    pick = p.pick
    v, h = p.v * 1.04, p.h * 1.03  # capitals are a little heavier than the lowercase
    hv, t, thin, thick = v / 2, (v + h) / 2 * 1.01, v * 0.93, v * 0.97
    W, c, ov, C = p.W, p.c, p.ov, p.cap
    L, R = p.stem_x - 6, W - p.stem_x + 6
    OL, OR = p.round_x - 2, W - p.round_x + 2
    VL = p.v_x - 2
    arm = W - 55.5  # right end of the arms of E F L
    x0 = L + hv  # bars and bowls start inside the stem
    half = h * 0.47  # half of a middle bar
    G: dict[str, GlyphCanvas] = {}

    g = p.canvas()
    y = C * pick(0.270, 0.245)
    p.zigzag(g, [VL, c, W - VL], [C, 0, C], [thin, thick], p.flat, (SPURS, SPURS), flip=C)
    w1, w2 = (level_width((VL + 40, 0), (c, C), k) for k in (thin, thick))
    lean = (c - p.flat / 2 - VL) * y / C
    p.bar(g, VL + w1 / 2 + lean, W - VL - w2 / 2 - lean, y - half, y + half)
    G["A"] = g

    # B D P R: where a bowl stops being level, over its width
    def bowl(g, right, share, y0, y1):
        p.half_ring(g, x0, L + v + (right - L - v) * share, right, y0, y1, v, h)

    m = C * WAIST
    g = p.canvas()
    p.stem(g, L, L + v, 0, C, LEFT_SPUR, LEFT_SPUR)
    bowl(g, OR - pick(27.5, 25.0), 0.42, m - half, C)
    bowl(g, OR - 2, 0.42, 0, m + half)
    G["B"] = g

    g = p.canvas()
    p.stem(g, L, L + v, 0, C, LEFT_SPUR, LEFT_SPUR)
    bowl(g, OR, 0.26, 0, C)
    G["D"] = g

    g = p.canvas()
    p.stem(g, L, L + v, 0, C, SPURS, LEFT_SPUR)
    bowl(g, OR - 2, 0.44, C * pick(0.400, 0.375), C)
    G["P"] = g

    g = p.canvas()
    y = C * pick(0.430, 0.405)
    p.stem(g, L, L + v, 0, C, SPURS, LEFT_SPUR)
    bowl(g, OR - 10, 0.44, y, C)
    y += h / 2
    w = level_width((c, y), (R, 0), thick)
    p.diagonal(g, (c - 6, y), (R - 10 - w * 0.42, 0), thick, None, SPURS)
    G["R"] = g

    # C G O Q S
    g = p.canvas()
    open_round(p, g, OL + 2, OR - 6, -ov, C + ov, pick(127.0, 137.0), (1.04, 1.03), 1.07)
    G["C"] = g

    g = p.canvas()
    x, y, mid = OR - 14, C * (WAIST - 0.065), C / 2
    outer, inner = p.end("tr", x - 8, C + ov - pick(125.0, 135.0), True, 1.07)
    p.band(
        g,
        [outer, (c + 6, C + ov, 180), (OL + 2, mid, -90), (c + 4, -ov, 0), (x, 200, 90), (x, y - 6, 90)],
        [inner, (c + 6, C + ov - h, 180), (OL + 2 + v, mid, -90), (c + 8, h - ov, 0), (x - v, 204, 90), (x - v, y - 6, 90)],
        fit=[(1, 1, t), (2, 2, t), (3, 3, t)], spur_start=2,
    )
    p.bar(g, c + pick(8, 0), x, y - h * 0.96, y, SPURS, RIGHT_SPUR)
    G["G"] = g

    g = p.canvas()
    p.ring(g, OL, OR, -ov, C + ov, v, h)
    G["O"] = g

    g = p.canvas()
    p.ring(g, OL, OR, -ov, C + ov, v, h)
    a, b = (c + 38, 176.0), (OR - pick(59, 84), -78.0)  # the tail crosses the ring and stops on its own flat foot
    d, w = unit(sub(b, a)), level_width(a, b, thick * 0.96) / 2
    n = (-d[1] * thick * 0.48, d[0] * thick * 0.48)
    p.quad(g, (b[0] - w, b[1]), (b[0] + w, b[1]), add(a, n), sub(a, n), spur(), spur())
    G["Q"] = g

    g = p.canvas()
    s_curve(p, g, OL + 12, OR - 12, -ov, C + ov, v * 0.985, h, -19.0, 10.0, pick(123.0, 133.0), 1.0, 1.07)
    G["S"] = g

    # E F L T Z
    for name in "EF":
        g = p.canvas()
        p.stem(g, L, L + v, 0, C, LEFT_SPUR if name == "E" else SPURS, LEFT_SPUR)
        p.bar(g, x0, arm, C - h, C, None, LEFT_SPUR)
        p.bar(g, x0, arm - 66, m - half, m + half, None, SPURS)
        if name == "E":
            p.bar(g, x0, arm + 4, 0, h, None, RIGHT_SPUR)
        G[name] = g

    g = p.canvas()
    p.stem(g, L + 14, L + 14 + v, 0, C, LEFT_SPUR, SPURS)
    p.bar(g, x0 + 14, arm + 2, 0, h, None, RIGHT_SPUR)
    G["L"] = g

    g = p.canvas()
    p.stem(g, c - hv, c + hv, 0, C - h * 0.4, SPURS)
    p.bar(g, 49, W - 49, C - h, C, LEFT_SPUR, LEFT_SPUR)
    G["T"] = g

    g = p.canvas()
    zed(p, g, p.z_x - 8, W - p.z_x + 8, C, h, thick)
    G["Z"] = g

    # H I J K M N U
    g = p.canvas()
    p.stem(g, L, L + v, 0, C, SPURS, SPURS)
    p.stem(g, R - v, R, 0, C, SPURS, SPURS)
    p.bar(g, x0, W - x0, C / 2 - half, C / 2 + half)
    G["H"] = g

    g = p.canvas()
    reach = slab(pick(162, 146))
    p.stem(g, c - hv, c + hv, 0, C, (reach, reach), (reach, reach))
    G["I"] = g

    g = p.canvas()
    x = c + 114
    outer, inner = p.end("bl", x - pick(314, 318), pick(78.0, 88.0), False, 1.05)
    p.band(
        g,
        [(x + hv, C, -90), (x + hv, 204, -90), (x - 158, -ov, 180), outer],
        [(x - hv, C, -90), (x - hv, 200, -90), (x - 166, h - ov, 180), inner],
        fit=[(1, 1, t)], head=Corners((spur(), slab(pick(160, 146)))), spur_end=2,
    )
    g.center_x_in_cell()
    G["J"] = g

    g = p.canvas()
    p.stem(g, L, L + v, 0, C, SPURS, SPURS)
    arm_and_leg(p, g, L + v, pick(597.0, 602.0), pick(611.0, 616.0), C, 0.37, 0.40, 1.04)
    g.center_x_in_cell()
    G["K"] = g

    g = p.canvas()
    left, w = p.m_x - 1, v * pick(0.88, 0.80)
    p.stem(g, left, left + w, 0, C, FINE, (FINE[0], None))
    p.stem(g, W - left - w, W - left, 0, C, FINE, (None, FINE[1]))
    k = pick(1.0, 0.90)
    p.zigzag(g, [left + w * 0.12, c, W - left - w * 0.12], [C, C * 0.20, C], [v * 0.80 * k, v * 0.74 * k], p.flat * 0.80)
    G["M"] = g

    g = p.canvas()
    left, w = L - 4, v * pick(0.90, 0.86)
    wd = level_width((left + 60, C), (W - left - 60, 0), v * pick(0.97, 0.92))
    p.stem(g, left, left + w, 0, C, SPURS, LEFT_SPUR)
    p.stem(g, W - left - w, W - left, 0, C, None, SPURS)
    p.quad(g, (W - left - wd, 0), (W - left, 0), (left + wd, C), (left, C))
    G["N"] = g

    g = p.canvas()
    y, w = 214.0, v * 0.96
    p.band(
        g,
        [(L, C, -90), (L, y, -90), (c, -ov, 0), (R, y, 90), (R, C, 90)],
        [(L + v, C, -90), (L + v, y, -90), (c, h - ov, 0), (R - w, y, 90), (R - w, C, 90)],
        fit=[(1, 1, t), (2, 2, t)], head=SPURS, foot=SPURS,
    )
    G["U"] = g

    # V W X Y
    g = p.canvas()
    p.zigzag(g, [VL, c, W - VL], [C, 0, C], [thick, thin], p.flat * 1.05, (SPURS, SPURS))
    G["V"] = g

    g = p.canvas()
    left = p.w_x
    q, t1, t2 = (W - 2 * left) * 0.262, thick * pick(0.86, 0.76), thin * pick(0.92, 0.78)
    p.zigzag(g, [left, left + q, c, W - left - q, W - left], [C, 0, C, 0, C], [t1, t2, t1, t2], p.flat * 0.84, (FINE, FINE))
    G["W"] = g

    G["X"] = saltire(p, VL + 4, C, 4, 1.04)

    g = p.canvas()
    p.zigzag(g, [VL, c, W - VL], [C, 290.0, C], [thick, thin], v, (SPURS, SPURS), foot=SPURS)
    G["Y"] = g
    return G
