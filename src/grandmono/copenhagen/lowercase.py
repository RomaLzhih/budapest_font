"""Lowercase letters (a-z, þ ð ŋ, dotless i, g.ss03) of Grand Mono Copenhagen."""

from __future__ import annotations

import math

from grandmono.copenhagen.kit import UncialKit, crossing, onward
from grandmono.drawing import GlyphCanvas
from grandmono.edges import level_width
from grandmono.metrics import StyleConfig
from grandmono.nodes import Bar, backwards, contour, joined, meet, slanting_bar, turned


def crook(p: UncialKit, xl: float, xr: float, x: float) -> list[tuple]:
    """A stem that swings to the left below the line as far as x, from its right edge around to its left one."""
    low, h, m = p.desc, p.h, (x + xr) / 2 - 12.0
    end, floor = (x + h * 0.62, low + 98), (m + 4, low + h)
    return [
        (xr, low + 158, -90, 1.01), (m, low, 180, 1.01), (x, low + 76, (138, None)),
        (*end, (None, onward(180, floor, end) - 180)), (*floor, 0), (xl, low + 162, 90),
    ]


def build_lowercase(s: StyleConfig) -> dict[str, GlyphCanvas]:
    p = UncialKit(s)
    v, h, hv, pick = p.v, p.h, p.v * 0.5, p.pick
    W, c, xh, asc, desc, ov = p.W, p.c, p.xh, p.asc, p.desc, p.ov
    S, SR, O, OR = p.S, p.SR, p.O, p.OR
    yt, yb, cy, crest = xh + ov, -ov, xh * 0.50, asc + ov
    G: dict[str, GlyphCanvas] = {}

    # a : Iconic Uncial curved-spine `a` (sweeping single-story Uncial `a` in Italic!)
    g = p.canvas()
    if s.is_italic:
        xr = SR + 4
        p.stem(g, [(xr - v, xh + 7.0), (xr, xh - 6.0)], p.toe(xr - v, xr, 0.0, heel=0.0), waist=False)
        p.bowl(g, xr - v, O)
    else:
        xr = SR + 6
        xf = xr - 8  # the spine leans a little: its foot stands further to the left
        (xt, y), *foot, (xi, _) = p.toe(xf - v, xf, 0.0, heel=0.0)
        end, top, side = (O + 32 + h * 0.72, yt - max(76.0, h + 4.0)), (c + 10, yt - h), (xr - v, xh - 162)
        contour(g, [
            (O + 32, yt - 58, (None, 42), 1.01), (c + 16, yt, 0, 1.01), (xr, xh - 152, -90), (xt, y, (onward(-90, (xr, xh - 152), (xt, y)), None)), *foot,
            (xi, 0.0, (None, onward(-90, side, (xi, 0.0)) + 180)), (*side, 90), (*top, 180), (*end, (onward(180, top, end), None)),
        ])
        hang, low = xh * 0.58, (xi + 14.0, 78.0)
        p.band(
            g,
            [(xr - v * 0.6, hang - 24, 162), (c - 10, hang, 180), (O, xh * 0.28, -90), (c - 6, yb, 0), (*low, 60)],
            [(xr - v * 0.6, hang - 24 - h * 0.98, 162), (c - 10, hang - h, 180), (O + p.r * 0.96, xh * 0.28, -90), (c - 2, yb + h, 0), (low[0], low[1] + h * 1.10, 64)],
        )
    G["a"] = g

    # d : Signature curved Uncial swan-neck `d` rising steeply & proudly up-left (zero ∂ confusion!)
    g = p.canvas()
    xr, t = OR - 8, v * 0.96
    cx = (O + xr) / 2
    over = [(O, cy, 90, 1.01), (cx, yt, 0, 1.01), (xr, cy, -90)]
    neck = [(xr - t - 3, cy + 60, 90), (xr - t, yt + 30, 90), (c - 58, crest - h * 0.96, (178, None))]
    contour(g, [
        *joined(over, neck), (c - 68, crest, (None, -2)), (xr + 4, yt + 42, -90), (xr - 10, yt - 116, -90), (xr, cy - 18, -90, 1.01), (cx, yb, 180, 1.01),
    ])
    p.eye(g, O, xr, yb, yt)
    G["d"] = g

    # ð : an oval whose right side leans over to the left, longer and straighter than the swan-neck of d, under a slanting bar
    g = p.canvas()
    p.ring(g, O, OR, yb, xh - 6)
    p.trace(g, [(c - 124, crest - 44, -26, h * 1.04), (c + 66, asc - 166, -47, h * pick(1.30, 1.36)), (OR - p.r / 2, (xh - 6 + yb) / 2 + 18, -90, p.r), (OR - p.r / 2, (xh - 6 + yb) / 2, -90, p.r)], square=1.01)
    slanting_bar(g, c + 26, asc - pick(150, 154), 126.0, h * pick(0.94, 0.86))
    G["eth"] = g

    # b : the bowl runs through the foot of its stem to the very edge
    g = p.canvas()
    xs, xi = S + v, OR - p.r
    xo, xn, root = xs + (OR - xs) * 0.54, xs + (xi - xs) * 0.50, (xs - v * 0.5, xh - 98)
    head = p.beak(S, xs, asc)
    contour(g, [
        *head[:-1], *joined([head[-1], (xs, cy)], [(*root, 50, 1.01), (xo, yt, 0, 1.01), (OR, cy, -90, 1.01)]), (xo - 10, yb, (180, 180)),
        (S, 24.0, (onward(180, (xo - 10, yb), (S, 24.0)), None)),
    ])
    up, down = crossing(root, (xo, yt), 50, 0, xs, 1.01) - h * 1.06, yb + h * 1.24
    contour(g, [
        (xs, up, (None, onward(180, (xn, yt - h), (xs, up)) - 180)), (xn, yt - h, 0), (xi, cy, -90), (xn, yb + h, 180), (xs, down, (onward(180, (xn, yb + h), (xs, down)), None)),
    ], hole=True)
    G["b"] = g

    # p, q
    g = p.canvas()
    p.stem(g, p.beak(S, S + v, xh), p.wedge(S, S + v, desc))
    p.bowl(g, S + v, OR)
    G["p"] = g

    g = p.canvas()
    p.stem(g, p.beak(SR - v, SR, xh, 0.6), p.wedge(SR - v, SR, desc))
    p.bowl(g, SR - v, O)
    G["q"] = g

    # h : Iconic Uncial doorway arch curving gracefully inward at the foot!
    g = p.canvas()
    p.stem(g, p.beak(S, S + v, asc), p.wedge(S, S + v, 0.0))
    xr = SR + 10
    over, under = p.arch(S + v, xr)
    knee, tip, back, heel = (xr - 11, 136.0), (xr - 88, yb), (xr - v - 9, 142.0), (xr - 88 - h * 0.62, yb + h * 0.80)
    contour(g, [
        *over, (*knee, onward(-90, (xr, xh - 146), knee), 1.0), (*tip, (onward(onward(-90, (xr, xh - 146), knee), knee, tip), None)),
        (*heel, (None, onward(onward(-90, (xr - v, xh - 156), back), back, heel) + 180)), (*back, onward(-90, (xr - v, xh - 156), back) + 180), *under,
    ])
    G["h"] = g

    # n, m, u
    g = p.canvas()
    p.stem(g, p.beak(S, S + v, xh), p.wedge(S, S + v, 0.0))
    over, under = p.arch(S + v, SR)
    contour(g, [*over, *p.toe(SR - v, SR, 0.0), *under])
    G["n"] = g

    g = p.canvas()
    ml, wm, small = pick(58.0, 48.0), v * pick(0.84, 0.76), pick(0.62, 0.52)
    p.stem(g, p.beak(ml, ml + wm, xh, 0.8), p.wedge(ml, ml + wm, 0.0, small))
    for xs, xr, foot in ((ml + wm, c + wm * 0.46, p.wedge), (c + wm * 0.46, W - ml, p.toe)):
        over, under = p.climb(xs, (xs + (xr - xs) * pick(0.54, 0.52), yt), (xs + (xr - wm - xs) * pick(0.70, 0.74), yt - h), 52.0, 84.0, v * pick(0.44, 0.35))
        sole = foot(xr - wm, xr, 0.0, small) if foot == p.wedge else p.toe(xr - wm, xr, 0.0, small, small)
        contour(g, [*over, (xr, xh - 146.0, -90), *sole, (xr - wm, xh - 156.0, 90), *under])
    G["m"] = g

    g = p.canvas()
    p.stem(g, p.beak(SR - v, SR, xh, 0.8), p.toe(SR - v, SR, 0.0))
    a, b = W - SR + v, W - S  # drawn as the arch of n would be, then turned round
    over, under = p.climb(a, (a + (b - a) * 0.44, yt), (a + (b - v - a) * pick(0.66, 0.75), yt - h), 55.0, 80.0, v * pick(0.50, 0.46))
    over, under = turned([*over, (b, xh - 146.0, -90)], c, cy), turned([(b - v, xh - 156.0, 90), *under], c, cy)
    contour(g, [*over, *p.beak(S, S + v, xh), *under])
    G["u"] = g

    g = g.copy()  # µ : its left stem runs on to the foot of p
    p.stem(g, [(S, 160.0), (S + v, 160.0)], p.wedge(S, S + v, desc), waist=False)
    G["mu"] = g

    # o, c, e
    g = p.canvas()
    p.ring(g, O, OR, yb, yt)
    G["o"] = g

    g = p.canvas()
    over, under = (OR - 14 - h * 0.78, yt - 96), (OR - 2 - h * 0.68, yb + 114)
    p.band(
        g,
        [(OR - 14, yt - 76, 134), (c + 12, yt, 180), (O, cy, -90), (c + 16, yb, 0), (OR - 2, yb + 92, 44)],
        [(*over, onward(0, (c + 8, yt - h), over) + 180), (c + 8, yt - h, 180), (O + p.r, cy, -90), (c + 20, yb + h, 0), (*under, onward(0, (c + 20, yb + h), under))],
    )
    G["c"] = g

    # e : the bar runs through to the end of the bowl
    g = p.canvas()
    bar = pick(307.7 - h, 230.8)  # whole rows of pixels at 13 pt
    left, top, right = (O + p.r, cy, 90), (c, yt - h, 0), (OR - p.r, bar + h, -90)
    contour(g, [
        (OR, cy + 34, 90, 1.01), (c, yt, 180, 1.01), (O, cy, -90, 1.01), (c + 16, yb, 0, 1.01), (OR - 2, yb + 92, (44, None)),
        (*under, (None, onward(0, (c + 20, yb + h), under) + 180)), *joined([(c + 20, yb + h, 180), left, top], [(O, bar), (OR, bar)]),
    ])
    contour(g, joined([(c, bar + h), (O, bar + h)], [left, top, right])[1:], hole=True)
    G["e"] = g

    G["s"] = p.papercut_s(O + 10, OR - 10, yb, yt, v * 0.96, h)

    # t : Signature curved-belly Uncial `t` with tall crisp spire + wide arched Nordic roof bar!
    g = p.canvas()
    top_t, end = xh + 164.0, (OR - 6 - h * 0.64, yb + 104)
    p.band(
        g,
        [(c - 54, top_t, -94), (O + 58, xh * 0.42, -90), (c + 24, yb, 0), (OR - 6, yb + 82, 46)],
        [(c - 54 + v * 0.94, top_t, -92), (O + 58 + p.r * 0.96, xh * 0.42, -90), (c + 28, yb + h, 0), (*end, onward(0, (c + 28, yb + h), end))],
    )
    p.trace(g, [(O - 4, xh - 14, 16, h * 0.98), (c + 22, xh + 12, 0, h * 1.00), (OR + 6, xh - 6, -14, h * 0.94)], square=1.0)
    G["t"] = g

    # i, dotlessi, l : beak and foot reach further out, so that no gap opens in a word
    g = p.canvas()
    p.stem(g, p.beak(c - hv - 6, c + hv - 6, xh, 1.5), p.toe(c - hv - 6, c + hv - 6, 0.0, 1.6))
    G["dotlessi"] = g
    gi = g.copy()
    p.dot(gi, c, pick(673.0, 692.0))
    G["i"] = gi

    g = p.canvas()
    p.stem(g, p.beak(c - hv - 10, c + hv - 10, asc, 1.5), p.toe(c - hv - 10, c + hv - 10, 0.0, 1.6))
    G["l"] = g

    # f, j : one hook, hung upside down
    x = c - 14
    hook = lambda reach, low: [  # noqa: E731  from the stem's outer edge around the end to its inner one
        (x - hv, low, 90, 1.01), (x + reach * 0.52, crest, 0, 1.01), (x + reach, crest - 66, (-42, None)),
        (x + reach - h * 0.62, crest - 88, (None, onward(0, (x + reach * 0.52 + 4, crest - h), (x + reach - h * 0.62, crest - 88)) + 180)),
        (x + reach * 0.52 + 4, crest - h, 180, 1.0), (x + hv, low - 6, -90),
    ]
    g = p.canvas()
    top = hook(220.0, asc - 178)
    if s.is_italic:
        foot = [(n[0] + 2 * x - c * 2, n[1] + desc - W + crest, *n[2:]) for n in turned(hook(204.0, asc - 178), c, W / 2)]
        contour(g, [*top, *foot])
    else:
        contour(g, [*top, *p.wedge(x - hv, x + hv, 0.0)])
    p.trace(g, [(x - hv - 96, xh - 20, 6, h * 0.96), (x + hv + 142, xh - 4, 1, h * 0.94)], square=1.0)
    g.center_x_in_cell()
    G["f"] = g

    g = p.canvas()
    foot = [(n[0] + 2 * x - c * 2, n[1] + desc - W + crest, *n[2:]) for n in turned(hook(214.0, asc - 178), c, W / 2)]
    head = p.beak(x - hv, x + hv, xh, 1.5)
    contour(g, [*head, *foot])
    p.dot(g, x + 6, pick(673.0, 692.0))
    g.center_x_in_cell()
    G["j"] = g

    g = p.canvas()
    rx = S + 8
    p.stem(g, p.beak(rx, rx + v, xh), p.wedge(rx, rx + v, 0.0))
    xs, xm = rx + v, rx + v + 124
    root, end = (rx + v * 0.4, yt - (xm - rx - v * 0.4) * 0.72), (OR - 4 - h * 0.62, yt - 86)
    a = -onward(0.0, (0.0, 0.0), (xm - root[0], root[1] - yt))
    joint = (xs - 10.0, crossing(root, (xm, yt), a, 0.0, xs - 10.0, 1.01) - h * (1.16 if s.is_italic else 1.06))
    contour(g, [
        (*root, (None, a), 1.01), (xm, yt, 0, 1.01), (OR - 4, yt - 64, (-40, None)), (*end, (None, onward(0, (xm - 20, yt - h), end) + 180)),
        (xm - 20, yt - h, 180), (*joint, (onward(180.0, (xm - 20, yt - h), joint), None)), (root[0], joint[1] - 40.0),
    ])
    g.center_x_in_cell()
    G["r"] = g

    # g : Signature Half-Uncial fairy-tale `g` (flat Nordic roof + enclosed upper bowl + open mermaid-scroll tail!)
    g = p.canvas()
    roof = yt - h
    g.polygon([(O + 78, xh + 2), (OR + 20, xh + 12), (OR + 10, roof), (O + 78, roof)])
    by0, by1 = 160.0, xh + 2
    bl, br = O + 22, OR - 68
    p.ring(g, bl, br, by0, by1, v * 0.88, by1 - roof + 3)
    hump, end = 113.0, (O + 16 + h * 0.65, desc + 106)
    left = [
        (bl + 72, by0 + 62, (None, -116)), (O + 46, 114, -90), (O + 150, hump - h * 1.10, 0), (c + 28, hump - h * 0.96, 0),
        (OR - 6 - p.r * 0.92, -54, -90), (c - 2, desc + h, 180), (*end, (onward(180, (c - 2, desc + h), end), None)),
    ]
    right = [
        (bl + 72 + h * 0.86, by0 + 62, (None, -114)), (O + 46 + h * 0.90, 122, -90), (O + 158, hump - 21, 0), (c + 22, hump, 0),
        (OR - 6, -54, -90), (c - 6, desc, 180), (O + 16, desc + 84, (138, None)),
    ]
    contour(g, [*left, *backwards(right)])
    G["g"] = g

    # þ ŋ : the stem of b on the foot of p, and n on the hook of j
    g = p.canvas()
    p.stem(g, p.beak(S, S + v, asc), p.wedge(S, S + v, desc))
    p.bowl(g, S + v, OR)
    G["thorn"] = g

    g = p.canvas()
    p.stem(g, p.beak(S, S + v, xh), p.wedge(S, S + v, 0.0))
    over, under = p.arch(S + v, SR)
    contour(g, [*over, *crook(p, SR - v, SR, c - 92), *under])
    G["eng"] = g

    # g.ss03 : Single-story Uncial `g`
    g = p.canvas()
    xr = SR - 4
    end, low = (O + 18 + h * 0.62, desc + 98), (c - 8, desc + h)
    contour(g, [
        *p.beak(xr - v, xr, xh, 0.6), (xr, desc + 158, -90, 1.01), (c - 12, desc, 180, 1.01), (O + 18, desc + 76, (138, None)),
        (*end, (None, onward(180, low, end) - 180)), (*low, 0), (xr - v, desc + 162, 90),
    ])
    p.bowl(g, xr - v, O, 18.0, xh)
    G["g.ss03"] = g

    # k, v, w, x, y, z
    g = p.canvas()
    p.stem(g, p.beak(S, S + v, asc), p.wedge(S, S + v, 0.0))
    ky = xh * 0.44
    arm = Bar.between((S + v * 0.5, ky - 8), (OR - pick(22, 44), xh), p.tr)
    g.polygon([(arm.left(yt), yt), (arm.right(yt), yt), (arm.right(ky + 24), ky + 24), (arm.left(ky + 24), ky + 24)])
    x = S + v * 1.66
    y = arm.y0 + (x - arm.xr) / arm.slope
    p.leg(g, x, y, OR + 24, v * 0.94, y - 28, pick(1.36, 1.28))
    G["k"] = g

    g = p.canvas()
    p.zigzag(g, [O + 10, c, OR - 10], [yt, 0.0, yt], [p.tl, p.tr], pick(36, 48))
    G["v"] = g

    g = p.canvas()
    wx = pick(44.0, 34.0)
    wl, wr = p.tl * 0.84, p.tr * 0.92
    p.zigzag(g, [wx, (wx + c) * 0.5, c, (c + W - wx) * 0.5, W - wx], [yt, 0.0, xh * 0.88, 0.0, yt], [wl, wr, wl, wr], pick(32, 42))
    G["w"] = g

    g = p.canvas()
    xx = O + 18
    for x0, x1, t in ((xx, W - xx, p.tl), (W - xx, xx, p.tr)):
        w = level_width((x0, yt), (x1, 0), t)
        side = 1 if x1 > x0 else -1
        b = Bar.from_ends((x0 + side * w * 0.45, yt), (x1 - side * w * 0.45, 0), w)
        g.polygon([(b.left(yt), yt), (b.right(yt), yt), (b.right(0), 0), (b.left(0), 0)])
    G["x"] = g

    # y : the thin stroke runs through into the tail, the heavy one ends on its middle line
    g = p.canvas()
    yx = O + 14
    w1, w2 = level_width((yx + 18, yt), (c, 0), p.tl), level_width((W - yx - 14, yt), (c - 8, 12), p.tr)
    a = Bar.from_ends((yx + 0.45 * w1, yt), (c - 6, 12), w1)
    b = Bar.from_ends((W - yx - 14, yt), (c - 8, 12), w2)
    xb, dive = c - 160, 1.0 / math.tan(math.radians((180.0 + b.down) / 2))
    off = lambda x, x0, y0: (x - x0 - b.slope * b.y0 + dive * y0) / (dive - b.slope)  # noqa: E731  where the edge that starts at x leaves the straight, to end level at (x0, y0)
    yo, yi = off(b.xr, xb, desc), off(b.xl, xb + 4, desc + h)
    end, low = (O - 4 + h * 0.62, desc + 84), (xb + 4, desc + h)
    contour(g, [
        (b.left(yt), yt), (b.right(yt), yt), (b.right(yo), yo, (None, b.down)), (xb, desc, 180, 1.01), (O - 4, desc + 62, (138, None)),
        (*end, (None, onward(180, low, end) - 180)), (*low, 0), (b.left(yi), yi, (b.up, None)),
    ])
    mid = Bar(b.xl, b.xl, b.slope, b.y0)
    mid.xl = mid.xr = (b.xl + b.xr) / 2
    g.polygon([(a.left(yt), yt), (a.right(yt), yt), meet(a, "right", mid, "left"), meet(a, "left", mid, "left")])
    G["y"] = g

    g = p.canvas()
    p.zed(g, O + 14, W - O - 14, yt)
    G["z"] = g

    if s.is_italic:
        for glyph in G.values():
            glyph.shear(s.italic_angle, xh * 0.5)
    return G
