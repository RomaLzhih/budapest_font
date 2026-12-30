"""Budapest upright capitals A-Z, Þ and Ŋ: the lowercase's cutter, and a low waist."""

from __future__ import annotations

from grandmono.budapest.kit import Cutter
from grandmono.budapest.lowercase import arm_and_leg, hook_nodes, open_round, s_curve, saltire, zed
from grandmono.drawing import GlyphCanvas
from grandmono.edges import Cap, add, cross_lines, level_width, sub, unit
from grandmono.metrics import StyleConfig

WAIST = 0.455  # height of the middle bar of B E F H, over the cap height


def one_outline(g: GlyphCanvas, xl, xr, w, top, vertex, ts) -> None:
    """M in one outline: two stems w wide, and two diagonals (ts thick) that meet in a flat vertex (x, y, width)."""
    x, y, flat = vertex
    a = level_width((xl, top), (x - flat / 2, y), ts[0])
    b = level_width((xr, top), (x + flat / 2, y), ts[1])
    a_dir, b_dir = (x - flat / 2 - xl, y - top), (x + flat / 2 - xr, y - top)  # which way the diagonals run
    notch = cross_lines((xl + a, top), a_dir, (xr - b, top), b_dir)[0]
    left = lambda px: (px, top + (px - xl) * a_dir[1] / a_dir[0])  # noqa: E731
    right = lambda px: (px, top + (px - xr) * b_dir[1] / b_dir[0])  # noqa: E731
    g.polygon([
        (xl, 0.0), (xl, top), (xl + a, top), notch, (xr - b, top), (xr, top), (xr, 0.0), (xr - w, 0.0),
        right(xr - w), (x + flat / 2, y), (x - flat / 2, y), left(xl + w), (xl + w, 0.0),
    ])


def build_uppercase(s: StyleConfig) -> dict[str, GlyphCanvas]:
    p = Cutter(s)
    pick = p.pick
    v, h = p.v * 1.04, p.h * 1.03  # capitals are a little heavier than the lowercase
    hv, t, thin, thick = v / 2, (v + h) / 2 * 1.01, v * 0.93, v * 0.97
    W, c, ov, C = p.W, p.c, p.ov, p.cap
    L, R = p.stem_x - 6, W - p.stem_x + 6
    OL, OR = p.round_x - 2, W - p.round_x + 2
    VL = p.v_x
    arm = W - 52  # right end of the arms of E F L
    x0 = L + hv  # bars and bowls start inside the stem
    half = h * 0.47  # half of a middle bar
    m = C * WAIST
    G: dict[str, GlyphCanvas] = {}

    g = p.canvas()
    y = C * pick(0.215, 0.200)
    p.zigzag(g, [VL, c, W - VL], [C, 0, C], [thin, thick], p.flat, flip=C)
    w1, w2 = (level_width((VL + 40, 0), (c, C), k) for k in (thin, thick))
    lean = (c - p.flat / 2 - VL) * y / C
    p.bar(g, VL + w1 / 2 + lean, W - VL - w2 / 2 - lean, y - half, y + half)
    G["A"] = g

    # B D P R: where a bowl stops being level, over its width
    def bowl(g, right, share, y0, y1):
        p.half_ring(g, x0, L + v + (right - L - v) * share, right, y0, y1, v, h)

    g = p.canvas()
    p.stem(g, L, L + v, 0, C)
    bowl(g, OR - 14, 0.40, m - half, C)
    bowl(g, OR - 2, 0.46, 0, m + half)
    G["B"] = g

    g = p.canvas()
    p.stem(g, L, L + v, 0, C)
    bowl(g, OR, 0.26, 0, C)
    G["D"] = g

    g = p.canvas()
    p.stem(g, L, L + v, 0, C)
    bowl(g, OR - 2, 0.42, C * pick(0.330, 0.310), C)
    G["P"] = g

    g = p.canvas()
    p.stem(g, L, L + v, 0, C)
    bowl(g, OR - 2, 0.42, C * pick(0.190, 0.175), C * pick(0.810, 0.825))
    G["Thorn"] = g

    g = p.canvas()
    y = C * pick(0.360, 0.340)
    p.stem(g, L, L + v, 0, C)
    bowl(g, OR - 8, 0.42, y, C)
    y += h / 2
    w = level_width((c - 10, y), (R, 0), thick)
    p.diagonal(g, (c + 4, y), (R - 8 - w * 0.42, 0), thick)
    G["R"] = g

    # C G O Q S
    g = p.canvas()
    open_round(p, g, OL + 4, OR - 18, -ov, C + ov, (1.04, 1.03))
    G["C"] = g

    g = p.canvas()
    x, y, mid = OR - 12, C * 0.420, C / 2
    outer, inner = p.tip("tr", x - 6, C + ov, True, h=h)
    p.band(
        g,
        [outer, (c + 20, C + ov, 180), (OL + 2, mid, -90), (c + 4, -ov, 0), (x, 196, 90), (x, y, 90)],
        [inner, (c + 18, C + ov - h, 180), (OL + 2 + v, mid, -90), (c + 6, h - ov, 0), (x - v, 200, 90), (x - v, y, 90)],
        fit=[(1, 1, t), (2, 2, t), (3, 3, t)],
    )
    p.bar(g, c + pick(8, 0), x - v / 2, y - h * 0.96, y)
    G["G"] = g

    g = p.canvas()
    p.ring(g, OL, OR, -ov, C + ov, v, h)
    G["O"] = g

    g = p.canvas()
    p.ring(g, OL, OR, -ov, C + ov, v, h)
    a, b = (c + 38, 176.0), (OR - pick(59, 84), -78.0)  # the tail crosses the ring and stops on its own flat foot
    d, w = unit(sub(b, a)), level_width(a, b, thick * 0.96) / 2
    n = (-d[1] * thick * 0.48, d[0] * thick * 0.48)
    p.quad(g, (b[0] - w, b[1]), (b[0] + w, b[1]), add(a, n), sub(a, n))
    G["Q"] = g

    g = p.canvas()
    s_curve(p, g, OL + 12, OR - 12, -ov, C + ov, v * 0.985, h, -14.0, 12.0, 1.0)
    G["S"] = g

    # E F L T Z
    for name in "EF":
        g = p.canvas()
        p.stem(g, L, L + v, 0, C)
        p.bar(g, x0, arm, C - h, C)
        p.bar(g, x0, arm - 46, m - half, m + half)
        if name == "E":
            p.bar(g, x0, arm, 0, h)
        G[name] = g

    g = p.canvas()
    p.stem(g, L + 14, L + 14 + v, 0, C)
    p.bar(g, x0 + 14, arm + 2, 0, h)
    G["L"] = g

    g = p.canvas()
    p.stem(g, c - hv, c + hv, 0, C - h * 0.4)
    p.bar(g, 44, W - 44, C - h, C)
    G["T"] = g

    g = p.canvas()
    zed(p, g, p.z_x - 8, W - p.z_x + 8, C, h, thick)
    G["Z"] = g

    # H I J K M N U
    g = p.canvas()
    p.stem(g, L, L + v, 0, C)
    p.stem(g, R - v, R, 0, C)
    p.bar(g, x0, W - x0, m - half, m + half)
    G["H"] = g

    g = p.canvas()
    reach = hv + pick(152, 136)
    p.stem(g, c - hv, c + hv, h / 2, C - h / 2)
    p.bar(g, c - reach, c + reach, 0, h)
    p.bar(g, c - reach, c + reach, C - h, C)
    G["I"] = g

    g = p.canvas()
    x = c + 108
    outer, inner = p.tip("bl", x - pick(290, 296), -ov, h=h)
    left = x - hv - pick(150, 136)
    roof = Cap((x - hv, C - h), [("L", (left, C - h)), ("L", (left, C)), ("L", (x + hv, C))])  # bar and stem are one outline
    p.band(
        g,
        [(*roof.end, -90), (x + hv, 190, -90), (x - 158, -ov, 180), outer],
        [(*roof.start, -90), (x - hv, 186, -90), (x - 164, h - ov, 180), inner],
        fit=[(1, 1, t)], head=roof,
    )
    g.center_x_in_cell()
    G["J"] = g

    g = p.canvas()
    p.stem(g, L, L + v, 0, C)
    arm_and_leg(p, g, L + v, pick(540.0, 548.0), pick(556.0, 562.0), C, 0.33, 0.38, 1.04)
    g.center_x_in_cell()
    G["K"] = g

    g = p.canvas()
    left, w = p.m_x - 1, v * pick(0.88, 0.76)
    k, low, flat = pick(1.0, 0.86), C * 0.20, p.flat * 0.80
    one_outline(g, left, W - left, w, C, (c, low, flat), (v * 0.80 * k, v * 0.74 * k))
    G["M"] = g

    g = p.canvas()
    left, w = L - 4, v * pick(0.90, 0.86)
    wd = level_width((left + 60, C), (W - left - 60, 0), v * pick(0.97, 0.92))
    r, d = W - left, (W - 2 * left - wd, -C)  # the direction of the diagonal
    at = lambda x, x0: (x, C + (x - x0) * d[1] / d[0])  # noqa: E731
    g.polygon([
        (left, 0.0), (left, C), (left + wd, C), at(r - w, left + wd), (r - w, C), (r, C),
        (r, 0.0), (r - wd, 0.0), at(left + w, left), (left + w, 0.0),
    ])
    G["N"] = g

    g = p.canvas()  # Ŋ: the right stem of N runs on into the hook of j
    inside = at(r - w * 0.6, left)
    g.polygon([
        (left, 0.0), (left, C), (left + wd, C), at(r - w, left + wd), (r - w, C), (r, C), (r, w), inside, at(left + w, left), (left + w, 0.0),
    ])
    one, two = hook_nodes(p, r, p.desc, c - 40, w)
    p.band(g, [(r, C - w, -90), *one], [(r - w, C - w, -90), *two], fit=[(1, 1, (w + p.h) / 2)])
    G["Eng"] = g

    g = p.canvas()
    y, w = 200.0, v * 0.96
    p.band(
        g,
        [(L, C, -90), (L, y, -90), (c, -ov, 0), (R, y, 90), (R, C, 90)],
        [(L + v, C, -90), (L + v, y, -90), (c, h - ov, 0), (R - w, y, 90), (R - w, C, 90)],
        fit=[(1, 1, t), (2, 2, t)],
    )
    G["U"] = g

    # V W X Y
    g = p.canvas()
    p.zigzag(g, [VL, c, W - VL], [C, 0, C], [thick, thin], p.flat * 1.05)
    G["V"] = g

    g = p.canvas()
    left = p.w_x
    q, t1, t2 = (W - 2 * left) * 0.262, thick * pick(0.86, 0.76), thin * pick(0.92, 0.78)
    p.zigzag(g, [left, left + q, c, W - left - q, W - left], [C, 0, C, 0, C], [t1, t2, t1, t2], p.flat * 0.84)
    G["W"] = g

    G["X"] = saltire(p, VL + 4, C, 4, 1.04)

    g = p.canvas()
    p.zigzag(g, [VL, c, W - VL], [C, 262.0, C], [thick, thin], v, foot=True)
    G["Y"] = g
    return G
