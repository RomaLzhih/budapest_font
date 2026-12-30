"""Uppercase letters (A-Z, Þ, Ŋ) of Grand Mono Copenhagen."""

from __future__ import annotations

from grandmono.copenhagen.kit import UncialKit, onward
from grandmono.copenhagen.lowercase import crook
from grandmono.drawing import GlyphCanvas
from grandmono.edges import cross_lines, level_width, sub
from grandmono.metrics import StyleConfig
from grandmono.nodes import Bar, backwards, contour, joined, mirrored, turned


def build_uppercase(s: StyleConfig) -> dict[str, GlyphCanvas]:
    p = UncialKit(s)
    pick = p.pick
    p.v, p.h = p.v * 1.04, p.h * 1.02
    p.r = p.v * 1.03
    v, h, hv = p.v, p.h, p.v * 0.5
    W, c, ov, C = p.W, p.c, p.ov, p.cap
    L, R = pick(88.0, 74.0), W - pick(88.0, 74.0)
    OL, OR = pick(44.0, 34.0), W - pick(44.0, 34.0)
    top, low, cy = C + ov, -ov, C * 0.50
    m = 381.5  # the middle of the bars of B E F H R: at 13 pt they fill the same two rows
    G: dict[str, GlyphCanvas] = {}

    # A : Signature curved-leg Uncial fairy-tale `A`!
    g = p.canvas()
    ax, apex = pick(44.0, 34.0), c - 18
    w2 = level_width((c + 10, top), (W - ax, 0), p.tl)
    right = Bar(apex, apex + 34 + w2 * 0.35, (W - ax - w2 - apex) / -top, top)
    knee, w = (ax + 68, 300.0), p.tr * 1.06
    heel = onward(-94, knee, (ax, 0.0)) + 180
    contour(g, [
        (ax, 0.0, (None, heel)), (*knee, 86), (apex, top, (onward(86, knee, (apex, top)), None)), (apex + 34 + w2 * 0.35, top), (W - ax, 0.0),
        *joined([(right.left(0), 0.0), (right.left(top), top)], backwards([(ax + w, 0.0, heel), (knee[0] + w, knee[1], 86), (c + 24, top - h * 1.12, 47)])),
    ])
    p.trace(g, [(ax + 100, C * 0.325, 8, h * 0.96), (right.left(C * 0.36) + 30, C * 0.36, 3, h * 0.96)], square=1.0)
    G["A"] = g

    # B D P R : the bowls grow out of the head and the foot of the stem
    xs = L + v
    head, foot = p.eaves(L, xs, top)[:2], p.wedge(L, xs, 0.0)[2:]
    spine = p.side(foot[-1], head[0])

    g = p.canvas()
    (one, white), (two, other) = p.half(xs, OR - 18, m - h / 2, top), p.half(xs, OR, 0.0, m + h / 2)
    contour(g, [*spine, head[1], *joined(one, two), foot[0]])
    contour(g, white, hole=True)
    contour(g, other, hole=True)
    G["B"] = g

    g = p.canvas()
    one, white = p.half(xs, OR + 8, 0.0, top)
    contour(g, [*spine, head[1], *one, foot[0]])
    contour(g, white, hole=True)
    G["D"] = g

    for name, xr, y0 in (("P", OR - 4, 308.0), ("R", OR - 12, m - h / 2)):
        g = p.canvas()
        one, white = p.half(xs, xr, y0, top)
        base = p.wedge(L, xs, 0.0)
        contour(g, [*spine, head[1], *one, *p.side((xs, y0), base[0]), *base[1:3]])
        contour(g, white, hole=True)
        G[name] = g
    p.leg(G["R"], c + pick(46.0, 44.0 if s.is_italic else 58.0), m - h / 2 + 8, OR + 24, v * 0.94, m - h / 2 + 6)

    g = p.canvas()
    y0, y1 = C * 0.215, C * 0.795
    (one, white), hat, base = p.half(xs, OR - 4, y0, y1), p.eaves(L, xs, top, 1.0, 0.8), p.wedge(L, xs, 0.0)
    contour(g, [*spine, *hat[1:], (xs, y1), *one, (xs, y0), *base[:3]])
    contour(g, white, hole=True)
    G["Thorn"] = g

    # E : Wide-open curved-back Uncial `E` with horizontal papercut eaves & bold center tongue!
    g = p.canvas()
    contour(g, [
        (OR + 2, top - 10, (None, 175)), (c - 10, top, 180, 1.02), (OL + 4, cy, -90, 1.02), (c - 6, low, 0), (OR + 8, 14, (9, None)),
        (OR + 2, 14 + h * 0.96, (None, 189)), (c - 2, low + h, 180, 1.01), (OL + 4 + p.r, cy, 90, 1.01), (c - 12, top - h, 0), (OR - 4, top - 10 - h * 0.96, (-5, None)),
    ])
    g.polygon([(OL + p.r * 0.45, m + h / 2), (OR - 26, m + h / 2), (OR - 38, m - h / 2), (OL + p.r * 0.45, m - h / 2)])
    G["E"] = g

    # C G O Q S
    end, foot = (OR - 10 - h * 0.78, C - 114), (OR - h * 0.68, 126)
    hood = [(*end, (None, onward(0, (c + 8, top - h), end) + 180)), (c + 8, top - h, 180), (OL + p.r, cy, -90)]

    g = p.canvas()
    p.band(
        g,
        [(OR - 10, C - 92, 134), (c + 12, top, 180), (OL, cy, -90), (c + 16, low, 0), (OR, 104, 44)],
        [(*end, onward(0, (c + 8, top - h), end) + 180), (c + 8, top - h, 180), (OL + p.r, cy, -90), (c + 20, low + h, 0), (*foot, onward(0, (c + 20, low + h), foot))],
    )
    G["C"] = g

    g = p.canvas()
    gx, gy = OR - 6, 308.0
    contour(g, [
        (OR - 10, C - 92, (None, 134), 1.01), (c + 12, top, 180, 1.01), (OL, cy, -90, 1.01), (c + 12, low, 0, 1.01), (gx, 172, (90, None)), (gx, gy), (c - 18, gy),
        (c - 18, gy - h), (gx - v, gy - h), (gx - v, 178, (None, -90)), (c + 18, low + h, 180), *backwards(hood),
    ])
    G["G"] = g

    g = p.canvas()
    p.ring(g, OL, OR, low, top, p.r, h)
    G["O"] = g

    # Q : the tail cuts through the foot of the bowl and lifts its tip
    g = p.canvas()
    p.ring(g, OL, OR, low, top, p.r, h)
    sole = -153.0  # it hangs in rows 3 and 4 below the line
    root, dip, tip = (c - 40, low + h + 68), (c + 130, sole + h + 20), (OR + 26, sole + h * 1.30 + 16)
    slope = onward(-66, root, dip)
    flat, under, heel = (c + 206, sole), (OR + 18, sole + h * 0.38), (c - 40 - v * 0.62, low + h + 40)
    side = (c + 20, sole + 73.0)
    contour(g, [
        (*root, (None, -66)), (*dip, slope), (*tip, (onward(slope, dip, tip), None)),
        (*under, (None, onward(0, flat, under) + 180)), (*flat, 180), (*side, onward(180, flat, side)), (*heel, (onward(onward(180, flat, side), side, heel), None)),
    ])
    G["Q"] = g

    G["S"] = p.papercut_s(OL + 8, OR - 8, low, top, v * 0.98, h)

    # F L T Z
    arm_r = W - pick(58.0, 48.0)

    # F : the beak runs on into a roof that rises like a banner
    g = p.canvas()
    beak, sag, end = p.beak(L, L + v, C), (L + v + 24, C + 4), (arm_r + 8, C + 34)
    lift = onward(0, sag, end)
    base = p.wedge(L, L + v, 0.0)
    contour(g, [
        beak[1], (*beak[2], (None, onward(180, sag, beak[2]) - 180)), (*sag, 0), (*end, (lift, None)),
        (end[0] + 9, end[1] - h * 0.92, (None, lift + 180)), (sag[0], sag[1] - h, (180, None)),
        *p.side((L + v, sag[1] - h), base[0]), *base[1:3], *p.side(base[-1], beak[0]),
    ])
    g.rect(L + hv, m - h * 0.5, arm_r - 58, m + h * 0.5)
    G["F"] = g

    g = p.canvas()
    xl, flat, end = L + 6, (c + 10, 0.0), (arm_r + 12, 34.0)
    contour(g, [
        *p.beak(xl, xl + v, C), (xl + v, h), (flat[0], h, (None, 0)), (end[0] - 16, end[1] + h * 0.94, (onward(0, flat, end), None)),
        (*end, (None, onward(0, flat, end) + 180)), (*flat, (180, None)), (xl, 0.0),
    ])
    G["L"] = g

    # T : sweeping Nordic Tivoli-eaves roof!
    g = p.canvas()
    tx, crest = pick(42.0, 34.0), top - h * 0.51
    p.stem(g, [(c - hv, crest), (c + hv, crest)], p.wedge(c - hv, c + hv, 0.0))
    p.trace(g, [(tx - 6, crest - 40, 17, h * 0.98), (c, crest, 0, h * 1.02), (W - tx + 6, crest - 40, -17, h * 0.98)], square=1.0)
    G["T"] = g

    g = p.canvas()
    p.zed(g, OL + 12, W - OL - 12, top)
    G["Z"] = g

    # M : Signature open double-arch castle Uncial `M`! Both arches spring from the pillar, in one outline.
    g = p.canvas()
    wm, ml = v * pick(0.78, 0.72), pick(40.0, 32.0)
    x0, valley = c - wm / 2, (c, C - 58)
    crown, inner = ((ml + c) / 2, top), ((ml + wm + x0) / 2, top - h)
    fork, dive = (x0, valley[1] - h * 0.66), onward(0, crown, valley)
    left = [
        (*valley, (180.0 - dive, dive + 180.0)), (*crown, 180), (ml, C * 0.44, -90), (ml + 8, 0.0, (onward(-90, (ml, C * 0.44), (ml + 8, 0.0)), None)),
        (ml + 8 + wm, 0.0, (None, onward(-90, (ml + wm, C * 0.44), (ml + 8 + wm, 0.0)) + 180)), (ml + wm, C * 0.44, 90), (*inner, 0), (*fork, (onward(0, inner, fork), None)),
    ]
    base = p.wedge(x0, c + wm / 2, 0.0)
    contour(g, [*left, base[-1], base[-2], base[1], base[0], *backwards(mirrored(left, c))[:-1]])
    G["M"] = g

    # H : storybook arched-bridge crossbar!
    g = p.canvas()
    p.stem(g, p.beak(L, L + v, C), p.wedge(L, L + v, 0.0))
    p.stem(g, p.beak(R - v, R, C), p.wedge(R - v, R, 0.0))
    p.trace(g, [(L + hv, m - 24, 14, h * 0.96), (c, m, 0, h * 0.98), (R - hv, m - 24, -14, h * 0.96)], square=1.0)
    G["H"] = g

    g = p.canvas()
    p.stem(g, p.eaves(c - hv, c + hv, top, 1.5, 1.5), p.wedge(c - hv, c + hv, 0.0, 1.5))
    G["I"] = g

    g = p.canvas()
    jx, end, base = R - 8, (OL + 14 + h * 0.68, 116), (c - 2, low + h)
    contour(g, [
        *p.eaves(jx - v, jx, top), (jx, 198, -90, 1.01), (c - 6, low, 180, 1.01), (OL + 14, 92, (136, None)),
        (*end, (None, onward(180, base, end) - 180)), (*base, 0), (jx - v, 198, 90),
    ])
    G["J"] = g

    g = p.canvas()
    p.stem(g, p.beak(L, L + v, C), p.wedge(L, L + v, 0.0))
    ky = C * 0.46
    arm = Bar.between((L + hv, ky - 10), (OR - pick(18, 40), C), p.tr * 1.04)  # its corner stays inside the cell
    g.polygon([(arm.left(top), top), (arm.right(top), top), (arm.right(ky + 24), ky + 24), (arm.left(ky + 24), ky + 24)])
    x = L + v * 1.62
    y = arm.y0 + (x - arm.xr) / arm.slope
    p.leg(g, x, y, OR + 24, v * 0.95, y - 28)
    G["K"] = g

    # N : the diagonal runs from the beak into the corner of the right stem
    g = p.canvas()
    t = p.tr * 1.08
    beak, xr = p.beak(L, L + t, C), W - L
    edge = beak[-1]
    slope = (edge[0] - xr) / edge[1]
    wd = p.tl * 0.96 * (1 + slope * slope) ** 0.5
    d = Bar(xr - wd, xr, slope)
    base, hat = p.wedge(L, L + t, 0.0), p.eaves(xr - t, xr, top)
    y1, y2 = (xr - t - d.xr) / slope, (L + t - d.xl) / slope
    contour(g, [
        *beak, (xr - t, y1), *hat, (xr, 0.0), (xr - wd, 0.0), (L + t, y2), *base,
    ])
    G["N"] = g

    # Ŋ : its right stem runs on into the hook of j, and the diagonal into that stem
    g = p.canvas()
    d = Bar(xr - t * 0.5 - wd, xr - t * 0.5, slope)
    y0, y1, y2 = ((x - e) / slope for x, e in ((xr - t, d.xl), (xr - t, d.xr), (L + t, d.xl)))
    beak = p.beak(L, L + t, C)
    contour(g, [*beak[:-1], (d.right(beak[-1][1]), beak[-1][1]), (xr - t, y1), *hat, *crook(p, xr - t, xr, c - 84), (xr - t, y0), (L + t, y2), *base])
    G["Eng"] = g

    g = p.canvas()
    xl = W - L - t
    p.stem(g, p.beak(xl, W - L, C, 0.8), p.toe(xl, W - L, 0.0))
    over, under = (turned(e, c, 0.0) for e in p.climb(W - xl, (c + 12, -low), (c + 12, -low - h), 52.0, 96.0, v * pick(0.50, 0.46)))
    contour(g, [*over, (L, 232, 90), *p.beak(L, L + v, C), (L + v, 236, -90), *under])
    G["U"] = g

    g = p.canvas()
    p.zigzag(g, [OL + 8, c, OR - 8], [top, 0.0, top], [p.tl, p.tr], pick(36, 48))
    G["V"] = g

    g = p.canvas()
    wx = pick(38.0, 28.0)
    wl, wr = p.tl * 0.84, p.tr * 0.92
    p.zigzag(g, [wx, (wx + c) * 0.5, c, (c + W - wx) * 0.5, W - wx], [top, 0.0, C * 0.88, 0.0, top], [wl, wr, wl, wr], pick(30, 40))
    G["W"] = g

    g = p.canvas()
    xx = OL + 14
    for x0, x1, t in ((xx, W - xx, p.tl), (W - xx, xx, p.tr)):
        w = level_width((x0, top), (x1, 0), t)
        side = 1 if x1 > x0 else -1
        b = Bar.from_ends((x0 + side * w * 0.45, top), (x1 - side * w * 0.45, 0), w)
        g.polygon([(b.left(top), top), (b.right(top), top), (b.right(0), 0), (b.left(0), 0)])
    G["X"] = g

    g = p.canvas()
    yx, fork = OL + 26, C * 0.44
    w1, w2 = level_width((yx + 4, top), (c, fork), p.tl), level_width((W - yx - 4, top), (c, fork), p.tr)
    a, b = (yx + w1, top), (W - yx - w2, top)
    crotch = cross_lines(a, sub((c + hv, fork), a), b, sub((c - hv, fork), b))[0]
    contour(g, [(yx, top), a, crotch, b, (W - yx, top), (c + hv, fork), *p.wedge(c - hv, c + hv, 0.0), (c - hv, fork)])
    G["Y"] = g

    if s.is_italic:
        for glyph in G.values():
            glyph.shear(s.italic_angle, C * 0.44)
    return G
