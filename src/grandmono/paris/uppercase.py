"""Upright capitals A-Z, Þ and Ŋ of Grand Mono Paris (1900 Art Nouveau / Belle Époque)."""

from __future__ import annotations

from grandmono.drawing import GlyphCanvas
from grandmono.edges import level_width
from grandmono.metrics import StyleConfig
from grandmono.nodes import Bar, backwards, contour, meet, part
from grandmono.paris.kit import OVAL, Atelier
from grandmono.paris.lowercase import double_curve


def build_uppercase(s: StyleConfig) -> dict[str, GlyphCanvas]:
    p = Atelier(s)
    pick, fl = p.pick, p.flare
    p.v, p.h = p.v * 1.04, p.h * 1.02
    p.r, p.bar = p.v * 1.04, p.h * 1.04
    v, h, hv = p.v, p.h, p.v / 2
    W, c, ov, C = p.W, p.c, p.ov, p.cap
    L, R = pick(88.0, 74.0), W - pick(88.0, 74.0)
    OL, OR, pr = pick(46.0, 36.0), W - pick(46.0, 36.0), p.R
    m = C * 0.585  # chic high Parisian waistline
    G: dict[str, GlyphCanvas] = {}

    # A : Eiffel-tower curved legs + sweeping arched Art Nouveau crossbar + planted feet!
    g = p.canvas()
    ax = pick(60.0, 48.0)
    # the hairline leg is as thick under the peak as further down; both legs give way a little, or the white between them closes
    crown, hip, out, gap = (c - 12, C + 6), (ax + 116, C * 0.48), (ax, 0.0), pick(3.0, 8.0)
    (x0, y0, a0, k0), (x1, y1, a1) = p.hair(crown, hip, -112, -116, OVAL, t0=p.tr * pick(0.74, 0.66), t1=p.tr * pick(0.80, 0.75))
    inner = backwards(part((x0, y0), (x1, y1), a0, a1, k0, 0.14))
    contour(g, [(*crown, (None, -112), OVAL), (*hip, -116, OVAL), (*out, (-124, None)), (ax + p.tr * 1.15, 0.0, (None, 56), OVAL), (*inner[0][:2], 64, inner[0][3]), inner[1]])
    p.band(
        g,
        [(c - 12, C + 6, -68), (W - ax - 116 - p.tl + gap, C * 0.48, -64), (W - ax - p.tl * 1.1, 0.0, -56)],
        [(c + 16, C + 6, -68), (W - ax - 116, C * 0.48, -64), (W - ax, 0.0, -56)],
        square=1.02,
    )
    p.arched_bar(g, ax + 92, W - ax - 92, C * 0.30 + 9.0, arch=33.0, t=h * 1.02)
    # Planted baseline feet (y=0..h) so Aogonek sits solidly inside the foot ink!
    g.rect(ax - 16, 0.0, ax + p.tr + pick(52.0, 58.0), p.tip)
    g.rect(W - ax - p.tl - 58, 0.0, W - ax + 16, p.tip)
    G["A"] = g

    # B D P R : corset-waisted vertical pillars + high-waisted blossom bowls
    g = p.canvas()
    p.corset_stem(g, L, L + v, 0.0, C, top_l=fl, bot_l=fl)
    p.cap_half(g, L + hv, OR - 26, m - h * 0.5, C, p.r, h)
    p.cap_half(g, L + hv, OR, 0.0, m + h * 0.5, p.r, h)
    G["B"] = g

    g = p.canvas()
    p.corset_stem(g, L, L + v, 0.0, C, top_l=fl, bot_l=fl)
    p.cap_half(g, L + hv, OR, 0.0, C, p.r, h)
    G["D"] = g

    g = p.canvas()
    p.corset_stem(g, L, L + v, 0.0, C, top_l=fl, bot_l=fl, bot_r=fl * 0.85)
    p.cap_half(g, L + hv, OR - 8, C * 0.44, C, p.r, h)
    G["P"] = g

    g = p.canvas()
    p.corset_stem(g, L, L + v, 0.0, C, top_l=fl, top_r=fl * 0.85, bot_l=fl, bot_r=fl * 0.85)
    p.cap_half(g, L + hv, OR - 8, C * 0.23, C * 0.79, p.r, h)
    G["Thorn"] = g

    g = p.canvas()
    yr = C * 0.47
    p.corset_stem(g, L, L + v, 0.0, C, top_l=fl, bot_l=fl, bot_r=fl * 0.85)
    p.cap_half(g, L + hv, OR - 20, yr, C, p.r, h)
    p.silk_leg(g, (min(c - pick(10.0, 20.0), L + v + pick(90.0, 54.0)), yr + h * 0.5, -52, v * 0.96), (OR - 104, 108, -58, v * 0.98), OR - 8, h * 1.10, tuck=(pick(0.19, 0.15), pick(-0.12, -0.27)))
    G["R"] = g

    # C G O Q S : high-waisted Parisian blossoms, seamless tangent pearls, silk-ribbon Q
    cy = C * 0.53
    cp_x, cp_y, cp_r = OR - pick(48.0, 58.0), C - 114, pr * pick(0.94, 0.86)
    po, pi = p.pearl_join(cp_x, cp_y, cp_r, 42.0, 132.0)
    g = p.canvas()
    p.band(
        g,
        [po, (c + 10, C + ov, 180), (OL, cy, -90), (c + 16, -ov, 0), (OR - 10, 106, 46)],
        [pi, (c + 6, C + ov - h, 180), (OL + p.r, cy, -90), (c + 20, h - ov, 0), (OR - 10 - h * 0.7, 138, 52)],
        square=1.04,
    )
    p.bead(g, cp_x, cp_y, cp_r)
    G["C"] = g

    # G : the bowl turns up into a waisted spur, and the spur opens into the arched bar, all in one stroke
    g = p.canvas()
    gx, gy, t = OR - 10, C * 0.46, h * 1.02
    spur = p.corset(gx - v, gx, (168.0 + gy) / 2 + 3.0)
    xl, xr = c - 14, gx + fl * 0.42
    xm, lo = (xl + gx + 10) / 2, gy - h * 0.5 - t / 2
    contour(g, [
        (*po[:2], (None, po[2]), 1.04), (c + 10, C + ov, 180, 1.04), (OL, cy, -90, 1.04), (c + 10, -ov, 0, 1.04), (gx, 160, 90, 1.0), (gx - spur.pinch, spur.waist, 90, 1.04),
        (xr, gy - spur.tip, (0, None)), (xr, lo + t, (None, 162)), (xm, lo + t + 18.0, 180), (xl, lo + t, (198, None)), (xl, lo, (None, 18)), (xm - pick(50.0, 62.0), lo + 13.5, pick(4.0, 5.0), 1.04),
        (gx - v + spur.pinch, spur.waist, -90, 1.0), (gx - v, 166, -90, 1.04), (c + 16, h - ov, 180, 1.04), (OL + p.r, cy, 90, 1.04), (c + 6, C + ov - h, 0, 1.04), (*pi[:2], (pi[2] - 180.0, None)),
    ])
    p.bead(g, cp_x, cp_y, cp_r)
    G["G"] = g

    g = p.canvas()
    p.blossom_ring(g, OL, OR, -ov, C + ov, p.r, h)
    G["O"] = g

    # Q : a ribbon that starts inside the bowl, swells under it and thins out to the right
    g = p.canvas()
    p.blossom_ring(g, OL, OR, -ov, C + ov, p.r, h)
    x0, x1, t = c - pick(56.0, 84.0), OR - 2, pick(46.0, 54.0)
    contour(g, [
        (x0, 72 - t / 2), (x0, 80 + t / 2, (None, 8), 1.02), (c + pick(62.0, 71.0), pick(-24.0, -14.0), pick(-37.0, -34.0), 1.0), (c + pick(212.0, 226.0), pick(-90.0, -85.0), 0, 1.0), (x1, -104 + t / 2, (18, None)),
        (x1, -104 - t / 2, (None, 198), 1.0), (c + 136, pick(-141.0, -154.0), 180, 1.0), (c + pick(34.0, 28.0), pick(-120.0, -132.0), 160, 1.02), (c - pick(10.0, 16.0), pick(-58.0, -64.0), 107, 1.0), (c - 34, 30, (112, None)),
    ])
    G["Q"] = g

    G["S"] = double_curve(p, OL + 10, OR - 10, -ov, C + ov, pr * 0.94)

    # E F L T Z : iconic Paris Métro arched canopies & planted upturned lower bars (yMin=0, Eogonek-safe!)
    # The crest of every canopy stands as high as the rounds do; its edge runs into the pearl.
    arm_r = W - pick(64.0, 58.0)
    crest = lambda arch, t: C + ov - arch - t / 2  # noqa: E731
    small = pr * pick(0.82, 0.74)
    for name in "EF":
        g = p.canvas()
        p.corset_stem(g, L, L + v, 0.0, C, top_l=fl, bot_l=fl, bot_r=fl * 0.85 if name == "F" else 0.0)
        p.arched_bar(g, L, arm_r, crest(30.0, h * 1.04), arch=30.0, t=h * 1.04, right=(arm_r - pick(26.0, 28.0), C - 68, small), head=(L + v * 0.4, C))
        p.arched_bar(g, L + 26, arm_r - 58, m, arch=22.0, t=h * 1.00)
        if name == "E":
            p.arched_bar(g, L, arm_r, h * 0.5, arch=22.0, t=h * 1.04, right=(arm_r - pick(24.0, 28.0), 50, small), foot=L + v)
        G[name] = g

    g = p.canvas()
    p.corset_stem(g, L, L + v, 0.0, C, top_l=fl, top_r=fl * 0.85, bot_l=fl)
    p.arched_bar(g, L, arm_r, h * 0.5, arch=22.0, t=h * 1.04, right=(arm_r - pick(24.0, 28.0), 50, small), foot=L + v)
    G["L"] = g

    # T : iconic Paris Métro arched canopy T
    g = p.canvas()
    tx = pick(42.0, 34.0)
    p.corset_stem(g, c - hv, c + hv, 0.0, C, bot_l=pick(118, 102), bot_r=pick(118, 102))
    off, tp = pick(38.0, 40.0), (C - 82, pr * pick(0.82, 0.76))
    p.arched_bar(g, tx, W - tx, crest(40.0, h * 1.06), arch=40.0, t=h * 1.06, left=(tx + off, *tp), right=(W - tx - off, *tp))
    G["T"] = g

    g = p.canvas()
    p.zed(g, OL + 12, C + ov, 30.0, 22.0)
    G["Z"] = g

    # H I J K M N U V W X Y
    g = p.canvas()
    p.corset_stem(g, L, L + v, 0.0, C, top_l=fl, top_r=fl * 0.72, bot_l=fl, bot_r=fl * 0.72)
    p.corset_stem(g, R - v, R, 0.0, C, top_l=fl * 0.72, top_r=fl, bot_l=fl * 0.72, bot_r=fl)
    p.arched_bar(g, L + v * 0.5, R - v * 0.5, m, arch=34.0, t=h * 1.04)
    G["H"] = g

    g = p.canvas()
    p.corset_stem(g, c - hv, c + hv, 0.0, C, top_l=pick(136, 118), top_r=pick(136, 118), bot_l=pick(136, 118), bot_r=pick(136, 118))
    G["I"] = g

    g = p.canvas()
    jx = R - 8
    jp_x, jp_y, jp_r = OL + pick(48.0, 60.0), 104, pr * pick(0.92, 0.86)
    po, pi = p.pearl_join(jp_x, jp_y, jp_r, 222.0, 132.0)
    st = p.corset(jx - v, jx, 150.0 + (C - 150.0) * 0.52)
    contour(g, [
        *st.up(), *st.head(C, fl * 1.08, fl), *st.down(1.0), (jx, 194, -90, 1.04), (c - 6, -ov, 180, 1.04), (*po[:2], (po[2], None)),
        (*pi[:2], (None, pi[2] + 180), 1.04), (c - 2, h - ov, 0, 1.04), (jx - v, 198, 90, 1.0),
    ])
    p.bead(g, jp_x, jp_y, jp_r)
    G["J"] = g

    g = p.canvas()
    p.corset_stem(g, L, L + v, 0.0, C, top_l=fl, top_r=fl * 0.68, bot_l=fl, bot_r=fl * 0.68)
    ky = C * 0.45
    p.arm(g, OR - 48, C - 46, pr * 0.84, (L + v * 0.45, ky - 14), -138, -142)
    p.silk_leg(g, (L + v * 0.86, ky + 56, -54, v * 0.96), (OR - 104, 102, -54, v * 0.96), OR - 14, h * 1.08, tuck=(0.05, 0.05))
    G["K"] = g

    g = p.canvas()
    mx = pick(74.0, 62.0)
    wm = v * pick(0.84, 0.74)
    p.corset_stem(g, mx, mx + wm * 0.62, 0.0, C, top_l=fl * 0.70, bot_l=fl * 0.78, bot_r=fl * 0.70)
    p.corset_stem(g, W - mx - wm, W - mx, 0.0, C, top_r=fl * 0.70, bot_l=fl * 0.70, bot_r=fl * 0.78)
    p.zigzag(g, [mx + wm * 0.35, c, W - mx - wm * 0.5 - 2], [C, C * 0.14, C], [p.tl * 0.86, p.tr * 1.02], pick(42, 56))
    G["M"] = g

    g = p.canvas()
    nx = L
    p.corset_stem(g, nx, nx + p.tr * 1.06, 0.0, C, top_l=fl * 0.82, bot_l=fl * 0.92, bot_r=fl * 0.92)
    p.corset_stem(g, W - nx - p.tr * 1.06, W - nx, 0.0, C, top_l=fl * 0.92, top_r=fl * 0.82, bot_r=fl * 0.72)
    one, two = (nx + p.tr * 0.55, C), (W - nx - p.tr * 0.55, 0.0)
    bar, edge = Bar.from_ends(one, two, level_width(one, two, p.tl * 0.96)), W - nx + fl * 0.72
    y = max((edge - bar.right(0.0)) / bar.slope, 0.0)  # the diagonal ends at the edge of the serif on which it stands
    y1 = min(C, C + (nx - fl * 0.82 - bar.left(C)) / bar.slope)  # and starts under the serif at its head, not beside it
    g.polygon([(bar.left(y1), y1), (bar.left(y1), C), (bar.right(C), C), (bar.right(y), y), (min(edge, bar.right(0.0)), 0.0), (bar.left(0.0), 0.0)])
    G["N"] = g

    g = p.canvas()  # Ŋ : the thin right stem of N sweeps on into the hook of j
    w, r = p.tr * 1.06, W - nx
    p.corset_stem(g, nx, nx + w, 0.0, C, top_l=fl * 0.82, bot_l=fl * 0.92, bot_r=fl * 0.92)
    run = p.hook(g, r - w, r, C, c - 60)
    contour(g, [*p.corset(r - w, r, C / 2).head(C, fl * 0.92, fl * 0.82), *run])
    one, x, wd = (nx + w * 0.52, C), r - w * 0.5, p.tl  # the lower edge of the diagonal ends in the middle of that stem, just below the line
    for _ in range(8):
        wd = level_width(one, (x + wd / 2, -40.0), p.tl * 0.96)
    bar = Bar.from_ends(one, (x + wd / 2, -40.0), wd)
    y = min(C, C + (nx - fl * 0.82 - bar.left(C)) / bar.slope)  # it starts under the serif, not beside it
    g.polygon([(bar.left(y), y), (bar.left(y), C), (bar.right(C), C), meet(bar, "right", Bar(x, r), "left"), (x, -40.0)])
    G["Eng"] = g

    g = p.canvas()
    ux, wr = L, p.tr * 1.15
    one, two = p.corset(ux, ux + v, 180.0 + (C - 180.0) * 0.52), p.corset(W - ux - wr, W - ux, 180.0 + (C - 180.0) * 0.52)
    contour(g, [
        *one.up(), *one.head(C, fl, fl * 0.74), *one.down(1.0), (ux + v, 236, -90, 1.04), (c, h - ov, 0, 1.04), (W - ux - wr, 236, 90, 1.0),
        *two.up(), *two.head(C, fl * 0.82, fl), *two.down(1.0), (W - ux, 232, -90, 1.04), (c, -ov, 180, 1.04), (ux, 232, 90, 1.0),
    ])
    G["U"] = g

    g = p.canvas()
    xs, ys = [OL + 14, c, OR - 14], [C, 0.0, C]
    p.zigzag(g, xs, ys, [p.tl, p.tr], pick(44, 58))
    (a, _), (e, _), w = p.legs(xs, ys, [p.tl, p.tr], pick(44, 58))[0]
    p.arched_bar(g, OL - 4, a + w / 2 + (e - a) * h * 0.98 / C, C - h * 0.5, arch=12, t=h * 0.96)
    p.arched_bar(g, OR - v - 16, OR + 4, C - h * 0.5, arch=12, t=h * 0.96)
    G["V"] = g

    g = p.canvas()
    wx = pick(42.0, 32.0)
    wl, wr = p.tl * 0.84, p.tr * 0.96
    p.zigzag(g, [wx, (wx + c) / 2, c, (c + W - wx) / 2, W - wx], [C, 0.0, C * 0.88, 0.0, C], [wl, wr, wl, wr], pick(38, 52))
    G["W"] = g

    g = p.canvas()
    p.crossed(g, OL + 18, C)
    G["X"] = g

    # Y : both arms run on into the edges of the stem
    g = p.canvas()
    yx, fork = OL + 14, C * 0.44
    w1, w2 = level_width((yx + 28, C), (c, fork), p.tl), level_width((W - yx - 28, C), (c, fork), p.tr)
    heavy, light = Bar.from_ends((yx + w1 * 0.45, C), (c - 4, fork - 12), w1), Bar.from_ends((W - yx - w2 * 0.45, C), (c + 4, fork - 12), w2)
    st = p.corset(c - hv, c + hv, (fork + 32) * 0.52)
    y1, y2 = ((c + k * hv - at(0.0)) / bar.slope for k, at, bar in ((-1, heavy.left, heavy), (1, light.right, light)))
    y = C - h * 0.5
    contour(g, [
        (heavy.left(y), y), (heavy.right(y), y), meet(heavy, "right", light, "left"), (light.left(y), y), (light.right(y), y), (st.xr, y2, (None, -97)),
        *st.down(), *st.foot(0.0, pick(114, 98), pick(114, 98)), *st.up(1.0), (st.xl, y1, (97, None)),
    ])
    p.arched_bar(g, yx - 10, heavy.right(C - h * 0.98), C - h * 0.5, arch=12, t=h * 0.96)
    p.arched_bar(g, light.left(C - h * 0.98), W - yx + 10, C - h * 0.5, arch=12, t=h * 0.96)
    G["Y"] = g

    return G
