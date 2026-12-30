"""Prague upright lowercase: a-z, þ ð ŋ, the dotless i, and the single-storey g (g.ss03)."""

from __future__ import annotations

import math

from grandmono.clipping import RIGHT, SIDE
from grandmono.drawing import GlyphCanvas
from grandmono.edges import Cap, add, cross_lines, edge, level_width, lerp, outline, root, sub, unit
from grandmono.metrics import StyleConfig
from grandmono.prague.kit import OVAL, SHOULDER, Chisel


def build_lowercase(s: StyleConfig) -> dict[str, GlyphCanvas]:
    p = Chisel(s)
    v, h, hv, pick = p.v, p.h, p.v / 2, p.pick
    W, c, xh, asc, desc, ov = p.W, p.c, p.xh, p.asc, p.desc, p.ov
    S, SR, O, OR, e = p.S, p.SR, p.O, p.OR, p.e
    yt, yb = xh + ov, -ov
    G: dict[str, GlyphCanvas] = {}

    # n h m u
    def arch(g, xs, xr, foot, top=yt, spring=pick(176.0, 190.0), **kw):
        one, two = p.shoulder(xs, xr, top - 2, spring, **kw)
        one.append((xr, p.H, -90))
        two.append((xr - kw.get("v", v), p.H, -90))
        p.band(g, one, two, foot=Cap.around(foot))

    for name, top in (("n", xh), ("h", asc)):
        g = p.canvas()
        p.post(g, S, S + v, p.foot(S, S + v, right=e * 0.86), p.flag(S, S + v, top))
        arch(g, S + v, SR, p.foot(SR - v, SR, left=e * 0.86))
        G[name] = g

    g = p.canvas()
    left, w, hm = pick(46.0, 38.0), v * pick(0.84, 0.74), h * pick(0.96, 0.90)
    out, inn = pick(16.0, 12.0), pick(20.0, 12.0)
    p.post(g, left, left + w, p.foot(left, left + w, left=out, right=inn), p.flag(left, left + w, xh, out))
    for x0, x1, l_, r_ in ((left + w, c + w / 2, inn, inn), (c + w / 2, W - left, inn, out)):
        arch(g, x0, x1, p.foot(x1 - w, x1, left=l_, right=r_), spring=pick(158.0, 170.0), v=w, h=hm, joint=xh * 0.085, reach=0.50, crest=0.67, low=1.70, rise=60.0)
    G["m"] = g

    g = p.canvas()  # u: the arch of n turned round, between two flags
    one, two = p.shoulder(S + v, SR, yt - 2, pick(176.0, 190.0))
    turn = lambda nodes: [(W - x, xh - y, a + 180, *k) for x, y, a, *k in nodes]  # noqa: E731
    one, two = turn(one), turn(two)
    head = p.flag(S, S + v, xh)
    one.append((S, head[-1][1], 90))
    two.append((S + v, head[0][1], 90))
    p.band(g, one, two, foot=Cap.around(head))
    p.post(g, SR - v, SR, p.foot(SR - v, SR, left=0), p.flag(SR - v, SR, xh))
    G["u"] = g

    g = g.copy()  # µ
    p.post(g, S, S + v, p.foot(S, S + v, desc, right=e * 1.05), p.flag(S, S + v, xh))
    G["mu"] = g

    # b d p q
    g = p.canvas()
    p.post(g, S, S + v, [(S, 0.0), (S + v, 0.0)], p.flag(S, S + v, asc))
    p.bowl(g, S + v, OR)
    G["b"] = g
    g = p.canvas()
    p.post(g, SR - v, SR, p.foot(SR - v, SR, left=0), p.flag(SR - v, SR, asc))
    p.bowl(g, SR - v, O)
    G["d"] = g
    g = p.canvas()
    p.post(g, S, S + v, p.foot(S, S + v, desc, right=e * 1.05), p.flag(S, S + v, xh))
    p.bowl(g, S + v, OR)
    G["p"] = g
    g = p.canvas()
    p.post(g, SR - v, SR, p.foot(SR - v, SR, desc, left=e * 1.05), [(SR, xh + 4), (SR - v, xh - 14)])
    p.bowl(g, SR - v, O)
    G["q"] = g

    # þ ŋ ð
    g = p.canvas()
    p.post(g, S, S + v, p.foot(S, S + v, desc, right=e * 1.05), p.flag(S, S + v, asc))
    p.bowl(g, S + v, OR)
    G["thorn"] = g

    g = p.canvas()
    p.post(g, S, S + v, p.foot(S, S + v, right=e * 0.86), p.flag(S, S + v, xh))
    one, two = p.shoulder(S + v, SR, yt - 2, pick(176.0, 190.0))
    right, left = hook_nodes(p, SR, c - pick(70, 76))
    p.band(g, one + right, two + left)
    G["eng"] = g

    g = p.canvas()
    eth(p, g, O, OR)
    G["eth"] = g

    # o c e s a
    g = p.canvas()
    p.leaning(g, O, OR, yb, yt)
    G["o"] = g

    d, lift = p.lean
    m = xh / 2
    g = p.canvas()
    top, low = p.beak("tr", OR - 22, yt, True), p.point("br", OR - 4, yb, 74.0, h * 0.62)
    p.band(
        g,
        [top[0], (c + 14, yt, 180), (O, m - 4, -90), (c + 28, yb, 0), low[0]],
        [top[1], (c - 4, yt - h, 180), (O + v * 1.03, m + lift, -90), (c + 44, yb + h, 0), low[1]],
    )
    G["c"] = g

    G["e"] = _e(p)
    G["s"] = s_curve(p, O + 24, OR - 22, yb, yt, v * pick(1.0, 0.96), h)
    G["a"] = _a(p)

    # f t j r: stems that turn into a hook
    g = p.canvas()
    x, top = c - 50, asc + 8
    tip = p.beak("tr", x + pick(248, 252), top, size=1.50, drop=26.0)
    foot = p.foot(x - hv, x + hv, left=pick(104, 88), right=pick(112, 94), H=p.H * 0.92)
    p.band(
        g,
        [(x - hv, p.H, 90), (x - hv, top - 196, 90), (x + 116, top, 0), tip[0]],
        [(x + hv, p.H, 90), (x + hv, top - 208, 90), (x + 138, top - h, 0), tip[1]],
        head=Cap.around(foot), square=OVAL * 1.03,
    )
    _cross(p, g, x - hv - pick(116, 98), x + hv + pick(150, 126), xh)
    g.center_x_in_cell()
    G["f"] = g

    g = p.canvas()
    x = c - 66
    tip = p.point("br", x + pick(262, 266), yb, 66.0, h * 0.60)
    a, b = (x - hv, xh + 112), (x + hv, xh + 146)  # the head is one slanting cut
    p.band(
        g,
        [(*a, -90), (x - hv, 184, -90), (x + 108, yb, 0), tip[0]],
        [(*b, -90), (x + hv, 172, -90), (x + 124, yb + h, 0), tip[1]],
        square=OVAL * 1.05,
    )
    g.polygon([(x - hv - pick(62, 52), xh - p.bar_h * 0.4), (x - hv - pick(62, 52), xh), (x - hv + 2, xh + pick(66, 60)), (x - hv + 2, xh - p.bar_h * 0.4)])
    _cross(p, g, x - hv - pick(112, 94), x + hv + pick(166, 138), xh)
    g.center_x_in_cell()
    G["t"] = g

    g = p.canvas()
    x = c + 82
    head = p.flag(x - hv, x + hv, xh, pick(168, 142), H=p.H * 0.95, T=p.blade)
    tip = p.beak("bl", x - pick(277, 262), desc - 4, size=1.40, drop=22.0)
    p.band(
        g,
        [(x + hv, head[0][1], -90), (x + hv, desc + 190, -90), (x - pick(130, 122), desc - 4, 180), tip[0]],
        [(x - hv, head[-1][1], -90), (x - hv, desc + 200, -90), (x - pick(154, 146), desc - 4 + h, 180), tip[1]],
        head=Cap.around(head), square=OVAL * 1.03,
    )
    g.diamond(x - 2, 706.0, *p.dot)
    g.center_x_in_cell()
    G["j"] = g

    g = p.canvas()
    x = pick(140.0, 118.0)
    p.post(g, x, x + v, p.foot(x, x + v, left=pick(72, 58), right=pick(118, 96), H=p.H * 0.96), p.flag(x, x + v, xh, pick(70, 56)))
    xs = x + v
    tip = p.beak("tr", x + pick(376, 392), yt, size=1.72, drop=24.0, slant=10.0, a=(26.0, 58.0))
    joint = xh * 0.15
    p.band(
        g,
        [root((xs, xh - joint, 48)), (xs, xh - joint, 48), (xs + pick(168, 162), yt, 0), tip[0]],
        [root((xs, xh - joint - p.join * 1.56, 58)), (xs, xh - joint - p.join * 1.56, 58), (xs + pick(160, 154), yt - h, 0), tip[1]],
    )
    g.center_x_in_cell()
    G["r"] = g

    # i l
    for name, dotted in (("i", True), ("dotlessi", False)):
        g = p.canvas()
        x = c + 10
        p.post(
            g, x - hv, x + hv, p.foot(x - hv, x + hv, left=pick(158, 134), right=pick(158, 134), T=p.blade),
            p.flag(x - hv, x + hv, xh, pick(150, 126), H=p.H * 0.95, T=p.blade),
        )
        if dotted:
            g.diamond(x - 2, 706.0, *p.dot)
        g.center_x_in_cell()
        G[name] = g

    g = p.canvas()
    x = c - 26
    head = p.flag(x - hv, x + hv, asc, pick(134, 112), H=p.H * 0.95, T=p.blade)
    tip = p.point("br", x + pick(236, 238), yb, 66.0, h * 0.60)
    p.band(
        g,
        [(x - hv, head[-1][1], -90), (x - hv, 184, -90), (x + 96, yb, 0), tip[0]],
        [(x + hv, head[0][1], -90), (x + hv, 172, -90), (x + 112, yb + h, 0), tip[1]],
        head=Cap.around(head), square=OVAL * 1.05,
    )
    g.center_x_in_cell()
    G["l"] = g

    # k v w x y z
    g = p.canvas()
    p.post(g, S, S + v, p.foot(S, S + v, right=e * 0.66), p.flag(S, S + v, asc))
    limbs(p, g, S + v, SR + 2, SR + pick(38, 28), xh, 0.395, 0.36)
    G["k"] = g

    G["v"] = vee(p, xh, pick(70.0, 60.0), pick(38.0, 30.0))
    G["w"] = double_vee(p, xh)

    g = p.canvas()
    x = pick(84.0, 72.0)
    a, b = ((x + p.tl * 0.58, xh), (W - x - p.tl * 0.58 + 4, 0.0)), ((W - x - p.tr * 0.62, xh), (x + p.tr * 0.62, 0.0))
    wa, wb = level_width(*a, p.tl), level_width(*b, p.tr)
    for (q, r), w in ((a, wa), (b, wb)):
        g.polygon(p.slope(q, r, w))
    out, inn = pick(48, 38), pick(26, 18)
    p.head_on(g, *a, wa, out, inn)
    p.foot_on(g, *reversed(a), wa, inn, out)
    p.head_on(g, *b, wb, inn, out)
    p.foot_on(g, *reversed(b), wb, out, inn)
    G["x"] = g

    g = p.canvas()
    x = pick(70.0, 60.0)
    b = ((W - x - p.tr * 0.56, xh), (pick(196.0, 200.0), desc))
    wb = level_width(*b, p.tr)
    left = (x + p.tl * 0.56, xh)
    meet_y = 36.0
    mx = b[0][0] + (b[1][0] - b[0][0]) * (xh - meet_y) / (xh - desc)
    wa = level_width(left, (mx, meet_y), p.tl)
    g.polygon(p.slope(*b, wb))
    d = unit(sub((mx, meet_y), left))
    p.quad(g, *p.slope(left, add((mx, meet_y), d, 60), wa), clip=[SIDE(b[1], b[0])])
    p.head_on(g, left, (mx, meet_y), wa, pick(38, 30), pick(30, 22))
    p.head_on(g, *b, wb, pick(30, 22), pick(38, 30))
    p.foot_on(g, b[1], b[0], wb, pick(96, 82), 0, H=p.H * 0.92, T=p.blade)
    G["y"] = g

    G["z"] = zed(p, xh, pick(78.0, 68.0))

    G["g"] = _spectacle_g(p)
    g = p.canvas()  # one storey: the bowl of q on a stem that hooks to the left
    p.bowl(g, SR - v, O, 6, xh)
    tip = p.beak("bl", O + 26, desc - 4, size=1.40, drop=22.0)
    p.band(
        g,
        [(SR, xh + 4, -90), (SR, desc + 190, -90), (c + 34, desc - 4, 180), tip[0]],
        [(SR - v, xh - 14, -90), (SR - v, desc + 200, -90), (c + 10, desc - 4 + h, 180), tip[1]],
        square=OVAL * 1.03,
    )
    G["g.ss03"] = g
    return G


def hook_nodes(p: Chisel, xr: float, x_end: float, v: float | None = None) -> tuple[list, list]:
    """The right and the left edge of a stem that hooks to the left below the line and swells into a beak at x_end."""
    v, low = p.v if v is None else v, p.desc - 4
    tip = p.beak("bl", x_end, low, size=1.40, drop=22.0)
    return [(xr, low + 194, -90), (xr - 166, low, 180), tip[0]], [(xr - v, low + 204, -90), (xr - 190, low + p.h, 180), tip[1]]


def eth(p: Chisel, g: GlyphCanvas, xl: float, xr: float) -> None:
    """ð: the right side of an o runs on upwards and leans back over it, under a slanting bar."""
    c, v, y1 = p.c, p.v, p.xh - 34
    p.leaning(g, xl, xr, -p.ov, y1)
    p.trace(g, [
        (c - 118, p.asc - p.h * 0.10, -30, p.h * 0.92), (c + 74, p.asc - 158, -46, p.mean * 0.92), (xr - v / 2, (y1 - p.ov) / 2 + p.lean[1] * 0.15, -90, v),
    ], square=1.0, cut_start=True)
    g.capsule((c - 92, p.asc - 172), (c + 148, p.asc - 86), p.bar_h * p.pick(0.92, 0.84), cap="soft")


def _cross(p: Chisel, g: GlyphCanvas, x0: float, x1: float, y: float) -> None:
    """The bar of f and t: level, cut at a slant on the right like the end of a carved stroke."""
    b = p.bar_h
    g.polygon([(x0, y - b), (x0, y), (x1, y), (x1 - b * 0.42, y - b)])


# ----------------------------------------------------------------------
# shapes the capitals share
# ----------------------------------------------------------------------


def limbs(p: Chisel, g: GlyphCanvas, xs, x_arm, x_leg, top, meet, branch) -> None:
    """Arm and leg of k and K: a thin arm with a wedge head, and a leg that swells and runs out on the line."""
    thin, thick = p.tr, p.tl * 1.02
    head = (x_arm - thin * 0.62 - p.pick(30, 22), top)
    joint = (xs, top * meet)
    w = level_width(head, joint, thin)
    d = unit(sub(joint, head))
    inside = add(joint, d, (w / 2 + 6) / -d[0])
    p.quad(g, *p.slope(head, inside, w), clip=[RIGHT(xs - p.v * 0.5)])
    p.head_on(g, head, inside, w, p.pick(28, 20), p.pick(40, 30))
    start = lerp(joint, head, branch)
    leg(p, g, start, x_leg, (head, inside), thick)


def leg(p: Chisel, g: GlyphCanvas, start, x_tip, along, thick) -> None:
    """A leg that swells on its way down and runs out in a point on the line, the way the last stroke of a character does.

    start: where its middle leaves the stroke `along` (two points of its middle); x_tip: its point.
    """
    heel = x_tip - p.pick(78.0, 62.0)
    foot = (heel - thick * 0.42, 0.0)
    d = unit(sub(foot, start))
    n = (-d[1], d[0])
    t0, t1 = thick * 0.80, thick * 1.06
    a, b = add(start, d, -50), foot
    left0, right0 = add(a, n, -t0 / 2), add(a, n, t0 / 2)
    left1, right1 = add(b, n, -t1 / 2), add(b, n, t1 / 2)
    # the lower edge runs straight to the line; the upper edge bends out into the point
    low = cross_lines(left0, sub(left1, left0), (0, 0), (1, 0))[0]
    on_edge = lambda y: cross_lines(right0, sub(right1, right0), (0, y), (1, 0))[0]  # noqa: E731
    pts = [("L", on_edge(p.H * 1.75)), ("C", on_edge(p.H * 0.72), (x_tip - p.pick(44, 36), p.T + 13), (x_tip, p.T)), ("L", (x_tip, 0.0)), ("L", low)]
    outline(g, left0, [("L", right0)] + pts, clip=[SIDE(*along)])


def legs(p: Chisel, xs, ys, ts, flat) -> list:
    """(middle of the top, middle of the bottom, level width) of every stroke that `zigzag` draws."""
    return [(a, b, w) if a[1] > b[1] else (b, a, w) for a, b, w in p.legs(xs, ys, ts, flat)]


def vee(p: Chisel, top, x, reach) -> GlyphCanvas:
    """v and V: a heavy stroke down, a light one up."""
    g, c, flat = p.canvas(), p.c + 6, p.pick(52.0, 72.0)
    xs, ys, ts = [x, c, p.W - x], [top, 0.0, top], [p.tl, p.tr]
    p.zigzag(g, xs, ys, ts, flat)
    a, b = legs(p, xs, ys, ts, flat)
    p.head_on(g, *a, reach, reach * 0.80)
    p.head_on(g, *b, reach * 0.80, reach)
    return g


def double_vee(p: Chisel, top) -> GlyphCanvas:
    g, c, pick = p.canvas(), p.c, p.pick
    L = pick(46.0, 38.0)
    R, reach, H = p.W - L, pick(16.0, 12.0), p.H * 0.74
    t1, t2, q, flat = p.tl * pick(0.84, 0.74), p.tr * pick(0.94, 0.86), (R - L) * 0.262, pick(54.0, 68.0)
    xs, ys, ts = [L, L + q, c, R - q, R], [top, 0.0, top * 0.86, 0.0, top], [t1, t2, t1, t2]
    p.zigzag(g, xs, ys, ts, flat)
    k = legs(p, xs, ys, ts, flat)
    p.head_on(g, *k[0], reach, pick(20, 12), H)
    p.head_on(g, *k[-1], pick(20, 12), reach, H)
    return g


def zed(p: Chisel, top, x) -> GlyphCanvas:
    """z and Z: level strokes with a beak at their free ends, and a heavy diagonal."""
    g, W, b = p.canvas(), p.W, p.bar_h
    x0, x1 = x, W - x
    t = p.tl * p.pick(0.90, 0.86)
    w = level_width((x1, top - b), (x0, b), t)
    k = p.pick(52.0, 46.0)
    outline(g, (x0, top), [
        ("L", (x1, top)), ("L", (x1, top - b * 0.9)), ("L", (x0 + w, b)), ("L", (x1 - k, b)), ("L", (x1 + 6, b + k)), ("L", (x1 + 6, 0.0)),
        ("L", (x0, 0.0)), ("L", (x0, b * 0.9)), ("L", (x1 - w, top - b)), ("L", (x0 + k, top - b)), ("L", (x0 - 6, top - b - k)), ("L", (x0 - 6, top)),
    ])
    return g


# ----------------------------------------------------------------------
# a e s g
# ----------------------------------------------------------------------


def _a(p: Chisel) -> GlyphCanvas:
    g = p.canvas()
    v, h, c, xh, pick = p.v, p.h, p.c, p.xh, p.pick
    left, right = p.O + 4, p.SR - pick(8, 6)
    yt, yb, xi = xh + p.ov, -p.ov, right - v
    # the shoulder comes from a beak on the left, turns hard and stands on a foot that runs out to the right
    tip = p.beak("tl", left + 34, yt, True, size=1.55, drop=34.0)
    p.band(
        g,
        [tip[0], (c + 6, yt, 0, SHOULDER), (right, xh - 170, -90), (right, p.H, -90)],
        [tip[1], (c - 14, yt - h, 0, 1.0), (xi, xh - 200, -90), (xi, p.H, -90)],
        foot=Cap.around(p.foot(xi, right, left=0, right=p.e * 1.02)),
    )
    # the bowl hangs from the stem and leans
    roof, w = xh * pick(0.596, 0.580), h * pick(0.98, 0.92)
    p.band(
        g,
        [(xi + 40, roof + 4, 180), (c + 10, roof - 8, 188), (left, 148, -90), (c - 58, yb, 0), (xi, 62, 40), root((xi, 62, 40), 1)],
        [(xi + 40, roof - w + 4, 180), (c + 18, roof - w - 8, 188), (left + v, 162, -90), (c - 26, yb + h, 0),
         (xi, 62 + p.join * 1.2, 50), root((xi, 62 + p.join * 1.2, 50), 1)],
    )
    return g


def _e(p: Chisel) -> GlyphCanvas:
    g = p.canvas()
    v, h, c, xh, pick = p.v, p.h, p.c, p.xh, p.pick
    left, right, lift = p.O, p.OR - 4, p.lean[1]
    yt, yb, m = xh + p.ov, -p.ov, xh / 2
    bar = p.bar_h * pick(0.98, 0.90)
    b0 = xh * pick(0.505, 0.515) - bar / 2
    b1, vr = b0 + bar, v * pick(0.94, 0.90)
    low = p.point("br", right - 4, yb, 78.0, h * 0.62)
    p.band(
        g,
        [(right, b0, 90), (right, m + 28, 90), (c - 4, yt, 180), (left, m - 4, -90), (c + 26, yb, 0), low[0]],
        [(left + v, b0, -90), (left + v * 1.02, m - 12, -90), (c + 46, yb + h, 0), low[1]],
    )
    eye = [(right - vr, b1, 90), (right - vr, m + 24, 90), (c - 14, yt - h, 180), (left + v * 1.0, m + lift + 6, -90), (left + v, b1, -90)]
    outline(g, (left + v, b1), [("L", (right - vr, b1))] + edge(eye, OVAL), hole=True)
    return g


def s_curve(p: Chisel, xl, xr, y0, y1, v, h, size=1.60) -> GlyphCanvas:
    """s and S: thin arms that end in beaks, and a heavy spine."""
    g = p.canvas()
    c, m, H = (xl + xr) / 2, (y0 + y1) / 2 + (y1 - y0) * 0.008, y1 - y0
    top, low = p.beak("tr", xr - 14, y1, True, size=size, drop=26.0, h=h), p.beak("bl", xl + 8, y0, size=size, drop=26.0, h=h)
    phi = -20.0 if H < 640 else -27.0
    n = (math.cos(math.radians(phi + 90)) * v * 0.53, math.sin(math.radians(phi + 90)) * v * 0.53)
    a, b = (c - n[0], m - n[1]), (c + n[0], m + n[1])
    vl = v * 0.94
    p.band(
        g,
        [top[0], (c - 2, y1, 180), (xl + 4, y1 - H * 0.265, -90), (*a, phi), (xr - vl, y0 + H * 0.232, -90), (c - 12, y0 + h, 180), low[1]],
        [top[1], (c + 6, y1 - h, 180), (xl + 4 + vl, y1 - H * 0.240, -90), (*b, phi), (xr, y0 + H * 0.268, -90), (c - 2, y0, 180), low[0]],
    )
    return g


def _spectacle_g(p: Chisel) -> GlyphCanvas:
    """Two storeys: a leaning bowl with an ear, and a link that swings into the wide loop below."""
    g = p.canvas()
    left, right, xh, pick = p.O - 2, p.OR + 2, p.xh, p.pick
    v, h = p.v * pick(0.94, 0.84), p.h * pick(0.96, 0.84)
    ul, ur, y0, y1 = left + 22, right - 82, pick(212.0, 204.0), xh + p.ov
    p.leaning(g, ul, ur, y0, y1, v, h, 0.62)
    # lower loop: heavier at the bottom left and the top right, like every round
    b0, b1 = p.desc - 14, pick(78.0, 86.0)
    cx, m, d = (left + right) / 2, (b0 + b1) / 2, 34.0
    outer = [(cx - 4, b1, 0), (right - 2, m + 4, -90), (cx, b0, 180), (left + 2, m - 6, 90)]
    inner = [(cx - d, b1 - h, 0), (right - 2 - v * 0.90, m - 6, -90), (cx + d * 0.6, b0 + h, 180), (left + 2 + v * 0.92, m + 6, 90)]
    outline(g, outer[0][:2], edge(outer + outer[:1], 1.12))
    outline(g, inner[0][:2], edge(inner + inner[:1], 1.10), True)
    # link
    x, k = ul + (ur - ul) * 0.15, left + 34
    p.band(
        g,
        [(x + 30, y0 + 58, 218), (x - 2, y0 + 30, 214), (k, 132, -90), (k + 96, 8, -22)],
        [(x + 104, y0 + 28, 205), (x + 72, y0 + 10, 205), (k + 80, 124, -90), (k + 180, b1 - 34, -12)],
        square=1.0,
    )
    # ear: a wedge that grows out of the bowl
    x = (ul + ur) / 2 + (ur - ul) * 0.24
    g.polygon([(x, y1 - h * 0.5), (x + 30, y1 - 3), (right + 2, y1 + 10), (right + 2, y1 + 10 - p.h * pick(0.96, 0.84)), (x + 54, y1 - h * 1.42)])
    return g
