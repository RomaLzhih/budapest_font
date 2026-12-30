"""Upright lowercase a-z, þ ð ŋ, dotless i, and single-story g.ss03 of Grand Mono Milan (La Scala Silk Ribbon)."""

from __future__ import annotations

from grandmono.drawing import GlyphCanvas
from grandmono.edges import level_width
from grandmono.metrics import StyleConfig
from grandmono.milan.kit import Scala, milan_s
from grandmono.nodes import Bar, contour, meet, ribbon, slanting_bar


def hook(p: Scala, xl: float, xr: float, x: float) -> list[tuple]:
    """A stem that sweeps to the left below the line and thins out to x, from its right edge around to its left one."""
    low, h, m = p.desc, p.h, (x + xr) / 2 - 12.0
    return [
        (xr, low + 162, -90, 1.03), (m, low, 180, 1.03), (x, low + 84, (136, None)),
        (x + h * 0.65, low + 106, (None, -46), 1.03), (m + 4, low + h, 0, 1.03), (xl, low + 166, 90),
    ]


def build_lowercase(s: StyleConfig) -> dict[str, GlyphCanvas]:
    p = Scala(s)
    v, h, hv, pick, pl, fl = p.v, p.h, p.v * 0.5, p.pick, p.plume, p.flick
    W, c, xh, asc, desc, ov = p.W, p.c, p.xh, p.asc, p.desc, p.ov
    S, SR, O, OR = p.S, p.SR, p.O, p.OR
    yt, yb = xh + ov, -ov
    G: dict[str, GlyphCanvas] = {}

    # n, h : wind-blown feather stems + high silk arch + buoyant upward flick
    for name, top in (("n", xh), ("h", asc)):
        g = p.canvas()
        p.feather_stem(g, S, S + v, 0.0, top, plume_l=pl, foot_l=pl * 0.52)
        p.ribbon_arch(g, S + v, SR, flick_r=fl)
        G[name] = g

    g = p.canvas()
    ml = pick(76.0, 64.0)
    wm, hm = v * pick(0.76, 0.68), h * pick(1.16, 1.08)
    p.feather_stem(g, ml, ml + wm, 0.0, xh, plume_l=pl * 0.52)
    p.ribbon_arch(g, ml + wm, c + wm * 0.5, wm, hm)
    p.ribbon_arch(g, c + wm * 0.5, W - ml, wm, hm, flick_r=fl * 0.55)
    G["m"] = g

    g = p.canvas()
    p.feather_stem(g, SR - v, SR, 0.0, xh, plume_l=pl * 0.45, flick_r=fl)
    p.ribbon_cup(g, S, SR - v, plume_l=pl)
    G["u"] = g

    g = g.copy()  # µ : its left stem runs on to the foot of p
    p.feather_stem(g, S, S + v, desc, 170.0, foot_l=pl * 0.52, flick_r=fl * 0.55)
    G["mu"] = g

    # b d p q (no wing on q's x-height stem so no pocket is trapped above its bowl)
    for name, on_left, y0, y1 in (("b", True, 0.0, asc), ("p", True, desc, xh), ("d", False, 0.0, asc), ("q", False, desc, yt)):
        g = p.canvas()
        x = S if on_left else SR - v
        p.feather_stem(
            g, x, x + v, y0, y1,
            plume_l=pl if on_left or y1 > yt else 0.0,
            foot_l=pl * 0.52 if on_left and y0 < 0 else 0.0,
            flick_r=fl if (not on_left and y0 == 0.0) else (fl * 0.55 if y0 < 0 else 0.0),
        )
        p.ribbon_bowl(g, x + v if on_left else x, OR if on_left else O)
        G[name] = g

    # o, c, e, s
    g = p.canvas()
    p.ribbon_ring(g, O, OR, yb, yt)
    G["o"] = g

    g = p.canvas()
    cy = xh * 0.50
    p.band(
        g,
        [(OR - 14, yt - 68, 134), (c + 12, yt, 180), (O, cy - 8, -90), (c + 16, yb, 0), (OR - 4, yb + 96, 44)],
        [(OR - 14 - h * 0.85, yt - 88, 138), (c + 8, yt - h, 180), (O + p.r, cy + 4, -90), (c + 20, yb + h, 0), (OR - 4 - h * 0.7, yb + 120, 48)],
        square=1.03,
    )
    G["c"] = g

    # e : sinuous S-wave crossbar rising gracefully to the right, into the end of the bowl
    g = p.canvas()
    bar_y = xh * 0.51
    p.band(
        g,
        [(OR, bar_y, 90), (OR, cy + 34, 90), (c, yt, 180), (O, cy - 8, -90), (c + 14, yb, 0), (OR - 6, yb + 96, 44)],
        [(OR - p.r, bar_y, 90), (OR - p.r, cy + 30, 90), (c, yt - h, 180), (O + p.r, cy + 4, -90), (c + 18, yb + h, 0), (OR - 6 - h * 0.7, yb + 120, 48)],
        square=1.03,
    )
    p.wave_bar(g, O + p.r * 0.35, OR, bar_y, amp=14.0)
    G["e"] = g

    G["s"] = milan_s(p, O + 10, OR - 10, yb, yt, v * 0.96, h)

    # a : airy double-story a with planted baseline stem + buoyant silk flick (aogonek-safe!)
    g = p.canvas()
    xr = SR - 4
    contour(g, [
        (O + 20, yt - 74, (None, 48), 1.03), (c - 4, yt, 0, 1.03), (xr, xh - 108, -90), *p.lift(xr, 0.0, fl, v), (xr - v, 0.0),
        (xr - v, xh - 116, 90, 1.03), (c - 8, yt - h, 180, 1.03), (O + 20 + h * 0.8, yt - 92, (224, None)),
    ])
    p.ribbon_bowl(g, xr - v, O, 0.0, xh * 0.533)
    G["a"] = g

    # f : signature descending swan-stem f even in upright + S-wave crossbar!
    g = p.canvas()
    fx, top_f, low = c - 10, p.head(asc), pick(-154.0, -154.0)
    contour(g, [
        (fx - hv, asc - 160, 90, 1.03), (fx + 96, top_f, 0, 1.03), (fx + 212, asc - 58, (-42, None)),
        (fx + 212 - h * 0.6, asc - 78, (None, 142), 1.03), (fx + 100, top_f - h, 180, 1.03), (fx + hv, asc - 166, -90),
        (fx + hv, -34, -90, 1.03), (fx - 94, low, 180, 1.03), (fx - 190, low + 60, (136, None)),
        (fx - 190 + h * 0.64, low + 80, (None, -46), 1.03), (fx - 90, low + h, 0, 1.03), (fx - hv, -38, 90),
    ])
    p.wave_bar(g, fx - 144, fx + 174, p.wave_under(yt, 16.0), amp=16.0)
    g.center_x_in_cell()
    G["f"] = g

    # t, dotlessi, i, l, j, r
    g = p.canvas()
    x, top_t = c - 34, xh + 198.0
    contour(g, [
        (x - hv, top_t), (x + hv, top_t), (x + hv, 152, -90, 1.03), (x + 98, yb + h, 0, 1.03), (x + 224 - h * 0.65, yb + 114, (48, None)),
        (x + 224, yb + 92, (None, 226), 1.03), (x + 92, yb, 180, 1.03), (x - hv, 156, 90),
    ])
    p.wave_bar(g, x - hv - 122, x + hv + 168, p.wave_under(yt, 16.0), amp=16.0)
    g.center_x_in_cell()
    G["t"] = g

    g = p.canvas()
    p.feather_stem(g, c - hv, c + hv, 0.0, xh, plume_l=pick(154, 138), foot_l=pick(96, 82), flick_r=pick(166, 150))
    g.center_x_in_cell()
    G["dotlessi"] = g
    gi = g.copy()
    p.dot(gi, c + 4, p.tittle)
    G["i"] = gi

    g = p.canvas()
    p.feather_stem(g, c - hv, c + hv, 0.0, asc, plume_l=pick(156, 140), foot_l=pick(96, 82), flick_r=pick(168, 152))
    g.center_x_in_cell()
    G["l"] = g

    g = p.canvas()
    x = c + 92
    contour(g, [
        *p.wing(x - hv, x + hv, xh, pick(160, 144)), (x + hv, desc + 162, -90, 1.03), (x - 124, desc, 180, 1.03), (x - 308, desc + 88, (138, None)),
        (x - 308 + h * 0.6, desc + 110, (None, -44), 1.03), (x - 120, desc + h, 0, 1.03), (x - hv, desc + 166, 90),
    ])
    p.dot(g, x + 4, p.tittle)
    g.center_x_in_cell()
    G["j"] = g

    g = p.canvas()
    rx = S + 14
    p.feather_stem(g, rx, rx + v, 0.0, xh, plume_l=pl * 0.88, foot_l=pl * 0.62, flick_r=pick(114, 98))
    p.band(
        g,
        [(rx + v * 0.4, xh - 122, 54), (rx + v + 136, yt, 0), (OR - 14, yt - 58, -36)],
        [(rx + v * 0.4, xh - 122 - h * 1.15, 58), (rx + v + 136, yt - h, 0), (OR - 14 - h * 0.6, yt - 78, -32)],
        square=1.03,
    )
    g.center_x_in_cell()
    G["r"] = g

    # g : open-ribbon calligraphy two-story g! The ribbon hangs on the bowl and never closes.
    g = p.canvas()
    by0, by1 = xh * 0.389, yt
    bl, br = O + 36, OR - 52
    p.ribbon_ring(g, bl, br, by0, by1, v * 0.92, h * 0.98)
    p.trace(g, [(br - 52, yt - 66, 48, h * 0.96), (OR - 10, yt + 20, 28, h * 0.88)], square=1.0)
    ly0, ly1 = desc, by0 - 44
    p.band(
        g,
        [(bl + 78, by0 + 40, -130), (O + 52, (by0 + ly1) * 0.5, -88), (c + 8, ly1 - h, 0), (OR - 12 - v * 0.88, (ly0 + ly1) * 0.48, -90), (c - 2, ly0 + h, 180), (O + 24 + h * 0.7, ly0 + 82, 136)],
        [(bl + 78 + h * 0.8, by0 + 40, -130), (O + 52 + v * 0.52, (by0 + ly1) * 0.5 + 4, -88), (c + 12, ly1, 0), (OR - 12, (ly0 + ly1) * 0.48, -90), (c - 6, ly0, 180), (O + 24, ly0 + 62, 138)],
        square=1.03,
    )
    G["g"] = g

    # þ ŋ : the stem of b on the foot of p, and n on the hook of j
    g = p.canvas()
    p.feather_stem(g, S, S + v, desc, asc, plume_l=pl, foot_l=pl * 0.52, flick_r=fl * 0.55)
    p.ribbon_bowl(g, S + v, OR)
    G["thorn"] = g

    g = p.canvas()
    p.feather_stem(g, S, S + v, 0.0, xh, plume_l=pl, foot_l=pl * 0.52, flick_r=fl * 0.55)
    over, under = p._arch(S + v, SR, v, h)
    contour(g, [*over, *hook(p, SR - v, SR, c - 104), *under])
    G["eng"] = g

    # ð : the right side of the oval runs on upwards and thins out to the left, under a slanting ribbon
    g = p.canvas()
    p.ribbon_ring(g, O, OR, yb, xh + 2)
    p.trace(g, [(c - 128, asc - 40, -20, h * 1.02), (c + 66, asc - 166, -46, h * pick(1.72, 1.86)), (OR - p.r / 2, (xh + 2 + yb) / 2 + 12.0, -90, p.r)], square=1.02)
    slanting_bar(g, c + 22, asc - pick(150, 154), 124.0, h * pick(1.26, 1.18))
    G["eth"] = g

    # g.ss03 : single-story silk-ribbon g, with a plain head like that of q
    g = p.canvas()
    xr = SR - 4
    contour(g, [
        (xr - v, yt), (xr, yt), (xr, desc + 162, -90, 1.03), (c - 12, desc, 180, 1.03), (O + 28, desc + 84, (136, None)),
        (O + 28 + h * 0.65, desc + 106, (None, -46), 1.03), (c - 8, desc + h, 0, 1.03), (xr - v, desc + 166, 90),
    ])
    p.ribbon_bowl(g, xr - v, O, 18.0, xh)
    G["g.ss03"] = g

    # k v w x y z
    g = p.canvas()
    p.feather_stem(g, S, S + v, 0.0, asc, plume_l=pl, foot_l=pl * 0.52)
    ky = xh * 0.44
    p.trace(g, [(OR - 14, yt - 14, -138, h * 1.04), (S + v * 0.45, ky - 10, -144, h * 1.00)], square=1.0)
    p.trace(g, [(S + v * 0.84 + 12, ky + 26, -56, v * 0.94), (OR - 98, 62, -46, v * 0.94), (OR - 2, 42, 30, h * 1.04)], square=1.02, cut_end=True)
    G["k"] = g

    g = p.canvas()
    flat = pick(38, 50)
    a, b = (Bar.from_ends(*leg) for leg in p.legs([O + 18, c, OR - 18], [yt, 0.0, yt], [p.tl, p.tr], flat))
    g.polygon([*p.capped(g, a, p.wave_top(yt, 10.0), 24.0, 10.0), meet(a, "right", b, "left"), (b.left(yt), yt), (b.right(yt), yt), (c + flat / 2, 0.0), (c - flat / 2, 0.0)])
    G["v"] = g

    g = p.canvas()
    wx = pick(44.0, 34.0)
    wl, wr = p.tl * 0.84, p.tr * 0.94
    p.zigzag(g, [wx, (wx + c) * 0.5, c, (c + W - wx) * 0.5, W - wx], [yt, 0.0, yt * 0.846, 0.0, yt], [wl, wr, wl, wr], pick(34, 46))
    G["w"] = g

    g = p.canvas()
    xx = O + 24
    w1, w2 = level_width((xx, yt), (W - xx, 0), p.tl), level_width((W - xx, yt), (xx, 0), p.tr)
    a, b = Bar.from_ends((xx + w1 * 0.45, yt), (W - xx - w1 * 0.45, 0), w1), Bar.from_ends((W - xx - w2 * 0.45, yt), (xx + w2 * 0.45, 0), w2)
    head, foot = p.capped(g, a, p.wave_top(yt, 10.0), 22.0, 10.0), p.capped(g, a, p.wave_base(10.0), 22.0, 10.0, foot=True)
    g.polygon([*head, *reversed(foot)])
    g.polygon([(b.left(yt), yt), (b.right(yt), yt), (b.right(0), 0), (b.left(0), 0)])
    G["x"] = g

    # y : the thin stroke runs through into the tail, the heavy one ends on its middle line
    g = p.canvas()
    yx = O + 20
    w1 = level_width((yx + 24, yt), (c, 0), p.tl)
    a, b = Bar.from_ends((yx + w1 * 0.45, yt), (c - 6, 12), w1), Bar.from_ends((W - yx - 14, yt), (c - 8, 12), 0.0)
    ribbon(g, [(b.left(yt), yt, b.down, p.tr), (b.left(-128), -128, b.down, p.tr), (c - 152, desc + h * 0.5, 180, h), (O + 6, desc + 64, None, h * 0.96)], start=0)
    g.polygon([(a.left(yt), yt), (a.right(yt), yt), meet(a, "right", b, "left"), meet(a, "left", b, "left")])
    G["y"] = g

    g = p.canvas()
    p.zed(g, O + 20, OR - 20, yt, 16.0)
    G["z"] = g

    return G
