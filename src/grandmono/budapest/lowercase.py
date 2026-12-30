"""Budapest upright lowercase: a-z, þ ð ŋ, the dotless i, and the two-storey g (g.ss03).

One cutter draws them all: no serifs, rounds that lean towards a square, and arms that run out level.
"""

from __future__ import annotations

import math

from grandmono.budapest.kit import SQUARE, Cutter
from grandmono.clipping import RIGHT, SIDE
from grandmono.drawing import GlyphCanvas
from grandmono.edges import add, edge, inner_square, level_width, lerp, outline, polar, root, sub, unit
from grandmono.metrics import StyleConfig


def build_lowercase(s: StyleConfig) -> dict[str, GlyphCanvas]:
    p = Cutter(s)
    v, h, hv, pick = p.v, p.h, p.v / 2, p.pick
    W, c, xh, asc, ov = p.W, p.c, p.xh, p.asc, p.ov
    SL, SR, OL, OR = p.stem_x, p.W - p.stem_x, p.round_x, p.W - p.round_x
    yt, yb, t = xh + ov, -ov, p.mean * 1.01
    G: dict[str, GlyphCanvas] = {}

    # n h m u
    for name, top in (("n", xh), ("h", asc)):
        g = p.canvas()
        p.stem(g, SL, SL + v, 0, top)
        p.arch(g, SL + v, SR)
        G[name] = g

    g = p.canvas()
    left, w, thin = p.m_x, v * pick(0.86, 0.74), h * pick(0.95, 0.90)
    p.stem(g, left, left + w, 0, xh)
    for x0, x1 in ((left + w, c + w / 2), (c + w / 2, W - left)):
        p.arch(g, x0, x1, w, thin, spring=158.0, joint=38.0)
    G["m"] = g

    g = p.canvas()
    p.stem(g, SR - v, SR, 0, xh)
    p.arch(g, SL + v, SR, turned=True)
    G["u"] = g

    g = g.copy()  # µ
    p.stem(g, SL, SL + v, p.desc, xh)
    G["mu"] = g

    # b d p q
    for name, on_left, y0, y1 in (("b", True, 0, asc), ("p", True, p.desc, xh), ("d", False, 0, asc), ("q", False, p.desc, xh)):
        g = p.canvas()
        x = SL if on_left else SR - v
        p.stem(g, x, x + v, y0, y1)
        p.bowl(g, x + v if on_left else x, OR - 1 if on_left else OL + 1)
        G[name] = g

    # þ ŋ ð
    g = p.canvas()
    p.stem(g, SL, SL + v, p.desc, asc)
    p.bowl(g, SL + v, OR - 1)
    G["thorn"] = g

    g = p.canvas()
    p.stem(g, SL, SL + v, 0, xh)
    p.arch(g, SL + v, SR, foot=hook_nodes(p, SR, p.desc, c - 60))
    G["eng"] = g

    g = p.canvas()
    eth(p, g, OL, OR)
    G["eth"] = g

    # o c e s a
    g = p.canvas()
    p.ring(g, OL, OR, yb, yt)
    G["o"] = g

    g = p.canvas()
    open_round(p, g, OL + 4, OR - 22, yb, yt)
    G["c"] = g

    G["e"] = round_e(p)

    g = p.canvas()
    s_curve(p, g, OL + 14, OR - 14, yb, yt, v * pick(0.985, 0.96), h, -11.0, 12.0)
    G["s"] = g

    G["a"] = _a(p)

    # f t j r l i: a stem that turns into a level arm
    g = p.canvas()
    x, top = c - 44, asc + 4
    outer, inner = p.tip("tr", x + pick(244, 250), top)
    p.band(
        g,
        [(x - hv, 0, 90), (x - hv, top - 176, 90), (x + 122, top, 0), outer],
        [(x + hv, 0, 90), (x + hv, top - 172, 90), (x + 130, top - h, 0), inner],
        fit=[(1, 1, t)],
    )
    p.bar(g, x - hv - pick(122, 104), x + hv + pick(172, 146), xh - h * 0.98, xh)
    g.center_x_in_cell()
    G["f"] = g

    g = p.canvas()
    x = c - 62
    _tail(p, g, x, xh + 150, pick(258, 264))
    p.bar(g, x - hv - pick(112, 94), x + hv + pick(196, 164), xh - h * 0.98, xh)
    g.center_x_in_cell()
    G["t"] = g

    g = p.canvas()
    x, low = c + 88, p.desc
    _hook(p, g, x + hv, xh, low, x - pick(250, 257))
    p.bar(g, x - hv - pick(160, 140), x, xh - h * 0.98, xh)
    _dot(p, g, x)
    g.center_x_in_cell()
    G["j"] = g

    g = p.canvas()
    x = pick(122.0, 106.0)
    xs, low = x + v, 44 + h * 1.17
    outer, inner = p.tip("tr", x + pick(384, 398), yt)
    p.stem(g, x, xs, 0, xh)
    p.band(
        g,
        [root((xs, xh - 44, 47)), (xs, xh - 44, 47), (xs + pick(156, 148), yt, 0), outer],
        [root((xs, xh - low, 62)), (xs, xh - low, 62), (xs + pick(160, 152), yt - h, 0), inner],
    )
    g.center_x_in_cell()
    G["r"] = g

    for name, top, dotted in (("i", xh, True), ("dotlessi", xh, False), ("l", asc, False)):
        g = p.canvas()
        x = c - 30
        _tail(p, g, x, top, pick(226, 230))
        p.bar(g, x - hv - pick(126, 108), x, top - h * 0.98, top)
        if dotted:
            _dot(p, g, x)
        g.center_x_in_cell()
        G[name] = g

    # k v w x y z
    g = p.canvas()
    p.stem(g, SL, SL + v, 0, asc)
    arm_and_leg(p, g, SL + v, pick(536.5, 548.0), pick(550.0, 558.0), xh, 0.34, 0.42)
    G["k"] = g

    g = p.canvas()
    p.zigzag(g, [p.v_x, c, W - p.v_x], [xh, 0, xh], [p.thick, p.thin], p.flat)
    G["v"] = g

    g = p.canvas()
    L, R = p.w_x, W - p.w_x
    q, t1, t2 = (R - L) * 0.262, p.thick * pick(0.90, 0.80), p.thin * pick(0.94, 0.80)
    p.zigzag(g, [L, L + q, c, R - q, R], [xh, 0, xh, 0, xh], [t1, t2, t1, t2], p.flat * 0.84)
    G["w"] = g

    G["x"] = saltire(p, p.v_x + 4, xh, 2, 1.0)

    g = p.canvas()  # y: a u whose right stem runs on below the line, like that of g
    p.arch(g, SL + v, SR, turned=True)
    _hook(p, g, SR, xh, p.desc, OL + 40)
    G["y"] = g

    g = p.canvas()
    zed(p, g, p.z_x, W - p.z_x, xh, h * 0.98, p.thick * 0.97)
    G["z"] = g

    g = p.canvas()  # g: the bowl of q on the same stem
    p.bowl(g, SR - v, OL + 1, 4, xh)
    _hook(p, g, SR, xh, p.desc, OL + 40)
    G["g"] = g
    G["g.ss03"] = _spectacle_g(p)
    return G


def _tail(p: Cutter, g: GlyphCanvas, x: float, top: float, reach: float) -> None:
    """t l i: a stem around x that turns to the right on the line and runs out level, `reach` from its middle."""
    hv, h, yb = p.v / 2, p.h, -p.ov * 0.5
    outer, inner = p.tip("br", x + reach, yb, drop=5.0)
    p.band(
        g,
        [(x - hv, top, -90), (x - hv, yb + 176, -90), (x + 122, yb, 0), outer],
        [(x + hv, top, -90), (x + hv, yb + 172, -90), (x + 130, yb + h, 0), inner],
        fit=[(1, 1, p.mean * 1.01)],
    )


def hook_nodes(p: Cutter, xr: float, low: float, x_end: float, v: float | None = None) -> tuple[list, list]:
    """The right and the left edge of a stem that turns to the left below the line and runs out level to x_end."""
    v, h = p.v if v is None else v, p.h
    outer, inner = p.tip("bl", x_end, low, drop=5.0)
    return [(xr, low + 178, -90), (xr - 168, low, 180), outer], [(xr - v, low + 174, -90), (xr - 176, low + h, 180), inner]


def _hook(p: Cutter, g: GlyphCanvas, xr: float, top: float, low: float, x_end: float) -> None:
    """j g y: a stem with its right edge at xr on such a hook."""
    right, left = hook_nodes(p, xr, low, x_end)
    p.band(g, [(xr, top, -90), *right], [(xr - p.v, top, -90), *left], fit=[(1, 1, p.mean * 1.01)])


def _dot(p: Cutter, g: GlyphCanvas, x: float) -> None:
    """The dot of i and j: the bit goes straight down."""
    r = p.pick(62.0, 78.0)
    g.oval(x, p.pick(690.0, 700.0), r, r, k=0.5523)


def eth(p: Cutter, g: GlyphCanvas, xl: float, xr: float) -> None:
    """ð: the right side of an o runs on upwards and leans back over it, under a slanting bar like that of ł."""
    pick, c, v, h, asc, top = p.pick, p.c, p.v, p.h, p.asc, p.xh - p.pick(44, 52)
    m = (top - p.ov) / 2
    p.ring(g, xl, xr, -p.ov, top)
    p.trace(g, [
        (c - pick(122, 134), asc - h * 0.30, -32, h * pick(0.98, 0.90)), (c + pick(78, 76), asc - pick(168, 172), -46, p.mean * pick(0.98, 0.92)),
        (xr - v / 2, m + 10, -90, v), (xr - v / 2, m - 50, -90, v * 0.8),
    ], square=1.0)
    x, y, half = c + pick(38, 44), asc - pick(146, 160), pick(116.0, 112.0)
    g.capsule((x - half, y - half * 0.36), (x + half, y + half * 0.36), h * pick(0.90, 0.78), cap="soft")


# ----------------------------------------------------------------------
# shapes the capitals share
# ----------------------------------------------------------------------


def open_round(p: Cutter, g: GlyphCanvas, xl, xr, y0, y1, heavier=(1.0, 1.0)) -> None:
    """The open round of c and C: its arms run out level to xr."""
    v, h = p.v * heavier[0], p.h * heavier[1]
    c, m, t = (xl + xr) / 2, (y0 + y1) / 2, (v + h) / 2 * 1.01
    top, low = p.tip("tr", xr, y1, True, h=h), p.tip("br", xr, y0, h=h)
    p.band(
        g,
        [top[0], (c + 22, y1, 180), (xl, m, -90), (c + 22, y0, 0), low[0]],
        [top[1], (c + 20, y1 - h, 180), (xl + v, m, -90), (c + 20, y0 + h, 0), low[1]],
        fit=[(1, 1, t), (2, 2, t)],
    )
    g.center_x_in_cell()


def s_curve(p: Cutter, g: GlyphCanvas, xl, xr, y0, y1, v, h, phi, dx, spine=0.99) -> None:
    """s and S. phi: slope of the spine; dx: how far the arms stay inside; spine: its thickness over v."""
    c, m = (xl + xr) / 2, (y0 + y1) / 2 + (y1 - y0) * 0.006
    top, low = p.tip("tr", xr - dx, y1, True, h=h), p.tip("bl", xl + dx, y0, h=h)
    n, tn = polar(phi + 90, v * spine / 2), math.tan(math.radians(-phi))
    a, b = (c - n[0], m - n[1]), (c + n[0], m + n[1])  # the spine's lower and upper edge
    x0, x1 = xl + 4, xr
    y_left = (y1 + a[1] + (a[0] - x0) * tn) / 2 - 3
    y_left_in = (y1 - h + b[1] + (b[0] - x0 - v) * tn) / 2
    y_right = (y0 + b[1] - (x1 - b[0]) * tn) / 2 + 3
    y_right_in = (y0 + h + a[1] - (x1 - v - a[0]) * tn) / 2
    p.band(
        g,
        [top[0], (c - 20, y1, 180), (x0, y_left, -90), (*a, phi), (x1 - v, y_right_in, -90), (c + 22, y0 + h, 180), low[1]],
        [top[1], (c - 22, y1 - h, 180), (x0 + v, y_left_in, -90), (*b, phi), (x1, y_right, -90), (c + 20, y0, 180), low[0]],
        square=SQUARE * 0.96,
    )


def arm_and_leg(p: Cutter, g: GlyphCanvas, xs, x_arm, x_leg, top, meet, branch, scale=1.0) -> None:
    """Arm and leg of k and K.

    xs: the stem's edge; x_arm, x_leg: right corners of the arm's head and of the leg's foot;
    meet: height where the arm meets the stem; branch: where the leg leaves the arm.
    """
    thin, thick = p.thin * scale, p.thick * scale

    def middle(x, y, other, t):  # of the level end whose right corner is x
        m = x - t / 2
        for _ in range(8):
            m = x - level_width((m, y), other, t) / 2
        return (m, y)

    joint = (xs, top * meet)
    head = middle(x_arm, top, joint, thin)
    w, d = level_width(head, joint, thin), unit(sub(joint, head))
    inside = add(joint, d, (w / 2 + 6) / -d[0])
    p.diagonal(g, head, inside, thin, clip=[RIGHT(xs - p.v * 0.5)])
    start = lerp(joint, head, branch)
    foot = middle(x_leg, 0.0, start, thick)
    d = unit(sub(start, foot))
    p.diagonal(g, add(start, d, 60), foot, thick, clip=[SIDE(head, inside)])


def saltire(p: Cutter, x, top, nudge, scale) -> GlyphCanvas:
    """x and X: two crossed diagonals between x and its mirror. nudge: brings the tops in, so the letter stands."""
    g, r = p.canvas(), p.W - x
    a, b = p.thin * scale, p.thick * scale
    wa, wb = level_width((r, top), (x + 100, 0), a) / 2, level_width((x, top), (r - 100, 0), b) / 2
    p.diagonal(g, (r - wa - nudge, top), (x + wa, 0), a)
    p.diagonal(g, (x + wb + nudge, top), (r - wb, 0), b)
    return g


def zed(p: Cutter, g: GlyphCanvas, xl, xr, top, h, t) -> None:
    """z and Z, in one outline."""
    w = level_width((xr, top), (xl, 0), t)
    w = level_width((xr - w / 2, top - h), (xl + w / 2, h), t)
    outline(g, (xl, top), [
        ("L", (xr, top)), ("L", (xr, top - h)), ("L", (xl + w, h)), ("L", (xr, h)),
        ("L", (xr, 0.0)), ("L", (xl, 0.0)), ("L", (xl, h)), ("L", (xr - w, top - h)), ("L", (xl, top - h)),
    ])


# ----------------------------------------------------------------------
# a e g
# ----------------------------------------------------------------------


def _a(p: Cutter) -> GlyphCanvas:
    g = p.canvas()
    v, h, c, xh, pick = p.v, p.h, p.c, p.xh, p.pick
    left, right = p.round_x, p.W - p.stem_x
    yt, yb, xi, t = xh + p.ov, -p.ov, right - v, p.mean * 1.01
    # shoulder and stem
    top, shoulder = p.tip("tl", left + 34, yt, True), xh - 158
    p.band(
        g,
        [top[0], (c + 40, yt, 0), (right, shoulder, -90), (right, 0, -90)],
        [top[1], (c + 32, yt - h, 0), (xi, shoulder - 8, -90), (xi, 0, -90)],
        fit=[(1, 1, t)],
    )
    # bowl
    roof, w, x0 = xh * pick(0.578, 0.556) + h * 0.46, h * pick(0.92, 0.88), left + 3
    p.band(
        g,
        [(xi + 44, roof, 180), (c - 40, roof, 180), (x0, 154, -90), (c - 48, yb, 0), (xi, 58, 34), root((xi, 58, 34), 1)],
        [(xi + 44, roof - w, 180), (c - 34, roof - w, 180), (x0 + v * 0.98, 156, -90), (c - 38, yb + h * 0.98, 0),
         (xi, 58 + h * 0.93, 42), root((xi, 58 + h * 0.93, 42), 1)],
        fit=[(1, 1, t * 0.98), (2, 2, t * 0.99)],
    )
    return g


def round_e(p: Cutter, tail: float = 22.0) -> GlyphCanvas:
    """tail: how far its last stroke stays inside the right edge."""
    g = p.canvas()
    v, h, c, xh, pick = p.v, p.h, p.c, p.xh, p.pick
    left, right = p.round_x, p.W - p.round_x
    yt, yb, m, t = xh + p.ov, -p.ov, xh / 2, p.mean * 1.01
    bar = h * pick(0.96, 0.84)
    b0 = xh * pick(0.500, 0.512) - bar / 2
    b1, y = b0 + bar, m + 30
    low = p.tip("br", right - tail, yb)
    p.band(
        g,
        [(right, b0, 90), (right, y, 90), (c, yt, 180), (left, m, -90), (c + 16, yb, 0), low[0]],
        [(left + v, b0, -90), (c + 18, yb + h, 0), low[1]],
        fit=[(3, 0, t)],
    )
    k = inner_square((c, yt, 180), (left, m, -90), (c, yt - h, 180), (left + v, m + 4, -90), SQUARE, t)
    eye = [(right - v, b1, 90), (right - v, y + 2, 90), (c, yt - h, 180), (left + v, y - 6, -90), (left + v, b1, -90)]
    outline(g, (left + v, b1), [("L", (right - v, b1))] + edge(eye, k), hole=True)
    return g


def _spectacle_g(p: Cutter) -> GlyphCanvas:
    """Two storeys: a small bowl with an ear, and a link that swings into the wide loop below."""
    g = p.canvas()
    left, right, xh, pick = p.round_x, p.W - p.round_x, p.xh, p.pick
    v, h = p.v * pick(0.93, 0.86), p.h * pick(0.94, 0.80)
    # upper bowl
    ul, ur, y0 = left + 22, right - 74, pick(214.0, 206.0)
    p.ring(g, ul, ur, y0, xh + p.ov, v, h)
    # lower loop
    b0, y1 = p.desc - 8, pick(74.0, 80.0)
    p.oval(g, left + 2, right - 2, b0, y1, SQUARE * 1.02)
    p.oval(g, left + 2 + v * 0.96, right - 2 - v * 0.96, b0 + h, y1 - h, SQUARE * 1.05, True)
    # link
    x, k = ul + (ur - ul) * 0.17, left + 30
    p.band(
        g,
        [(x + 26, y0 + 58, 218), (x - 4, y0 + 32, 214), (k, 128, -90), (k + 92, 6, -24)],
        [(x + 96, y0 + 30, 205), (x + 66, y0 + 14, 205), (k + 74, 122, -90), (k + 176, y1 - 34, -14)],
    )
    # ear
    x = (ul + ur) / 2 + (ur - ul) * 0.22
    p.bar(g, x, right + 2, xh + p.ov - p.h * pick(0.98, 0.86), xh + p.ov)
    return g
