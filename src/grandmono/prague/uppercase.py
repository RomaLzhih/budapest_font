"""Prague upright capitals A-Z, Þ and Ŋ: inscriptional shapes on wedges."""

from __future__ import annotations

from grandmono.drawing import GlyphCanvas
from grandmono.edges import Cap, edge, level_width, outline, reverse
from grandmono.metrics import StyleConfig
from grandmono.prague.kit import OVAL, Chisel
from grandmono.prague.lowercase import double_vee, hook_nodes, leg, legs, limbs, s_curve, vee, zed


def build_uppercase(s: StyleConfig) -> dict[str, GlyphCanvas]:
    p = Chisel(s)
    pick = p.pick
    p.v, p.h = p.v * 1.04, p.h * 1.02  # capitals are a little heavier than the lowercase
    p.tl, p.tr, p.H = p.tl * 1.03, p.tr * 1.02, p.H * 1.04
    v, h, hv = p.v, p.h, p.v / 2
    W, c, ov, C, e = p.W, p.c, p.ov, p.cap, p.e
    L, R = pick(82.0, 68.0), W - pick(82.0, 68.0)
    OL, OR = pick(44.0, 36.0), W - pick(44.0, 36.0)
    er = e * 0.94  # reach of the wedges at the cell's edge
    b, arm = p.bar_h, W - pick(56.0, 50.0)
    x0 = L + hv  # bars and bowls start inside the stem
    d, lift = p.lean
    G: dict[str, GlyphCanvas] = {}

    def post(g, x, foot=(1, 1), head=(1, 1), w=v, inner=0.80):
        """A stem at x with wedges: the share of the reach on its (left, right) side."""
        p.post(
            g, x, x + w, p.foot(x, x + w, 0.0, er * foot[0], er * foot[1]),
            p.crown(x, x + w, C, er * head[0], er * head[1]),
        )

    def beaks(g, x, y, up, reach, size):
        """The wedge at the end of an arm: it hangs from the top arm, stands on the bottom one."""
        k = 1 if up else -1
        g.polygon([(x - reach, y), (x - 1, y), (x + 7, y + k * size), (x + 7 - pick(15, 19), y + k * size), (x - reach, y)])

    def bowl(g, right, y0, y1, share=0.30, top=h, low=h):
        """The bowl of B D P R: level out of the stem, a hard shoulder above, round below; heavy at the upper right."""
        xm, m = L + v + (right - L - v) * share, (y0 + y1) / 2
        one = [(x0, y1, 0), (xm + 14, y1, 0, 1.12), (right, m + lift * 0.2, -90), (xm, y0, 180), (x0, y0, 180)]
        two = [(x0, y1 - top, 0), (xm - d * 0.4, y1 - top, 0, 1.04), (right - v * 1.02, m - lift * 0.5, -90, 1.06), (xm + d * 0.2, y0 + low, 180), (x0, y0 + low, 180)]
        i0, inner = reverse((two[0][:2], edge(two, OVAL)))
        outline(g, one[0][:2], edge(one, OVAL) + [("L", i0)] + inner)

    # A
    g = p.canvas()
    x, flat, t1, t2 = pick(74.0, 62.0), pick(54.0, 72.0), p.tr, p.tl * 1.02
    xs, ys = [x, c - 6, W - x], [0.0, C, 0.0]
    p.zigzag(g, xs, [C, 0.0, C], [t1, t2], flat, flip=C)
    (ta, a, w1), (tb, bq, w2) = legs(p, xs, ys, [t1, t2], flat)
    k = pick(26.0, 20.0)  # the apex starts with a small flag
    g.polygon([(xs[1] - flat / 2 - k, C), (xs[1], C), (xs[1], C - 62), (xs[1] - flat / 2 - 14, C - 50), (xs[1] - flat / 2 - k, C - p.T)])
    p.foot_on(g, a, ta, w1, pick(42, 32), pick(34, 26))
    p.foot_on(g, bq, tb, w2, pick(34, 26), pick(42, 32))
    y = C * pick(0.285, 0.265)
    k = lambda u, l: l[0] + (u[0] - l[0]) * y / C  # noqa: E731
    g.rect(k(ta, a), y - b / 2, k(tb, bq), y + b / 2)
    G["A"] = g

    m = C * 0.520
    g = p.canvas()
    post(g, L, (1, 0), (1, 0))
    bowl(g, OR - pick(40, 32), m - b / 2, C, 0.34, low=b)
    bowl(g, OR - 6, 0, m + b / 2, 0.38, top=b)
    G["B"] = g

    g = p.canvas()
    post(g, L, (1, 0), (1, 0))
    bowl(g, OR, 0, C, 0.22)
    G["D"] = g

    g = p.canvas()
    post(g, L, (1, 0.95), (1, 0))
    bowl(g, OR - 14, C * pick(0.415, 0.390), C, 0.36)
    G["P"] = g

    g = p.canvas()
    post(g, L, (1, 0.95), (1, 0.95))
    bowl(g, OR - 14, C * pick(0.215, 0.200), C * pick(0.785, 0.800), 0.36)
    G["Thorn"] = g

    g = p.canvas()
    y = C * pick(0.450, 0.425)
    post(g, L, (1, 0.72), (1, 0))
    bowl(g, OR - 28, y, C, 0.36)
    leg(p, g, (c - 6, y + h * 0.5), OR + pick(13, 6), ((W, y + h * 0.5), (0, y + h * 0.5)), p.tl)
    G["R"] = g

    # C G O Q S
    mid = C / 2
    g = p.canvas()
    top, low = p.beak("tr", OR - 26, C + ov, True, size=1.95, drop=40.0), p.point("br", OR - 6, -ov, 96.0, h * 0.62)
    p.band(
        g,
        [top[0], (c + 14, C + ov, 180), (OL, mid - 4, -90), (c + 30, -ov, 0), low[0]],
        [top[1], (c - 6, C + ov - h, 180), (OL + v * 1.04, mid + lift, -90), (c + 48, h - ov, 0), low[1]],
        square=OVAL * 1.03,
    )
    G["C"] = g

    g = p.canvas()
    x, y = OR - 22, C * 0.440
    top = p.beak("tr", OR - 30, C + ov, True, size=1.90, drop=40.0)
    p.band(
        g,
        [top[0], (c + 10, C + ov, 180), (OL, mid - 4, -90), (c + 6, -ov, 0), (x, 66, 27)],
        [top[1], (c - 10, C + ov - h, 180), (OL + v * 1.04, mid + lift, -90), (c + 26, h - ov, 0), (x - v * 0.5, 126, 30)],
        square=OVAL * 1.03,
    )
    p.post(g, x - v, x, [(x - v, 60.0), (x, 66.0)], p.crown(x - v, x, y, pick(96, 80), pick(30, 22), H=p.H * 0.9))
    G["G"] = g

    g = p.canvas()
    p.leaning(g, OL, OR, -ov, C + ov, square=OVAL * 1.02)
    G["O"] = g

    g = p.canvas()
    p.leaning(g, OL, OR, -ov, C + ov, square=OVAL * 1.02)
    a, tip = (c - 8, 64.0), (OR + pick(13, 5), -112.0)  # the tail: a stroke that swells and runs out in a point
    p.band(
        g,
        [(a[0] - 34, a[1] - 14, -16), (c + 104, 6, -30), (tip[0], tip[1] + p.T, -17)],
        [(a[0] - 26, a[1] - 62, -22), (c + 96, -82, -32), (tip[0] - 4, tip[1], -8)],
        square=1.0,
    )
    G["Q"] = g

    G["S"] = s_curve(p, OL + 22, OR - 20, -ov, C + ov, v * 0.99, h, 1.80)

    # E F L T Z
    size = pick(118.0, 122.0)  # how far a beak hangs or stands
    for name in "EF":
        g = p.canvas()
        post(g, L, (1, 0) if name == "E" else (1, 0.95), (1, 0))
        g.rect(x0, C - b, arm - 8, C)
        beaks(g, arm - 7, C, False, pick(66, 58), size + 24)
        g.rect(x0, m - b / 2, arm - 74, m + b / 2)
        x, k = arm - 74, pick(34.0, 28.0)  # the middle arm ends in a wedge both ways
        g.polygon([(x - 34, m - b / 2), (x - 34, m + b / 2), (x, m + b / 2 + k), (x, m - b / 2 - k)])
        if name == "E":
            g.rect(x0, 0, arm + 2, b)
            beaks(g, arm + 3, 0, True, pick(74, 64), size + 38)
        G[name] = g

    g = p.canvas()
    post(g, L + 10, (1, 0), (1, 0.9))
    g.rect(x0 + 10, 0, arm - 2, b)
    beaks(g, arm - 1, 0, True, pick(76, 66), size + 46)
    G["L"] = g

    g = p.canvas()
    x, r = c - hv, pick(248.0, 254.0)
    p.post(g, x, x + v, p.foot(x, x + v, 0, pick(70, 56), pick(70, 56)), [(x + v, C - b * 0.5), (x, C - b * 0.5)])
    g.rect(c - r + 8, C - b, c + r - 8, C)
    beaks(g, c + r - 7, C, False, pick(62, 54), size + 14)
    left = p.canvas()
    beaks(left, c + r - 7, C, False, pick(62, 54), size + 14)
    left.scale(-1.0, 1.0, c, 0.0)
    for contour in left.contours:
        g.add_contour(contour)
    G["T"] = g

    G["Z"] = zed(p, C, pick(68.0, 58.0))

    # H I J K M N U
    g = p.canvas()
    post(g, L, (1, 0.80), (1, 0.80))
    post(g, R - v, (0.80, 1), (0.80, 1))
    g.rect(x0, m - b / 2, W - x0, m + b / 2)
    G["H"] = g

    g = p.canvas()
    r = pick(158.0, 136.0)
    p.post(g, c - hv, c + hv, p.foot(c - hv, c + hv, 0, r, r, T=p.blade), p.crown(c - hv, c + hv, C, r, r, T=p.blade))
    G["I"] = g

    g = p.canvas()
    x = c + 96
    head = p.crown(x - hv, x + hv, C, pick(150, 130), pick(40, 30), T=p.blade)
    tip = p.beak("bl", x - pick(286, 284), -ov, size=1.60, drop=30.0)
    p.band(
        g,
        [(x + hv, C - p.H, -90), (x + hv, 208, -90), (x - 136, -ov, 180), tip[0]],
        [(x - hv, C - p.H, -90), (x - hv, 222, -90), (x - 160, h - ov, 180), tip[1]],
        head=Cap.around(head), square=OVAL * 1.03,
    )
    g.center_x_in_cell()
    G["J"] = g

    g = p.canvas()
    post(g, L, (1, 0.66), (1, 0.66))
    limbs(p, g, L + v, R + pick(8, 4), OR + pick(13, 4), C, 0.40, 0.33)
    G["K"] = g

    g = p.canvas()
    left, w1, w2, out = pick(50.0, 42.0), v * pick(0.72, 0.66), v * pick(0.90, 0.76), pick(20.0, 16.0)
    H = p.H * 0.84
    p.post(g, left, left + w1, p.foot(left, left + w1, 0, out, pick(24, 16), H), [(left + w1, C), (left, C)])
    p.post(g, W - left - w2, W - left, p.foot(W - left - w2, W - left, 0, pick(24, 16), out, H), [(W - left, C), (W - left - w2, C)])
    p.zigzag(g, [left + 4, c - 4, W - left - 4], [C, C * 0.215, C], [p.tl * pick(0.84, 0.74), p.tr * pick(0.96, 0.86)], pick(50.0, 62.0))
    g.polygon([(left - out, C), (left + w1, C), (left + w1, C - H), (left, C - H), (left - out, C - p.T)])
    g.polygon([(W - left + out, C), (W - left - w2, C), (W - left - w2, C - H), (W - left, C - H), (W - left + out, C - p.T)])
    G["M"] = g

    g = p.canvas()
    left, w = L - pick(2, 0), v * pick(0.76, 0.72)
    p.post(g, left, left + w, p.foot(left, left + w, 0, er, er * 0.70), [(left + w, C - 20), (left, C - 20)])
    p.post(g, W - left - w, W - left, [(W - left - w, 40.0), (W - left, 0.0)], p.crown(W - left - w, W - left, C, er * 0.70, er))
    k = level_width((left + 50, C), (W - left - 50, 0), p.tl * 0.98)
    g.polygon([(left - pick(10, 6), C), (left - pick(10, 6) + k, C), (W - left, 0.0), (W - left - k, 0.0)])
    g.polygon([(left - er, C), (left + 20, C), (left + 20, C - p.H * 1.05), (left, C - p.H * 1.05), (left - er, C - p.T)])
    G["N"] = g

    g = p.canvas()  # Ŋ: the right stem of N runs on into the hook of j
    r = W - left
    p.post(g, left, left + w, p.foot(left, left + w, 0, er, er * 0.70), [(left + w, C - 20), (left, C - 20)])
    head = p.crown(r - w, r, C, er * 0.70, er)
    one, two = hook_nodes(p, r, c - pick(40, 48), w)
    p.band(g, [(r, C - p.H, -90), *one], [(r - w, C - p.H, -90), *two], head=Cap.around(head))
    x0, low = left - pick(10, 6), -36.0  # the diagonal runs into it a little below the line
    a, b = (x0, C), (r - w, low)
    k, side = level_width(a, b, p.tl * 0.98), lambda x, x1: (x, C - (x - x1) * (C - low) / (r - w - x0))  # noqa: E731
    g.polygon([a, (x0 + k, C), side(r - 6, x0 + k), (r - 6, low), side(r - w * 0.75, x0)])
    g.polygon([(left - er, C), (left + 20, C), (left + 20, C - p.H * 1.05), (left, C - p.H * 1.05), (left - er, C - p.T)])
    G["Eng"] = g

    g = p.canvas()
    y, w = 214.0, v * pick(0.80, 0.76)
    headL, headR = p.crown(L, L + v, C, er, er * 0.80), p.crown(R - w, R, C, er * 0.80, er)
    p.band(
        g,
        [(L, C - p.H, -90), (L, y - 8, -90), (c + 4, -ov, 0), (R, y + 10, 90), (R, C - p.H, 90)],
        [(L + v, C - p.H, -90), (L + v, y + 14, -90), (c + 22, h - ov, 0), (R - w, y, 90), (R - w, C - p.H, 90)],
        head=Cap.around(headL), foot=Cap.around(headR), square=OVAL * 1.04,
    )
    G["U"] = g

    # V W X Y
    G["V"] = vee(p, C, pick(68.0, 58.0), pick(38.0, 30.0))
    G["W"] = double_vee(p, C)

    g = p.canvas()
    x = pick(80.0, 68.0)
    a, q = ((x + p.tl * 0.55, C), (W - x - p.tl * 0.55 + 6, 0.0)), ((W - x - p.tr * 0.58, C), (x + p.tr * 0.58, 0.0))
    wa, wb = level_width(*a, p.tl), level_width(*q, p.tr)
    g.polygon(p.slope(*a, wa))
    g.polygon(p.slope(*q, wb))
    out, inn = pick(46, 36), pick(28, 20)
    p.head_on(g, *a, wa, out, inn)
    p.foot_on(g, *reversed(a), wa, inn, out)
    p.head_on(g, *q, wb, inn, out)
    p.foot_on(g, *reversed(q), wb, out, inn)
    g.center_x_in_cell()
    G["X"] = g

    g = p.canvas()
    x, y = pick(70.0, 60.0), C * 0.42
    xs, ys, ts = [x, c + 4, W - x], [C, y, C], [p.tl, p.tr]
    p.zigzag(g, xs, ys, ts, v, foot=True)
    a, q = legs(p, xs, ys, ts, v)
    p.head_on(g, *a, pick(38, 30), pick(30, 22))
    p.head_on(g, *q, pick(30, 22), pick(38, 30))
    p.post(g, c + 4 - hv, c + 4 + hv, p.foot(c + 4 - hv, c + 4 + hv, 0, pick(70, 56), pick(70, 56)), [(c + 4 + hv, y - 60), (c + 4 - hv, y - 60)])
    G["Y"] = g
    return G
