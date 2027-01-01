"""Digits 0-9 and zero alternates (starburst default, ss01 slashed, ss02 pearl) of Grand Mono Paris (1900 Art Nouveau)."""

from __future__ import annotations

import math

from grandmono.drawing import GlyphCanvas
from grandmono.edges import level_width, polar
from grandmono.metrics import StyleConfig
from grandmono.nodes import contour
from grandmono.paris.kit import Atelier


def build_digits(s: StyleConfig) -> dict[str, GlyphCanvas]:
    p = Atelier(s)
    pick = p.pick
    p.v, p.h = p.v * 1.02, p.h * 1.02
    p.r, p.bar = p.v * 1.04, p.h * 1.04
    v, h, hv = p.v, p.h, p.v / 2
    W, c, C, ov, pr = p.W, p.c, float(s.fig_height), p.ov, p.R
    top, low = C + ov, -ov
    L, R = pick(50.0, 40.0), W - pick(50.0, 40.0)
    G: dict[str, GlyphCanvas] = {}

    # 0 : high-waisted Parisian blossom + 4-point concave star (default), slashed (ss01), pearl (ss02)
    for name in ("zero", "zero.ss01", "zero.ss02"):
        g = p.canvas()
        p.blossom_ring(g, L, R, low, top, p.r, h)
        if name == "zero":
            p.star(g, c, C * 0.52, pick(76, 82), pick(126, 134))
        elif name == "zero.ss01":
            # 4-corner straight slash strictly inside left & right velvet flanks of blossom_ring!
            w_sl = h * pick(1.12, 1.04)
            x1, y1 = L + p.r * 0.50, C * 0.28
            x2, y2 = R - p.r * 0.50, C * 0.72
            ang = math.atan2(y2 - y1, x2 - x1)
            nx, ny = -math.sin(ang) * w_sl * 0.5, math.cos(ang) * w_sl * 0.5
            g.polygon([
                (x1 + nx, y1 + ny), (x2 + nx, y2 + ny),
                (x2 - nx, y2 - ny), (x1 - nx, y1 - ny),
            ])
        else:
            p.bead(g, c, C * 0.52, pick(54, 62))
        G[name] = g

    # 1 : corset-waisted pillar + graceful French nose + wide flared floral foot
    g = p.canvas()
    x = c + 12
    p.corset_stem(g, x - hv, x + hv, 0.0, C, bot_l=pick(136, 118), bot_r=pick(136, 118))
    dip = (h - 44.0) * 0.55  # the heavier the nose, the lower it starts, so that it does not fill the corner under the head
    p.trace(g, [(x - hv - 124, C - 94 - dip, 36, h * 1.02), (x + hv * 0.2, C - 6 - dip, 46, h * 1.04)], square=1.0, clip=((0.0, 1.0, C - 8),))
    g.center_x_in_cell()
    G["one"] = g

    # 2 : seamless tangent pearl top + arched Art Nouveau base resting flush on baseline
    g = p.canvas()
    p2_x, p2_y, p2_r = L + 48, C - 122, pr * 0.90
    po, pi = p.pearl_join(p2_x, p2_y, p2_r, 138.0, 48.0)
    rise = h * 0.40  # the diagonal ends inside the base, whose lower edge is arched
    p.band(
        g,
        [po, (c, top, 0), (R - 14, C * 0.72, -90), (L + v * 1.15 + rise * 1.035, h * 0.25 + rise, 224)],
        [pi, (c, top - h, 0), (R - 14 - p.r, C * 0.72, -90), (L + 2 + rise * 1.035, h * 0.25 + rise, 224)],
        square=1.04,
    )
    p.bead(g, p2_x, p2_y, p2_r)
    p.arched_bar(g, L, R + 2, h * 0.5, arch=22.0, t=h * 1.06)
    G["two"] = g

    # 3 : twin seamless tangent pearls + high-waisted French curves
    g = p.canvas()
    waist = C * 0.56
    p3t_x, p3t_y, p3t_r = L + pick(48.0, 56.0), C - 110, pr * pick(0.84, 0.78)
    p3b_x, p3b_y, p3b_r = L + pick(46.0, 56.0), 110, pr * pick(0.90, 0.84)
    pot, pit = p.pearl_join(p3t_x, p3t_y, p3t_r, 138.0, 48.0)
    pob, pib = p.pearl_join(p3b_x, p3b_y, p3b_r, 222.0, 132.0)
    p.band(
        g,
        [pot, (c + 4, top, 0), (R - 18, C * 0.76, -90), (c + 6, waist - h * 0.45, 180), (c - 64, waist - h * 0.45, 180)],
        [pit, (c, top - h, 0), (R - 18 - p.r, C * 0.76, -90), (c + 4, waist + h * 0.45, 180), (c - 64, waist + h * 0.45, 180)],
        square=1.04,
    )
    p.bead(g, p3t_x, p3t_y, p3t_r)
    p.band(
        g,
        [(c - 64, waist + h * 0.45, 0), (c + 12, waist + h * 0.45, 0), (R, C * 0.28, -90), (c, low, 180), pob],
        [(c - 64, waist - h * 0.45, 0), (c + 8, waist - h * 0.45, 0), (R - p.r, C * 0.28, -90), (c, low + h, 180), pib],
        square=1.04,
    )
    p.bead(g, p3b_x, p3b_y, p3b_r)
    G["three"] = g

    # 4 : corset vertical pillar + arched crossbar
    g = p.canvas()
    fx, fy = R - pick(118, 106) - v, pick(188.0, 176.0)
    p.corset_stem(g, fx, fx + v, 0.0, C, bot_l=pick(84, 72), bot_r=pick(84, 72))
    left, apex = L, fx + v * 0.62
    w = level_width((left, fy), (apex, C), p.tr * 1.12)
    g.polygon([(left, fy + h * 1.02), (apex - w * 0.6, C), (min(apex + w * 0.4, fx + v - 4.0), C), (left + w, fy + h * 0.4), (left, fy + h * 0.4)])
    p.arched_bar(g, left, R + 2, fy + h * 0.5, arch=18.0, t=h * 1.04)
    G["four"] = g

    # 5 : arched Art Nouveau canopy + seamless flush corner & tangent pearl bottom
    g = p.canvas()
    x5, y5 = L + pick(30, 22), C * 0.62
    p5_x, p5_y, p5_r = L + pick(46.0, 56.0), 110, pr * pick(0.90, 0.84)
    pob, pib = p.pearl_join(p5_x, p5_y, p5_r, 222.0, 132.0)
    y7 = top - 28.0 - h * 0.52
    p.arched_bar(g, x5, R - 12, y7, arch=28.0, t=h * 1.04)
    st = p.corset(x5, x5 + p.tr * 1.18, (C * 0.40 + y7) * 0.52)
    contour(g, [*st.up(1.04), (st.xl, y7 - h * 0.52, (90, None)), (st.xl, y7), (st.xr, y7), (st.xr, y7 - h * 0.18, (None, -97)), *st.down(1.04), *st.foot(C * 0.40)])
    p.band(
        g,
        [(x5 + 24, y5 - 15, 22), (c + 16, y5, 0), (R, C * 0.30, -90), (c, low, 180), pob],
        [(x5 + 24, y5 - 15 - h, 24), (c + 8, y5 - h, 0), (R - p.r, C * 0.30, -90), (c, low + h, 180), pib],
        square=1.04,
    )
    p.bead(g, p5_x, p5_y, p5_r)
    G["five"] = g

    # 6 & 9 : high-waisted blossom + sweeping hood with seamless tangent pearl
    y6 = C * 0.60
    g = p.canvas()
    p6_x, p6_y, p6_r = R - 46, top - 96, pr * 0.88
    po, pi = p.pearl_join(p6_x, p6_y, p6_r, 42.0, -48.0)
    p.blossom_ring(g, L, R, low, y6, p.r, h)
    p.band(
        g,
        [(L, low + (y6 - low) * 0.535, 90), (L, C * 0.70, 90), (c + 16, top, 0), po],
        [(L + p.r, low + (y6 - low) * 0.515, 90), (L + p.r, C * 0.71, 90), (c + 14, top - h, 0), pi],
        square=1.04,
    )
    p.bead(g, p6_x, p6_y, p6_r)
    G["six"] = g

    g9 = g.copy()
    g9.scale(-1.0, -1.0, W * 0.5, C * 0.5)
    G["nine"] = g9

    # 7 : Paris Métro arched top bar with pearl + curved velvet leg
    g = p.canvas()
    y7, t7 = top - 30.0 - h * 0.53, h * 1.06
    p.arched_bar(g, L, R - 4, y7, arch=30.0, t=t7, left=(L + pick(34.0, 40.0), C - 76, pr * pick(0.82, 0.74)))
    # the leg hangs from the right end of the canopy, on the corner, and stands level on the baseline
    mid = [(R - pick(52.0, 66.0), C - h * 0.4 - 8.0, -118, v * 0.96), (c + 10, C * 0.44, -108, v * 0.98), (c - 34, 0.0, -98, v * 0.96)]
    one, two = ([(px + k * n[0], py + k * n[1], a) for px, py, a, t in mid for n in (polar(a + 90.0, t / 2),)] for k in (1, -1))
    lift = math.tan(math.radians(8.0))
    one[2], two[2] = ((px - py * lift, 0.0, a) for px, py, a in (one[2], two[2]))
    corner = (R - 4, y7 - t7 / 2)
    fall = math.degrees(math.atan2(one[1][1] - corner[1], one[1][0] - corner[0]))
    one[0], two[0] = (*corner, fall - 0.9 * (one[1][2] - fall)), (two[0][0] - 12.0, two[0][1] - 22.6, two[0][2])
    contour(g, [
        (R - 4, y7), (*one[0][:2], (None, one[0][2]), 1.02), (*one[1], 1.02), (*one[2][:2], (one[2][2], None)), (*two[2][:2], (None, 82), 1.02), (*two[1][:2], 72, 1.02), (*two[0][:2], (62, None)),
    ])
    G["seven"] = g

    # 8 : twin stacked high-waisted Parisian blossoms
    g = p.canvas()
    waist8 = C * 0.56
    p.blossom_ring(g, L + 22, R - 22, waist8 - h * 0.46, top, p.r * 0.94, h * 0.94)
    p.blossom_ring(g, L, R, low, waist8 + h * 0.46, p.r, h * 0.96)
    G["eight"] = g

    return G
