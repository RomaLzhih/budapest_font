"""Upright lowercase a-z, dotless i, and single-story g.ss03 of Grand Mono Paris (1900 Art Nouveau)."""

from __future__ import annotations

import math

from grandmono.drawing import GlyphCanvas
from grandmono.edges import level_width, polar
from grandmono.metrics import StyleConfig
from grandmono.nodes import backwards, contour, cubic_at, curve, part
from grandmono.paris.kit import OVAL, Atelier


# ---- Shared helpers used by paris/italic.py and paris/punctuation.py ----

def silk(p: Atelier, x: float, y: float, a: float = 56.0) -> list[tuple]:
    n = polar(a + 90.0, p.h * p.pick(0.93, 0.92))
    return [(x, y, (a, None)), (x + n[0], y + n[1], (None, a + 180.0 - 4.0))]


def train(p: Atelier, xb: float, xi: float, tip: float, rise: float, low: float | None = None) -> list[tuple]:
    low, k = -p.ov if low is None else low, (0.56, 0.54)
    a = math.degrees(math.atan2(rise - low, (tip - xb) * 0.60))
    (x0, y0, a0, pair), (x1, y1, _) = p.hair((xb, low), (tip, rise), 0.0, a, k, t0=p.h * 0.98, t1=p.h * 0.94)
    run = curve((x0, y0), (x1, y1), a0, a, pair)
    u = min((i / 80 for i in range(73)), key=lambda t: abs(cubic_at((x0, y0), run[1:], t)[0] - xi))
    first, last = part((x0, y0), (x1, y1), a0, a, pair, u)
    back = first[3]
    return [(xb, low, 0.0, k), (tip, rise, (a, None)), (last[0], last[1], (None, a + 180.0), (back[1], back[0])), (first[0], first[1], first[2] + 180.0)]


def slant(dx: float, dy: float, share: float) -> float:
    return math.degrees(math.atan2(dy, dx * share))


def double_curve(p: Atelier, xl: float, xr: float, y0: float, y1: float, R: float, v: float | None = None, phi: float = -25.0) -> GlyphCanvas:
    """Smooth high-waisted Parisian S with luminous pearls at both terminals (shared by s, S, $)."""
    g, pick, h = p.canvas(), p.pick, p.h
    v = p.r * pick(0.92, 0.88) if v is None else v
    c, H = (xl + xr) / 2, y1 - y0
    m, n = (y0 + y1) / 2 + H * 0.020, polar(phi + 90.0, v * 0.50)
    lower, upper = (c - n[0], m - n[1]), (c + n[0], m + n[1])
    w, d = v * 0.92, R + H * pick(0.092, 0.080)
    tr, bl = p.hang("tr", xr - 8 - R, y1 - d, (c + 6, y1), (c, y1 - h), R), p.hang("bl", xl + 4 + R, y0 + d, (c - 6, y0), (c, y0 + h), R)
    contour(g, [
        *backwards(tr), (c + 6, y1, 180, OVAL), (xl + 2, y1 - H * 0.262, -90, (0.64, 0.62)), (*lower, phi, (0.58, 0.62)), (xr - w, y0 + H * 0.200, -90, OVAL), (c, y0 + h, 180, OVAL),
        *backwards(bl), (c - 6, y0, 0, OVAL), (xr, y0 + H * 0.268, 90, (0.64, 0.62)), (*upper, phi + 180, (0.58, 0.62)), (xl + 2 + w, y1 - H * 0.194, 90, OVAL), (c, y1 - h, 0, OVAL),
    ])
    return g


# ---- 1900 Paris Art Nouveau upright lowercase ---------------------------

def build_lowercase(s: StyleConfig) -> dict[str, GlyphCanvas]:
    p = Atelier(s)
    v, h, hv, pick, fl = p.v, p.h, p.v / 2, p.pick, p.flare
    W, c, xh, asc, desc, ov = p.W, p.c, p.xh, p.asc, p.desc, p.ov
    S, SR, O, OR, R = p.S, p.SR, p.O, p.OR, p.R
    yt, yb = xh + ov, -ov
    G: dict[str, GlyphCanvas] = {}

    # n h m u : corset-waisted stems flaring into curved floral feet + high hairline arches
    for name, top in (("n", xh), ("h", asc)):
        g = p.canvas()
        p.corset_stem(g, S, S + v, 0.0, top, top_l=fl, bot_l=fl, bot_r=fl * 0.72)
        p.nouveau_arch(g, S + v, SR, bot_l=fl * 0.68, bot_r=fl)
        G[name] = g

    g = p.canvas()
    ml = pick(70.0, 58.0)
    wm, hm = v * pick(0.75, 0.65), h * pick(1.04, 0.96)
    mfl = pick(34.0, 28.0)
    p.corset_stem(g, ml, ml + wm, 0.0, xh, top_l=mfl, bot_l=mfl, bot_r=mfl * 0.55)
    for x0, x1 in ((ml + wm, c + wm / 2), (c + wm / 2, W - ml)):
        p.nouveau_arch(g, x0, x1, wm, hm, bot_l=mfl * 0.50, bot_r=mfl if x1 > c + wm else mfl * 0.50)
    G["m"] = g

    g = p.canvas()
    p.corset_stem(g, SR - v, SR, 0.0, xh, top_l=fl * 0.58, bot_r=fl)
    p.nouveau_arch(g, S + v, SR, turned=True)
    p.corset_stem(g, S, S + v, xh * 0.42, xh, top_l=fl)
    G["u"] = g

    # b d p q : corset stems + high-waisted blossom bowls
    for name, on_left, y0, y1 in (("b", True, 0.0, asc), ("p", True, desc, xh), ("d", False, 0.0, asc), ("q", False, desc, xh)):
        g = p.canvas()
        x = S if on_left else SR - v
        p.corset_stem(
            g, x, x + v, y0, y1,
            top_l=fl if on_left or y1 > xh else fl * 0.48,
            bot_l=fl if on_left and y0 < 0 else (fl * 0.48 if on_left else 0.0),
            bot_r=fl if not on_left or y0 < 0 else 0.0,
        )
        p.nouveau_bowl(g, x + v if on_left else x, OR if on_left else O)
        G[name] = g

    # o : high-waisted Parisian blossom oval
    g = p.canvas()
    p.blossom_ring(g, O, OR, yb, yt)
    G["o"] = g

    # c : lush Parisian blossom with seamless tangent pearl terminal
    g = p.canvas()
    cy = xh * 0.53
    pc_x, pc_y, pc_r = OR - 48, yt - 94, R * 0.92
    po, pi = p.pearl_join(pc_x, pc_y, pc_r, 42.0, 132.0)
    p.band(
        g,
        [po, (c + 10, yt, 180), (O, cy, -90), (c + 16, yb, 0), (OR - 10, yb + 92, 46)],
        [pi, (c + 6, yt - h, 180), (O + p.r, cy, -90), (c + 20, yb + h, 0), (OR - 10 - h * 0.65, yb + 124, 52)],
        square=1.04,
    )
    p.bead(g, pc_x, pc_y, pc_r)
    G["c"] = g

    # e : Parisian Art Nouveau high-waisted e with gracefully arched crossbar
    g = p.canvas()
    cy = xh * 0.53
    bar_y = xh * 0.55
    p.band(
        g,
        [(OR, bar_y - h * 0.72, 90), (OR, cy + 40, 90), (c, yt, 180), (O, cy, -90), (c + 14, yb, 0), (OR - 12, yb + 88, 44)],
        [(OR - p.r, bar_y - h * 0.72, 90), (OR - p.r, cy + 36, 90), (c, yt - h, 180), (O + p.r, cy, -90), (c + 18, yb + h, 0), (OR - 12 - h * 0.7, yb + 120, 50)],
        square=1.04,
    )
    p.arched_bar(g, O + p.r * 0.35, OR - p.r * 0.35, bar_y - 8, arch=24.0, t=h * 1.02)
    G["e"] = g

    G["s"] = double_curve(p, O + pick(14, 10), OR - pick(14, 10), yb, yt, R * pick(0.86, 0.84))

    # a : high-waisted double-story a with tangent pearl hood + corset stem & sweeping petal foot
    g = p.canvas()
    xr = SR - 6
    pa_x, pa_y, pa_r = O + 56, yt - 88, R * 0.86
    po, pi = p.pearl_join(pa_x, pa_y, pa_r, 138.0, 48.0)
    p.corset_stem(g, xr - v, xr, 0.0, xh - 80, bot_r=fl)
    p.band(
        g,
        [po, (c - 4, yt, 0), (xr, xh - 114, -90), (xr, 56.0, -90)],
        [pi, (c - 8, yt - h, 0), (xr - v, xh - 120, -90), (xr - v, 56.0, -90)],
        square=1.04,
    )
    p.bead(g, pa_x, pa_y, pa_r)
    p.nouveau_bowl(g, xr - v, O, yb + ov, xh * 0.56)
    G["a"] = g

    # f : tall corset stem + sweeping arch with tangent pearl + Paris Métro arched crossbar
    g = p.canvas()
    x, top_f = c - 36, asc + 6
    pf_x, pf_y, pf_r = x + 206, top_f - 84, R * 0.92
    po, pi = p.pearl_join(pf_x, pf_y, pf_r, 42.0, -48.0)
    p.corset_stem(g, x - hv, x + hv, 0.0, top_f - 140, bot_l=pick(122, 106), bot_r=pick(136, 118))
    p.band(
        g,
        [(x - hv, top_f - 190, 90), (x + 110, top_f, 0), po],
        [(x + hv, top_f - 196, 90), (x + 114, top_f - h, 0), pi],
        square=1.04,
    )
    p.bead(g, pf_x, pf_y, pf_r)
    p.arched_bar(g, x - hv - 120, x + hv + 154, xh - h * 0.5, arch=22.0, t=h * 1.02)
    g.center_x_in_cell()
    G["f"] = g

    # t : corset shaft + sweeping bottom curve + arched crossbar
    g = p.canvas()
    x, top_t = c - 38, xh + 184.0
    p.corset_stem(g, x - hv, x + hv, 108.0, top_t, waist_frac=0.55)
    p.band(
        g,
        [(x - hv, 160, -90), (x + 92, yb, 0), (x + 214, yb + 76, 46)],
        [(x + hv, 156, -90), (x + 98, yb + h, 0), (x + 214 - h * 0.7, yb + 104, 48)],
        square=1.04,
    )
    p.arched_bar(g, x - hv - 118, x + hv + 156, xh - h * 0.5, arch=22.0, t=h * 1.02)
    g.center_x_in_cell()
    G["t"] = g

    # dotlessi, i, l : corset-waisted pillars with wide sweeping floral serifs (width >= 400)
    g = p.canvas()
    p.corset_stem(g, c - hv, c + hv, 0.0, xh, top_l=pick(136, 118), bot_l=pick(148, 130), bot_r=pick(148, 130))
    G["dotlessi"] = g
    gi = g.copy()
    p.bead(gi, c, xh + pick(166, 174), p.dot)
    G["i"] = gi

    g = p.canvas()
    p.corset_stem(g, c - hv, c + hv, 0.0, asc, top_l=pick(138, 120), bot_l=pick(150, 132), bot_r=pick(150, 132))
    G["l"] = g

    # j : corset shaft + sweeping teardrop pearl hook (width >= 380, round tittle dot!)
    g = p.canvas()
    x = c + 84
    p.corset_stem(g, x - hv, x + hv, desc + 110, xh, top_l=pick(144, 126))
    p.band(
        g,
        [(x + hv, desc + 160, -90), (x - 102, desc, 180), (x - 262, desc + 76, 128)],
        [(x - hv, desc + 164, -90), (x - 98, desc + h, 180), (x - 262 + h * 0.7, desc + 98, 128)],
        square=1.04,
    )
    # Slightly teardrop-shaped lower pearl (rx != ry) so only the true circular tittle is j's dot
    px_j, py_j, rx_j, ry_j = x - 248, desc + 84, R * 0.86, R * 0.98
    from grandmono.nodes import oval as _oval
    _oval(g, px_j - rx_j, px_j + rx_j, py_j - ry_j, py_j + ry_j)
    p.bead(g, x, xh + pick(166, 174), p.dot)
    g.center_x_in_cell()
    G["j"] = g

    # r : corset pillar + broad floral foot + sweeping arch with seamless tangent pearl (width >= 400)
    g = p.canvas()
    rx = S + 18
    pr_x, pr_y, pr_r = OR - 40, yt - 84, R * 0.94
    po, pi = p.pearl_join(pr_x, pr_y, pr_r, 42.0, -48.0)
    p.corset_stem(g, rx, rx + v, 0.0, xh, top_l=fl * 0.92, bot_l=fl * 0.92, bot_r=pick(122, 104))
    p.band(
        g,
        [(rx + v * 0.4, xh - 122, 54), (rx + v + 134, yt, 0), po],
        [(rx + v * 0.4, xh - 122 - h * 1.15, 58), (rx + v + 134, yt - h, 0), pi],
        square=1.04,
    )
    p.bead(g, pr_x, pr_y, pr_r)
    g.center_x_in_cell()
    G["r"] = g

    # g : swan-neck Art Nouveau two-story g with curved pearl earring
    g = p.canvas()
    by0, by1 = xh * 0.36, yt
    bl, br = O + 32, OR - 56
    p.blossom_ring(g, bl, br, by0, by1, v * 0.90, h * 0.92)
    p.trace(g, [(br - 16, yt - 36, 36, h * 0.90), (OR - 48, yt - 6, -12, h * 0.88)], square=1.0)
    p.bead(g, OR - pick(38.0, 46.0), yt - 32, R * pick(0.78, 0.74))
    ly0, ly1 = desc - 4, by0 - 44
    p.blossom_ring(g, O + 10, OR - 10, ly0, ly1, v * 0.92, h * 0.90)
    p.trace(
        g,
        [(bl + 36, by0 + 26, -128, h * 0.92), (O + pick(48.0, 58.0), (by0 + ly1) * 0.52, -88, v * 0.82), (O + 104, ly1 - h * 0.4, -14, h * 0.92)],
        square=1.04,
    )
    G["g"] = g

    # g.ss03 : single-story Art Nouveau g (blossom bowl + corset descender sweeping to a pearl!)
    g = p.canvas()
    xr = SR - 6
    p.corset_stem(g, xr - v, xr, desc + 114, xh, top_l=fl * 0.55)
    p.nouveau_bowl(g, xr - v, O, 18.0, xh)
    p.band(
        g,
        [(xr, desc + 162, -90), (c - 12, desc, 180), (O + 46, desc + 76, 128)],
        [(xr - v, desc + 166, -90), (c - 8, desc + h, 180), (O + 46 + h * 0.7, desc + 98, 128)],
        square=1.04,
    )
    p.bead(g, O + 56, desc + 84, R * 0.90)
    G["g.ss03"] = g

    # k : corset stem + jeweled hairline arm + sweeping silk-ribbon leg
    g = p.canvas()
    kx = S
    p.corset_stem(g, kx, kx + v, 0.0, asc, top_l=fl, bot_l=fl, bot_r=fl * 0.68)
    ky = xh * 0.42
    p.trace(g, [(OR - 48, xh - 24, -138, h * 1.06), (kx + v - 14, ky, -142, h * 1.02)], square=1.0)
    p.bead(g, OR - 48, xh - 44, R * 0.74)
    p.trace(
        g,
        [(kx + v + 22, ky + 68, -56, v * 0.94), (OR - 104, 72, -46, v * 0.94), (OR - 18, 22, 14, h * 1.04)],
        square=1.02, cut_end=True,
    )
    G["k"] = g

    # v w x y z
    g = p.canvas()
    p.zigzag(g, [O + 18, c, OR - 18], [xh, 0.0, xh], [p.tl, p.tr], pick(44, 58))
    p.arched_bar(g, O - 2, O + v + 36, xh - h * 0.5, arch=12.0, t=h * 0.96)
    p.arched_bar(g, OR - v - 16, OR + 2, xh - h * 0.5, arch=12.0, t=h * 0.96)
    G["v"] = g

    g = p.canvas()
    wx = pick(42.0, 32.0)
    wl, wr = p.tl * 0.84, p.tr * 0.90
    p.zigzag(g, [wx, (wx + c) / 2, c, (c + W - wx) / 2, W - wx], [xh, 0.0, xh * 0.88, 0.0, xh], [wl, wr, wl, wr], pick(38, 52))
    G["w"] = g

    g = p.canvas()
    xx = O + 22
    w1 = level_width((xx, xh), (W - xx, 0), p.tl)
    w2 = level_width((W - xx, xh), (xx, 0), p.tr)
    g.polygon(p.slope((xx + w1 * 0.45, xh), (W - xx - w1 * 0.45, 0), w1))
    g.polygon(p.slope((W - xx - w2 * 0.45, xh), (xx + w2 * 0.45, 0), w2))
    p.arched_bar(g, xx - 16, xx + w1 + 20, xh - h * 0.5, arch=12, t=h * 0.96)
    p.arched_bar(g, W - xx - w1 - 20, W - xx + 16, h * 0.5, arch=12, t=h * 0.96)
    G["x"] = g

    g = p.canvas()
    yx = O + 20
    w1 = level_width((yx + 24, xh), (c, 0), p.tl)
    g.polygon(p.slope((yx + w1 * 0.45, xh), (c - 6, 12), w1))
    p.trace(
        g,
        [(W - yx - 16, xh, -112, p.tr), (c - 8, 12, -114, p.tr), (c - 106, desc + h * 0.62, 180, h * 1.0), (O + 52, desc + 76, 134, h * 0.96)],
        square=1.02,
    )
    p.bead(g, O + 60, desc + 84, R * 0.86)
    G["y"] = g

    g = p.canvas()
    zx = O + 18
    p.arched_bar(g, zx, W - zx, xh - h * 0.5, arch=24.0, t=h * 1.04)
    p.arched_bar(g, zx, W - zx, h * 0.5, arch=18.0, t=h * 1.04)
    wd = level_width((W - zx - 34, xh - h), (zx + 34, h), p.tl)
    g.polygon(p.slope((W - zx - wd * 0.45, xh - h * 0.5), (zx + wd * 0.45, h * 0.5), wd))
    G["z"] = g

    return G
