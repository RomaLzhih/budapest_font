"""Upright lowercase a-z, þ ð ŋ, dotless i, and single-story g.ss03 of Grand Mono Paris (1900 Art Nouveau)."""

from __future__ import annotations

import math

from grandmono.clipping import SIDE
from grandmono.drawing import GlyphCanvas
from grandmono.edges import level_width, polar
from grandmono.metrics import StyleConfig
from grandmono.nodes import Bar, backwards, contour, cubic_at, curve, meet, oval, part, slanting_bar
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
        p.corset_stem(g, S, S + v, 0.0, top, top_l=fl, bot_l=fl, bot_r=fl * 0.50)
        p.nouveau_arch(g, S + v, SR, bot_l=fl * 0.46, bot_r=fl)
        G[name] = g

    g = p.canvas()
    wm, hm = v * pick(0.75, 0.65), h * pick(1.04, 0.96)
    mid = c + pick(-2.2, 3.8)  # its stems stand five pixels apart at 13 pt, and on other columns than those of n
    ml, mr = mid - 192.3 - wm / 2, mid + 192.3 + wm / 2
    mfl = pick(34.0, 28.0)
    p.corset_stem(g, ml, ml + wm, 0.0, xh, top_l=mfl, bot_l=mfl, bot_r=mfl * 0.55)
    for x0, x1 in ((ml + wm, mid + wm / 2), (mid + wm / 2, mr)):
        p.nouveau_arch(g, x0, x1, wm, hm, bot_l=mfl * 0.50, bot_r=mfl if x1 > c + wm else mfl * 0.50)
    G["m"] = g

    g = p.canvas()
    p.corset_stem(g, SR - v, SR, 0.0, xh, top_l=fl * 0.46, bot_r=fl)
    p.nouveau_arch(g, S + v, SR, bot_r=fl, turned=True)
    G["u"] = g

    g = g.copy()  # µ : its left stem runs on to the foot of p
    st = p.corset(S, S + v, desc + 110.0)
    contour(g, [(S + v, 166, -90, 1.0), *st.down(), *st.foot(desc, fl, fl), *st.up(1.0), (S, 154, 90)])
    G["mu"] = g

    # b d p q : corset stems + high-waisted blossom bowls
    for name, on_left, y0, y1 in (("b", True, 0.0, asc), ("p", True, desc, xh), ("d", False, 0.0, asc), ("q", False, desc, xh)):
        g = p.canvas()
        x = S if on_left else SR - v
        p.corset_stem(
            g, x, x + v, y0, y1,
            top_l=fl if on_left or y1 > xh else 0.0,
            bot_l=fl if on_left and y0 < 0 else (fl * 0.48 if on_left else 0.0),
            bot_r=fl if not on_left or y0 < 0 else 0.0,
        )
        p.nouveau_bowl(g, x + v if on_left else x, OR if on_left else O, flag=name == "q")
        G[name] = g

    # þ ŋ : the stem of b on the foot of p, and n on a hook with a pearl
    g = p.canvas()
    p.corset_stem(g, S, S + v, desc, asc, top_l=fl, bot_l=fl, bot_r=fl)
    p.nouveau_bowl(g, S + v, OR)
    G["thorn"] = g

    g = p.canvas()
    p.corset_stem(g, S, S + v, 0.0, xh, top_l=fl, bot_l=fl, bot_r=fl * 0.72)
    p.nouveau_arch(g, S + v, SR, foot=p.hook(g, SR - v, SR, xh - 154, c - 76))
    G["eng"] = g

    # ð : the heavy right side of the blossom runs on upwards and thins to a silk thread, under a slanting bar
    g = p.canvas()
    p.blossom_ring(g, O, OR, yb, xh + 4)
    p.trace(g, [(c - 128, asc - 44, -20, h * 1.02), (c + 66, asc - 168, -46, h * pick(1.72, 1.86)), (OR - p.r / 2, yb + (xh + 4 - yb) * 0.535, -90, p.r)], square=1.02)
    slanting_bar(g, c + 22, asc - pick(150, 154), 124.0, h * pick(0.92, 0.88))
    G["eth"] = g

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

    # e : Parisian Art Nouveau high-waisted e; the gracefully arched crossbar runs on to the foot of the bowl
    g = p.canvas()
    cy, bar_y, t = xh * 0.53, pick(284.0, 272.0), h * 1.02
    x0, x1, end = O + p.r * 0.35, OR - p.r * 0.35, bar_y + 8 - h * 0.72
    p.band(
        g,
        [(OR, bar_y, 90), (OR, cy + 40, 90), (c, yt, 180), (O, cy, -90), (c + 14, yb, 0), (OR - 12, yb + 88, 44)],
        [(OR - p.r, bar_y, 90), (OR - p.r, cy + 36, 90), (c, yt - h, 180), (O + p.r, cy, -90), (c + 18, yb + h, 0), (OR - 12 - h * 0.7, yb + 120, 50)],
        square=1.04,
    )
    contour(g, [(x0, bar_y - t / 2, (198, None)), (x0, bar_y + t / 2, (None, 18)), (c, bar_y + t / 2 + 20, 0), (x1, bar_y + t / 2, (-18, None)), (OR, bar_y), (OR, end, (None, 172)), (c, bar_y - t / 2 + 16, 180)])
    G["e"] = g

    G["s"] = double_curve(p, O + pick(14, 10), OR - pick(14, 10), yb, yt, R * pick(0.86, 0.84))

    # a : high-waisted double-story a with tangent pearl hood; stem and hood are one stroke down to the sweeping petal foot
    g = p.canvas()
    xr, tip = SR - 6, p.tip
    pa_x, pa_y, pa_r = O + 56, yt - 88, R * 0.86
    po, pi = p.pearl_join(pa_x, pa_y, pa_r, 138.0, 48.0)
    contour(g, [
        (*po[:2], (None, po[2]), 1.04), (c - 4, yt, 0, 1.04), (xr, xh - 114, -90), (xr, xh * 0.31, -90, 1.04), (xr + fl, tip, (0, None)), (xr + fl, 0.0), (xr - v, 0.0),
        (xr - v, xh - 120, (None, 90), 1.04), (c - 8, yt - h, 180, 1.04), (*pi[:2], (pi[2] + 180, None)),
    ])
    p.bead(g, pa_x, pa_y, pa_r)
    p.nouveau_bowl(g, xr - v, O, yb + ov, xh * 0.56)
    G["a"] = g

    # f : tall corset stem that sweeps over into an arch with tangent pearl + Paris Métro arched crossbar
    g = p.canvas()
    x, top_f = c - 36, asc + 6
    pf_x, pf_y, pf_r = x + 206, top_f - 84, R * 0.92
    po, pi = p.pearl_join(pf_x, pf_y, pf_r, 42.0, -48.0)
    st = p.corset(x - hv, x + hv, (top_f - 140) * 0.52)
    contour(g, [
        *st.up(1.0), (x - hv, top_f - 184, 90, 1.04), (x + 110, top_f, 0, 1.04), (*po[:2], (po[2], None)),
        (*pi[:2], (None, pi[2] + 180), 1.04), (x + 114, top_f - h, 180, 1.04), (x + hv, top_f - 190, -90, 1.0), *st.down(), *st.foot(0.0, pick(122, 106), pick(136, 118)),
    ])
    p.bead(g, pf_x, pf_y, pf_r)
    p.arched_bar(g, x - hv - 120, x + hv + 154, yt - 22.0 - h * 0.51, arch=22.0, t=h * 1.02)
    g.center_x_in_cell()
    G["f"] = g

    # t : corset shaft that sweeps into the bottom curve + arched crossbar
    g = p.canvas()
    x, top_t = c - 38, 692.0
    st = p.corset(x - hv, x + hv, 108.0 + (top_t - 108.0) * 0.55)
    contour(g, [
        *st.up(1.0), *st.head(top_t), *st.down(1.0), (x + hv, 156, -90, 1.04), (x + 104, yb + h, 0, 1.04), (x + 228 - h * 0.7, yb + 104, (48, None)),
        (x + 228, yb + 76, (None, 226), 1.04), (x + 98, yb, 180, 1.04), (x - hv, 160, 90, 1.0),
    ])
    p.arched_bar(g, x - hv - 104, x + hv + 168, yt - 22.0 - h * 0.51, arch=22.0, t=h * 1.02)
    g.center_x_in_cell()
    G["t"] = g

    # dotlessi, i, l : corset-waisted pillars with wide sweeping floral serifs (width >= 400)
    g = p.canvas()
    p.corset_stem(g, c - hv, c + hv, 0.0, xh, top_l=pick(136, 118), bot_l=pick(148, 130), bot_r=pick(148, 130))
    G["dotlessi"] = g
    gi = g.copy()
    p.bead(gi, c, p.tittle, pick(64.0, 72.0))
    G["i"] = gi

    g = p.canvas()
    p.corset_stem(g, c - hv, c + hv, 0.0, asc, top_l=pick(138, 120), bot_l=pick(150, 132), bot_r=pick(150, 132))
    G["l"] = g

    # j : corset shaft that sweeps into a teardrop pearl hook (width >= 380, round tittle dot!)
    g = p.canvas()
    x = c + 84
    st = p.corset(x - hv, x + hv, desc + 110 + (xh - desc - 110) * 0.52)
    contour(g, [
        *st.up(), *st.head(xh, pick(144, 126)), *st.down(1.0), (x + hv, desc + 160, -90, 1.04), (x - 102, desc, 180, 1.04), (x - 262, desc + 76, (128, None)),
        (x - 262 + h * 0.7, desc + 98, (None, 308), 1.04), (x - 98, desc + h, 0, 1.04), (x - hv, desc + 164, 90, 1.0),
    ])
    # Slightly teardrop-shaped lower pearl (rx != ry) so only the true circular tittle is j's dot
    px_j, py_j, rx_j, ry_j = x - 248, desc + 84, R * 0.86, R * 0.98
    oval(g, px_j - rx_j, px_j + rx_j, py_j - ry_j, py_j + ry_j)
    p.bead(g, x, p.tittle, pick(64.0, 72.0))
    g.center_x_in_cell()
    G["j"] = g

    # r : corset pillar + broad floral foot + sweeping arch with seamless tangent pearl (width >= 400)
    g = p.canvas()
    rx = S + pick(6.0, 8.0)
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

    # g : swan-neck Art Nouveau two-story g with a pearl earring on a short hairline
    g = p.canvas()
    by0, by1 = xh * 0.36, yt
    bl, br = O + 32, OR - 56
    ly0, ly1 = desc - 4, by0 - 44
    px, py, pr = OR - pick(38.0, 46.0), yt - 32, R * pick(0.78, 0.74)
    p.blossom_ring(g, bl, br, by0, by1, v * 0.90, h * 0.92)
    p.trace(g, [(br - pick(92.0, 104.0), yt - pick(64.0, 62.0), 30, h * pick(0.90, 0.78)), (px - 10, py + pick(2.0, 2.0), 8, h * pick(0.88, 0.78))], square=1.0)
    p.bead(g, px, py, pr)
    p.blossom_ring(g, O + 10, OR - 10, ly0, ly1, v * 0.92, h * 0.90)
    # the neck: out of the upper bowl, round to the left, and down into the lower one
    xo, xi, ym = O + pick(0.0, -4.0), O + pick(94.0, 116.0), (by0 + ly1) * 0.52
    contour(g, [
        (bl + 88, by0 + 74, (None, 200)), (xo, ym, -90, 1.02), (O + 130, ly1 - 52, (-20, None)), (O + 142, ly1 - 26, (None, 166), 1.0), (xi, ym - 2, 90, 1.0), (bl + 122, by0 + 40, (28, None)),
    ])
    G["g"] = g

    # g.ss03 : single-story Art Nouveau g (blossom bowl + corset descender that sweeps to a pearl!)
    g = p.canvas()
    xr = SR - 6
    st = p.corset(xr - v, xr, desc + 114 + (xh - desc - 114) * 0.52)
    contour(g, [
        *st.up(1.0), *st.head(xh), *st.down(1.0), (xr, desc + 162, -90, 1.04), (c - 12, desc, 180, 1.04), (O + 46, desc + 76, (128, None)),
        (O + 46 + h * 0.7, desc + 98, (None, 308), 1.04), (c - 8, desc + h, 0, 1.04), (xr - v, desc + 166, 90, 1.0),
    ])
    p.nouveau_bowl(g, xr - v, O, 18.0, xh, flag=True)
    p.bead(g, O + 56, desc + 84, R * 0.90)
    G["g.ss03"] = g

    # k : corset stem + jeweled hairline arm + sweeping silk-ribbon leg
    g = p.canvas()
    kx = S
    p.corset_stem(g, kx, kx + v, 0.0, asc, top_l=fl, bot_l=fl, bot_r=fl * 0.68)
    ky = xh * 0.42
    p.arm(g, OR - 48, xh - 44, R * 0.84, (kx + v - 14, ky), -138, -142, clip=(SIDE((kx + v - 28, ky + 24), (kx + v + 40, ky + 4)),))
    p.silk_leg(g, (kx + v + pick(20.0, 22.0), ky + 68, -56, v * 0.94), (OR - 104, 72, -46, v * 0.94), OR - 18, h * 1.08, tuck=(pick(0.09, 0.07), 0.045))
    G["k"] = g

    # v w x y z
    g = p.canvas()
    xs = [O + 18, c, OR - 18]
    p.zigzag(g, xs, [xh, 0.0, xh], [p.tl, p.tr], pick(44, 58))
    (a, _), (e, _), w = p.legs(xs, [xh, 0.0, xh], [p.tl, p.tr], pick(44, 58))[0]
    p.arched_bar(g, O - 2, a + w / 2 + (e - a) * h * 0.98 / xh, xh - h * 0.5, arch=12.0, t=h * 0.96)
    p.arched_bar(g, OR - v - 16, OR + 2, xh - h * 0.5, arch=12.0, t=h * 0.96)
    G["v"] = g

    g = p.canvas()
    wx = pick(42.0, 32.0)
    wl, wr = p.tl * 0.84, p.tr * 0.90
    p.zigzag(g, [wx, (wx + c) / 2, c, (c + W - wx) / 2, W - wx], [xh, 0.0, xh * 0.88, 0.0, xh], [wl, wr, wl, wr], pick(38, 52))
    G["w"] = g

    g = p.canvas()
    p.crossed(g, O + 22, xh)
    G["x"] = g

    g = p.canvas()
    yx = O + 20
    w1 = level_width((yx + 24, xh), (c, 0), p.tl)
    thick = Bar.from_ends((yx + w1 * 0.45, xh), (c - 6, 12), w1)
    thin = Bar.between((c - 8, 12), (W - yx - 16, xh), p.tr)
    low, x0 = (c - pick(142.0, 138.0), desc), O + 60
    crotch, vertex = meet(thick, "right", thin, "left"), meet(thick, "left", thin, "left")
    ball = p.hang("bl", x0, desc + 84, low, (low[0] + 6, desc + h), R * 0.86)
    y0, y1 = pick(-20.0, -10.0), pick(-70.0, -66.0)
    contour(g, [
        (thick.left(xh), xh), (thick.right(xh), xh), crotch, (thin.left(xh), xh), (thin.right(xh), xh), (thin.right(y0), y0, thin.down, (0.50, 0.86)), (*low, 180, OVAL),
        *ball, (low[0] + 6, desc + h, 0, (0.70, 0.50)), (thin.left(y1), y1, thin.up), vertex,
    ])
    G["y"] = g

    g = p.canvas()
    p.zed(g, O + 18, yt, 24.0, 18.0)
    G["z"] = g

    return G
