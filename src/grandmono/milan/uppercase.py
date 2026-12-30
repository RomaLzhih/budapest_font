"""Upright capitals A-Z, Þ and Ŋ of Grand Mono Milan (La Scala Silk Ribbon)."""

from __future__ import annotations

from grandmono.clipping import level_crossings
from grandmono.drawing import GlyphCanvas
from grandmono.edges import level_width
from grandmono.metrics import StyleConfig
from grandmono.milan.kit import Scala, milan_s
from grandmono.milan.lowercase import hook
from grandmono.nodes import Bar, contour, joined, meet, ribbon


def build_uppercase(s: StyleConfig) -> dict[str, GlyphCanvas]:
    p = Scala(s)
    pick, pl, fl = p.pick, p.plume, p.flick
    p.v, p.h = p.v * 1.04, p.h * 1.02
    p.r, p.bar = p.v * 1.04, p.h * 1.04
    v, h, hv = p.v, p.h, p.v * 0.5
    W, c, ov, C = p.W, p.c, p.ov, p.cap
    top, low = C + ov, -ov
    L, R = pick(98.0, 84.0), W - pick(98.0, 84.0)
    OL, OR = pick(50.0, 40.0), W - pick(50.0, 40.0)
    m = C * 0.56
    G: dict[str, GlyphCanvas] = {}

    # A : graceful calligraphic asymmetric A (curved sweeping left ribbon, sleek right pillar, wave bar & planted feet!)
    g = p.canvas()
    ax = pick(62.0, 54.0)
    w2 = level_width((c, C), (W - ax, 0), p.tl)
    b = Bar.from_ends((c, top), (W - ax - w2 * 0.45, 0.0), w2)
    p.band(
        g,
        [(b.left(top), top, -110), (ax + 108, C * 0.44, -118), (ax - 14, 0.0, -148)],
        [(c + w2 * 0.10, C - 28, -110), (ax + 108 + p.tr * 1.12, C * 0.44, -118), (ax + p.tr * 1.12, 0.0, -144)],
        square=1.02,
    )
    ya = C * 0.293
    xa = sum(level_crossings(g, ya)) / 2
    p.wave_bar(g, xa, (b.left(ya) + b.right(ya)) / 2, ya, amp=16.0)
    contour(g, [(b.left(top), top), (b.right(top), top), *p.lift(b.right(0), 0.0, pick(38.0, 30.0), w2, b.slope), *p.foot(b.left(0), 0.0, 36.0, b.slope)])
    G["A"] = g

    # B D P R : the wing runs level into the bowl
    head = p.wing(L, L + v, C, pl * 0.85)[:-1]
    foot = p.foot(L, 0.0, pl * 0.62)

    g = p.canvas()
    (o1, i1), (o2, i2) = p.half(L + v, OR - 24, m - h * 0.5, top), p.half(L + v, OR, 0.0, m + h * 0.5)
    contour(g, [*head, o1[0], *joined(o1[1:], o2[:2]), *o2[2:], *foot])
    contour(g, i1, hole=True)
    contour(g, i2, hole=True)
    G["B"] = g

    g = p.canvas()
    outer, inner = p.half(L + v, OR, 0.0, top)
    contour(g, [*head, *outer, *foot])
    contour(g, inner, hole=True)
    G["D"] = g

    g = p.canvas()
    outer, inner = p.half(L + v, OR - 6, C * 0.43, top)
    contour(g, [*head, *outer, (L + v, C * 0.43), *p.lift(L + v, 0.0, fl * 0.72, v), *foot])
    contour(g, inner, hole=True)
    G["P"] = g

    g = p.canvas()
    outer, inner = p.half(L + v, OR - 6, C * 0.22, C * 0.80)
    contour(g, [*p.wing(L, L + v, C, pl * 0.85), (L + v, C * 0.80), *outer, (L + v, C * 0.22), *p.lift(L + v, 0.0, fl * 0.72, v), *foot])
    contour(g, inner, hole=True)
    G["Thorn"] = g

    g = p.canvas()
    yr = C * 0.482
    outer, inner = p.half(L + v, OR - 18, yr, top)
    contour(g, [*head, *outer, (L + v, yr), (L + v, 0.0), *foot])
    contour(g, inner, hole=True)
    p.trace(
        g, [(c - 28, yr + h * 0.5 + 25, -54, v * 0.96), (OR - 98, 96, -54, v * 0.96), (OR - 2, 44, 30, h * 1.04)],
        square=1.02, cut_end=True, clip=[(0.0, 1.0, yr + h * 0.5)],
    )
    G["R"] = g

    # C G O Q S
    cy = C * 0.50
    g = p.canvas()
    p.band(
        g,
        [(OR - 16, C - 86, 134), (c + 12, top, 180), (OL, cy - 10, -90), (c + 16, low, 0), (OR - 6, 114, 44)],
        [(OR - 16 - h * 0.85, C - 108, 138), (c + 8, top - h, 180), (OL + p.r, cy + 6, -90), (c + 20, h + low, 0), (OR - 6 - h * 0.7, 138, 48)],
        square=1.03,
    )
    G["C"] = g

    g = p.canvas()
    gx, gy = OR - 10, 326.0
    p.band(
        g,
        [(OR - 16, C - 86, 134), (c + 12, top, 180), (OL, cy - 10, -90), (c + 12, low, 0), (gx, 168, 90), (gx, gy, 90)],
        [(OR - 16 - h * 0.85, C - 108, 138), (c + 8, top - h, 180), (OL + p.r, cy + 6, -90), (c + 18, h + low, 0), (gx - v, 174, 90), (gx - v, gy, 90)],
        square=1.03,
    )
    p.wave_bar(g, c - 16, gx, gy, amp=12.0)
    G["G"] = g

    g = p.canvas()
    p.ribbon_ring(g, OL, OR, low, top, p.r, h)
    G["O"] = g

    g = p.canvas()
    p.ribbon_ring(g, OL, OR, low, top, p.r, h)
    yq = pick(106.0, 124.0)
    ribbon(g, [(c - 80, yq, 0, h * 0.98), (c - 14, yq - 48, -62, h * 1.25), (c + 70, -84, -38, v * 0.72), (OR + 2, -102, 24, h * 0.96)], end=90)
    G["Q"] = g

    G["S"] = milan_s(p, OL + 8, OR - 8, low, top, v * 0.98, h)

    # E F L T Z : signature sinuous S-wave silk ribbons (planted baseline for Eogonek!)
    arm_r = W - pick(64.0, 56.0)
    foot = p.foot(L, 0.0, pl * 0.56)
    for name in "EF":
        g = p.canvas()
        head = p.silk_head(L, L + v, arm_r, C, pl * 0.78, 18.0)
        contour(g, [*head, *(p.silk_base(L + v, arm_r + 4, 14.0) if name == "E" else p.lift(L + v, 0.0, fl * 0.62, v)), *foot])
        p.wave_bar(g, L + hv, arm_r - 64, m, amp=14.0)
        G[name] = g

    g = p.canvas()
    contour(g, [*p.wing(L + 6, L + 6 + v, C, pl * 0.84), *p.silk_base(L + 6 + v, arm_r + 4, 18.0), *p.foot(L + 6, 0.0, pl * 0.60)])
    G["L"] = g

    # T stands on a small foot: a wide one makes an I of it as soon as its thin bar fades
    g = p.canvas()
    tx = pick(48.0, 38.0)
    yb = p.wave_under(p.sill, 24.0)
    p.feather_stem(g, c - hv, c + hv, 0.0, yb - 8.0, foot_l=pick(50, 42), flick_r=pick(66, 56))
    p.wave_bar(g, tx, W - tx, yb, amp=24.0)
    G["T"] = g

    g = p.canvas()
    p.zed(g, OL + 12, OR - 12, p.sill, 18.0)
    G["Z"] = g

    # H I J K M N U V W X Y
    g = p.canvas()
    p.feather_stem(g, L, L + v, 0.0, C, plume_l=pl * 0.78, foot_l=pl * 0.56)
    p.feather_stem(g, R - v, R, 0.0, C, plume_l=pl * 0.55, flick_r=fl * 0.68)
    p.wave_bar(g, L + hv, R - hv, m, amp=16.0)
    G["H"] = g

    g = p.canvas()
    yb = p.wave_under(p.sill, 14.0)
    p.feather_stem(g, c - hv, c + hv, 0.0, yb - 5.0, foot_l=pick(154, 140), flick_r=pick(166, 152))
    p.wave_bar(g, c - pick(198, 196), c + pick(198, 196), yb, amp=14.0)
    g.center_x_in_cell()
    G["I"] = g

    g = p.canvas()
    jx = R - 8
    contour(g, [
        *p.wing(jx - v, jx, C, pl * 0.88), (jx, 194, -90, 1.03), (c - 6, low, 180, 1.03), (OL + 16, 102, (136, None)),
        (OL + 16 + h * 0.75, 124, (None, -46), 1.03), (c - 2, h + low, 0, 1.03), (jx - v, 198, 90),
    ])
    g.center_x_in_cell()
    G["J"] = g

    g = p.canvas()
    p.feather_stem(g, L, L + v, 0.0, C, plume_l=pl * 0.78, foot_l=pl * 0.56)
    ky = C * 0.45
    p.trace(g, [(OR - 14, top - 14, -138, h * 1.04), (L + hv, ky - 14, -144, h * 1.00)], square=1.0)
    p.trace(g, [(L + v * 0.84 + 12, ky + 35, -54, v * 0.96), (OR - 98, 96, -54, v * 0.96), (OR - 2, 44, 30, h * 1.04)], square=1.02, cut_end=True)
    G["K"] = g

    # M, N : the wing of the thin left stem runs on over the head of the heavy diagonal
    def tuck(a: Bar, x: float) -> tuple[float, float]:
        """The corner on the left edge of the diagonal that hides in the thin stem whose middle is x."""
        y = min(top - 1.24 * h, a.y0 + (x - a.xl) / a.slope)
        return a.left(y), y

    g = p.canvas()
    mx = pick(80.0, 68.0)
    wm, flat = v * pick(0.86, 0.76), pick(38, 50)
    x1, x2 = mx + p.tr * 1.15, W - mx - wm
    a, b = (Bar.from_ends(*leg) for leg in p.legs([mx + p.tr * 0.60, c, W - mx - wm * 0.5], [C, C * 0.14, C], [p.tl * 0.86, p.tr * 1.04], flat))
    p.feather_stem(g, mx, x1, 0.0, C - h, foot_l=pl * 0.48)
    p.feather_stem(g, x2, W - mx, 0.0, top, flick_r=fl * 0.62)
    contour(g, [
        *p.wing(mx, a.right(C - 8), C, pl * 0.58), meet(a, "right", b, "left"), (b.left(top), top), (b.right(top), top),
        (c + flat / 2, C * 0.14), (c - flat / 2, C * 0.14), tuck(a, (mx + x1) / 2),
    ])
    G["M"] = g

    g = p.canvas()
    t, xr = p.tr * 1.12, W - L
    wd = level_width((L + p.tr * 0.55, C), (xr - p.tr * 0.55, 0), p.tl * 0.96)
    a = Bar.from_ends((L + p.tr * 0.55, C), (xr - p.tr * 0.55, 0.0), wd)
    p.feather_stem(g, L, L + t, 0.0, C - h, foot_l=pl * 0.58)
    contour(g, [
        *p.wing(L, a.right(C - 8), C, pl * 0.65), meet(a, "right", Bar(xr - t, xr), "left"), *p.wing(xr - t, xr, C, pl * 0.56),
        (xr, 0.0), (a.left(0), 0.0), tuck(a, L + t / 2),
    ])
    G["N"] = g

    g = p.canvas()  # Ŋ : the right stem of N runs on into the hook of j
    p.feather_stem(g, L, L + t, 0.0, C - h, foot_l=pl * 0.58)
    a = Bar.from_ends((L + p.tr * 0.55, C), (xr - t, -30.0), wd)
    contour(g, [
        *p.wing(L, a.right(C - 8), C, pl * 0.65), meet(a, "right", Bar(xr - t, xr), "left"), *p.wing(xr - t, xr, C, pl * 0.56),
        *hook(p, xr - t, xr, c - 96), meet(a, "left", Bar(xr - t, xr), "left"), tuck(a, L + t / 2),
    ])
    G["Eng"] = g

    g = p.canvas()
    x1, x2, xr = L + v, W - L - p.tr * 1.18, W - L
    contour(g, [
        *p.wing(L, x1, C, pl * 0.62), (x1, 236, -90, 1.03), (c, h + low, 0, 1.03), (x2, 236, 90),
        *p.wing(x2, xr, C, pl * 0.56), (xr, 232, -90, 1.03), (c, low, 180, 1.03), (L, 232, 90),
    ])
    g.center_x_in_cell()
    G["U"] = g

    g = p.canvas()
    flat = pick(40, 52)
    a, b = (Bar.from_ends(*leg) for leg in p.legs([OL + 16, c, OR - 16], [top, 0.0, top], [p.tl, p.tr], flat))
    g.polygon([*p.capped(g, a, p.wave_top(top, 10.0), 22.0, 10.0), meet(a, "right", b, "left"), (b.left(top), top), (b.right(top), top), (c + flat / 2, 0.0), (c - flat / 2, 0.0)])
    G["V"] = g

    g = p.canvas()
    wx = pick(44.0, 34.0)
    wl, wr = p.tl * 0.84, p.tr * 0.96
    p.zigzag(g, [wx, (wx + c) * 0.5, c, (c + W - wx) * 0.5, W - wx], [top, 0.0, C * 0.88, 0.0, top], [wl, wr, wl, wr], pick(34, 46))
    G["W"] = g

    g = p.canvas()
    xx = OL + 20
    w1, w2 = level_width((xx, C), (W - xx, 0), p.tl), level_width((W - xx, C), (xx, 0), p.tr)
    a, b = Bar.from_ends((xx + w1 * 0.45, top), (W - xx - w1 * 0.45, 0), w1), Bar.from_ends((W - xx - w2 * 0.45, top), (xx + w2 * 0.45, 0), w2)
    g.polygon([*p.capped(g, a, p.wave_top(top, 10.0), 20.0, 10.0), *reversed(p.capped(g, a, p.wave_base(10.0), 20.0, 10.0, foot=True))])
    g.polygon([(b.left(top), top), (b.right(top), top), (b.right(0), 0), (b.left(0), 0)])
    G["X"] = g

    g = p.canvas()
    yx, fork = OL + 16, C * 0.44
    w1, w2 = level_width((yx + 28, C), (c, fork), p.tl), level_width((W - yx - 28, C), (c, fork), p.tr)
    a, b = Bar.from_ends((yx + w1 * 0.45, top), (c - 4, fork - 12), w1), Bar.from_ends((W - yx - w2 * 0.45, top), (c + 4, fork - 12), w2)
    contour(g, [
        *p.capped(g, a, p.wave_top(top, 10.0), 14.0, 10.0), meet(a, "right", b, "left"), (b.left(top), top), (b.right(top), top), meet(b, "right", Bar(c, c + hv), "right"),
        *p.lift(c + hv, 0.0, pick(118, 102), v), *p.foot(c - hv, 0.0, pick(104, 90)), meet(a, "left", Bar(c - hv, c), "left"),
    ])
    G["Y"] = g

    return G
