"""Plaque upright lowercase a-z, the dotless i, and the two-storey g (g.ss03)."""

from __future__ import annotations

import math

from budapest.beitie.kit import RIGHT, SIDE
from budapest.drawing import GlyphCanvas
from budapest.metrics import StyleConfig
from budapest.plaque.kit import FINE, SPURS, SQUARE, Corners, Graver, add, edge, inner_square, level_width, lerp
from budapest.plaque.kit import outline, polar, reverse, root, slab, spur, sub, unit


def build_lowercase(s: StyleConfig) -> dict[str, GlyphCanvas]:
    p = Graver(s)
    v, h, hv, pick = p.v, p.h, p.v / 2, p.pick
    W, c, xh, asc, ov = p.W, p.c, p.xh, p.asc, p.ov
    SL, SR, OL, OR = p.stem_x, p.W - p.stem_x, p.round_x, p.W - p.round_x
    yt, yb = xh + ov, -ov
    G: dict[str, GlyphCanvas] = {}

    # n h m u
    for name, top in (("n", xh), ("h", asc)):
        g = p.canvas()
        p.stem(g, SL, SL + v, 0, top, SPURS, SPURS)
        p.arch(g, SL + v, SR, SPURS)
        G[name] = g

    g = p.canvas()
    left, w, thin = p.m_x, v * pick(0.90, 0.79), h * pick(0.95, 0.90)
    p.stem(g, left, left + w, 0, xh, FINE, (spur(11.0), None))
    for x0, x1 in ((left + w, c + w / 2), (c + w / 2, W - left)):
        p.arch(g, x0, x1, FINE, w, thin, spring=168.0, joint=38.0)
    G["m"] = g

    g = p.canvas()
    p.stem(g, SR - v, SR, 0, xh, (None, spur()), SPURS)
    p.arch(g, SL + v, SR, SPURS, turned=True)
    G["u"] = g

    # b d p q
    for name, on_left, y0, y1, foot, head in (
        ("b", True, 0, asc, (spur(), None), SPURS), ("p", True, p.desc, xh, SPURS, SPURS),
        ("d", False, 0, asc, (None, spur()), SPURS), ("q", False, p.desc, xh, SPURS, (None, spur())),
    ):
        g = p.canvas()
        x = SL if on_left else SR - v
        p.stem(g, x, x + v, y0, y1, foot, head)
        p.bowl(g, x + v if on_left else x, OR - 1 if on_left else OL + 1)
        G[name] = g

    # o c e s
    g = p.canvas()
    p.ring(g, OL, OR, yb, yt)
    G["o"] = g

    g = p.canvas()
    open_round(p, g, OL + 2, OR - 8, yb, yt, pick(104.0, 114.0))
    G["c"] = g

    G["e"] = _e(p)

    g = p.canvas()
    s_curve(p, g, OL + 13, OR - 13, yb, yt, v * pick(0.985, 0.96), h, -15.0, 12.0, pick(104.0, 114.0))
    G["s"] = g

    G["a"] = _a(p)

    # f t j r: a stem that turns into a hook
    g = p.canvas()
    x, top = c - 52, asc + 6
    outer, inner = p.end("tr", x + pick(255, 262), asc - pick(74, 84), False)
    p.band(
        g,
        [(x - hv, 0, 90), (x - hv, top - 200, 90), (x + 135, top, 0), outer],
        [(x + hv, 0, 90), (x + hv, top - 196, 90), (x + 147, top - h, 0), inner],
        fit=[(1, 1, p.mean * 1.01)], head=SPURS, spur_end=2,
    )
    p.bar(g, x - hv - pick(123, 104), x + hv + pick(159, 132), xh - h * 0.98, xh, SPURS, SPURS)
    g.center_x_in_cell()
    G["f"] = g

    g = p.canvas()
    x = c - 60
    outer, inner = p.end("br", x + pick(264, 270), pick(72.0, 82.0), False)
    p.band(
        g,
        [(x - hv, xh + 146, -90), (x - hv, 186, -90), (x + 134, yb, 0), outer],
        [(x + hv, xh + 146, -90), (x + hv, 182, -90), (x + 146, yb + h, 0), inner],
        fit=[(1, 1, p.mean * 1.01)], head=SPURS, spur_end=2,
    )
    p.bar(g, x - hv - pick(119, 100), x + hv + pick(178, 146), xh - h * 0.98, xh, SPURS, SPURS)
    g.center_x_in_cell()
    G["t"] = g

    g = p.canvas()
    x, low = c + 88, p.desc - 4
    outer, inner = p.end("bl", x - pick(267, 274), p.desc + pick(74, 84), False)
    p.band(
        g,
        [(x + hv, xh, -90), (x + hv, low + 192, -90), (x - 138, low, 180), outer],
        [(x - hv, xh, -90), (x - hv, low + 188, -90), (x - 148, low + h, 180), inner],
        fit=[(1, 1, p.mean * 1.01)], head=Corners((None, slab(pick(179, 158)))), spur_end=2,
    )
    _dot(p, g, x)
    g.center_x_in_cell()
    G["j"] = g

    g = p.canvas()
    x = c - pick(176, 190)
    xs = x + v
    outer, inner = p.end("tr", xs + pick(270, 250), xh - pick(70, 80), False)
    p.stem(g, x, xs, 0, xh, (slab(pick(84, 70)), slab(pick(135, 112))), (slab(pick(75, 62)), None))
    low = 44 + h * 1.17
    p.band(
        g,
        [root((xs, xh - 44, 47)), (xs, xh - 44, 47), (xs + pick(153, 146), yt, 0), outer],
        [root((xs, xh - low, 62)), (xs, xh - low, 62), (xs + pick(157, 150), yt - h, 0), inner],
        spur_end=2,
    )
    g.center_x_in_cell()
    G["r"] = g

    # i l
    for name, dotted in (("i", True), ("dotlessi", False)):
        g = p.canvas()
        x, reach = c + 12, pick(178, 158)
        p.stem(g, x - hv, x + hv, 0, xh, (slab(reach), slab(reach)), (slab(pick(167, 146)), None))
        if dotted:
            _dot(p, g, x)
        g.center_x_in_cell()
        G[name] = g

    g = p.canvas()
    x, reach = c + 8, pick(182, 162)
    p.stem(g, x - hv, x + hv, 0, asc, (slab(reach), slab(reach)), (slab(pick(167, 146)), None))
    g.center_x_in_cell()
    G["l"] = g

    # k v w x y z
    g = p.canvas()
    p.stem(g, SL, SL + v, 0, asc, SPURS, SPURS)
    arm_and_leg(p, g, SL + v, pick(595.0, 606.0), pick(606.0, 616.0), xh, 0.34, 0.42)
    G["k"] = g

    g = p.canvas()
    p.zigzag(g, [p.v_x, c, W - p.v_x], [xh, 0, xh], [p.thick, p.thin], p.flat, (SPURS, SPURS))
    G["v"] = g

    g = p.canvas()
    L, R = p.w_x, W - p.w_x
    q, t1, t2 = (R - L) * 0.262, p.thick * pick(0.90, 0.80), p.thin * pick(0.94, 0.80)
    p.zigzag(g, [L, L + q, c, R - q, R], [xh, 0, xh, 0, xh], [t1, t2, t1, t2], p.flat * 0.84, (FINE, FINE))
    G["w"] = g

    G["x"] = saltire(p, p.v_x + 4, xh, 2, 1.0)
    G["y"] = _y(p)

    g = p.canvas()
    zed(p, g, p.z_x, W - p.z_x, xh, h * 0.98, p.thick * 0.97)
    G["z"] = g

    G["g"] = _single_g(p)
    G["g.ss03"] = _spectacle_g(p)
    return G


def _dot(p: Graver, g: GlyphCanvas, x: float) -> None:
    """The square dot of i and j."""
    w, t, y = p.pick(54.0, 70.0), p.pick(49.0, 60.0), p.pick(682.0, 692.0)
    g.rect(x - w, y - t, x + w, y + t)


# ----------------------------------------------------------------------
# shapes the capitals share
# ----------------------------------------------------------------------


def open_round(p: Graver, g: GlyphCanvas, xl, xr, y0, y1, dy, heavier=(1.0, 1.0), scale=1.0) -> None:
    """The open round of c and C; dy: how far the middles of its ends stay from the top and the bottom."""
    v, h = p.v * heavier[0], p.h * heavier[1]
    c, m, t = (xl + xr) / 2, (y0 + y1) / 2, (v + h) / 2 * 1.01
    top, low = p.end("tr", xr - 14, y1 - dy, True, scale), p.end("br", xr - 10, y0 + dy, False, scale)
    p.band(
        g,
        [top[0], (c + 10, y1, 180), (xl, m, -90), (c + 16, y0, 0), low[0]],
        [top[1], (c + 6, y1 - h, 180), (xl + v, m, -90), (c + 22, y0 + h, 0), low[1]],
        fit=[(1, 1, t), (2, 2, t)], spur_start=2, spur_end=2,
    )
    g.center_x_in_cell()


def s_curve(p: Graver, g: GlyphCanvas, xl, xr, y0, y1, v, h, phi, dx, dy, spine=0.99, scale=1.0) -> None:
    """s and S. phi: slope of the spine; dx, dy: how far the ends stay inside; spine: its thickness over v."""
    c, m = (xl + xr) / 2, (y0 + y1) / 2 + (y1 - y0) * 0.006
    top, low = p.end("tr", xr - dx, y1 - dy, True, scale), p.end("bl", xl + dx - 10, y0 + dy, False, scale)
    n, tn = polar(phi + 90, v * spine / 2), math.tan(math.radians(-phi))
    a, b = (c - n[0], m - n[1]), (c + n[0], m + n[1])  # the spine's lower and upper edge
    x0, x1 = xl + 6, xr
    y_left = (y1 + a[1] + (a[0] - x0) * tn) / 2 - 6
    y_left_in = (y1 - h + b[1] + (b[0] - x0 - v) * tn) / 2
    y_right = (y0 + b[1] - (x1 - b[0]) * tn) / 2 + 6
    y_right_in = (y0 + h + a[1] - (x1 - v - a[0]) * tn) / 2
    p.band(
        g,
        [top[0], (c + 2, y1, 180), (x0, y_left, -90), (*a, phi), (x1 - v, y_right_in, -90), (c - 2, y0 + h, 180), low[1]],
        [top[1], (c + 4, y1 - h, 180), (x0 + v, y_left_in, -90), (*b, phi), (x1, y_right, -90), (c - 4, y0, 180), low[0]],
        spur_start=2, spur_end=1,
    )


def arm_and_leg(p: Graver, g: GlyphCanvas, xs, x_arm, x_leg, top, meet, branch, scale=1.0) -> None:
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
    p.diagonal(g, head, inside, thin, SPURS, clip=[RIGHT(xs - p.v * 0.5)])
    start = lerp(joint, head, branch)
    foot = middle(x_leg, 0.0, start, thick)
    d = unit(sub(start, foot))
    p.diagonal(g, add(start, d, 60), foot, thick, None, SPURS, clip=[SIDE(head, inside)])


def saltire(p: Graver, x, top, nudge, scale) -> GlyphCanvas:
    """x and X: two crossed diagonals between x and its mirror. nudge: brings the tops in, so the letter stands."""
    g, r = p.canvas(), p.W - x
    a, b = p.thin * scale, p.thick * scale
    wa, wb = level_width((r, top), (x + 100, 0), a) / 2, level_width((x, top), (r - 100, 0), b) / 2
    p.diagonal(g, (r - wa - nudge, top), (x + wa, 0), a, SPURS, SPURS)
    p.diagonal(g, (x + wb + nudge, top), (r - wb, 0), b, SPURS, SPURS)
    return g


def zed(p: Graver, g: GlyphCanvas, xl, xr, top, h, t) -> None:
    """z and Z, in one outline."""
    w = level_width((xr, top), (xl, 0), t)
    w = level_width((xr - w / 2, top - h), (xl + w / 2, h), t)
    a, a_cmds = reverse(p._corner((xr, h), (0.0, 1.0), (-1.0, 0.0), spur()))
    b, b_cmds = reverse(p._corner((xl, top - h), (0.0, -1.0), (1.0, 0.0), spur()))
    outline(g, (xl, top), [
        ("L", (xr, top)), ("L", (xr, top - h)), ("L", (xl + w, h)), ("L", a), *a_cmds,
        ("L", (xr, 0.0)), ("L", (xl, 0.0)), ("L", (xl, h)), ("L", (xr - w, top - h)), ("L", b), *b_cmds,
    ])


# ----------------------------------------------------------------------
# a e y g
# ----------------------------------------------------------------------


def _a(p: Graver) -> GlyphCanvas:
    g = p.canvas()
    v, h, c, xh, pick = p.v, p.h, p.c, p.xh, p.pick
    left, right = p.round_x, p.W - p.stem_x
    yt, yb, xi, t = xh + p.ov, -p.ov, right - v, p.mean * 1.01
    # shoulder and stem
    top, shoulder = p.end("tl", left + 28, xh - pick(96, 104), True), xh - 168
    p.band(
        g,
        [top[0], (c + 2, yt, 0), (right, shoulder, -90), (right, 0, -90)],
        [top[1], (c - 6, yt - h, 0), (xi, shoulder - 13, -90), (xi, 0, -90)],
        fit=[(1, 1, t)], spur_start=2, foot=Corners((spur(), None)),
    )
    # bowl
    roof, w, x0 = xh * pick(0.578, 0.556) + h * 0.46, h * pick(0.92, 0.88), left + 3
    p.band(
        g,
        [(xi + 44, roof, 180), (c - 8, roof, 180), (x0, 154, -90), (c - 40, yb, 0), (xi, 60, 38), root((xi, 60, 38), 1)],
        [(xi + 44, roof - w, 180), (c + 2, roof - w, 180), (x0 + v * 0.98, 156, -90), (c - 26, yb + h * 0.98, 0),
         (xi, 60 + h * 0.93, 46), root((xi, 60 + h * 0.93, 46), 1)],
        fit=[(1, 1, t * 0.98), (2, 2, t * 0.99)],
    )
    return g


def _e(p: Graver) -> GlyphCanvas:
    g = p.canvas()
    v, h, c, xh, pick = p.v, p.h, p.c, p.xh, p.pick
    left, right = p.round_x, p.W - p.round_x
    yt, yb, m, t = xh + p.ov, -p.ov, xh / 2, p.mean * 1.01
    bar = h * pick(0.96, 0.84)
    b0 = xh * pick(0.510, 0.522) - bar / 2
    b1, y = b0 + bar, m + 26
    low = p.end("br", right - 18, yb + pick(104, 108), False)
    p.band(
        g,
        [(right, b0, 90), (right, y, 90), (c, yt, 180), (left, m, -90), (c + 14, yb, 0), low[0]],
        [(left + v, b0, -90), (left + v, m - 14, -90), (c + 22, yb + h, 0), low[1]],
        fit=[(3, 1, t)], spur_end=2,
    )
    k = inner_square((c, yt, 180), (left, m, -90), (c, yt - h, 180), (left + v, m + 4, -90), SQUARE, t)
    eye = [(right - v, b1, 90), (right - v, y + 2, 90), (c, yt - h, 180), (left + v, y - 6, -90), (left + v, b1, -90)]
    outline(g, (left + v, b1), [("L", (right - v, b1))] + edge(eye, k), hole=True)
    return g


def _y(p: Graver) -> GlyphCanvas:
    """The right arm runs on below the baseline and turns into a hook."""
    g = p.canvas()
    h, c, xh, pick = p.h, p.c, p.xh, p.pick
    left, right, low = p.v_x, p.W - p.v_x, p.desc - 4
    foot = (c - 4, 0.0)
    w = level_width((right, xh), (c, 0), p.thin)
    head = (right - w / 2, xh)
    d = unit(sub(foot, head))
    w = level_width(head, foot, p.thin)
    slope = math.degrees(math.atan2(d[1], d[0]))
    turn = add(foot, d, 84 / abs(d[1]))
    end = p.end("bl", left + 11, p.desc + pick(66, 78), False)
    wl = level_width((left, xh), (c, 0), p.thick)
    p.diagonal(g, (left + wl / 2, xh), (c + 2, 6), p.thick, SPURS, None, clip=[SIDE(foot, head)])
    x = turn[0] - 110
    outer = [(turn[0] + w / 2, turn[1], slope), (x, low, 180), end[0]]
    inner = [(turn[0] - w / 2, turn[1], slope), (x - 6, low + h, 180), end[1]]
    a = p._corner((right, xh), (1.0, 0.0), d, spur())
    b0, b_cmds = reverse(p._corner((right - w, xh), (-1.0, 0.0), d, spur()))
    i0, i_cmds = reverse(p._end_spur((inner[0][:2], edge(inner, SQUARE)), inner[-1], outer[-1]))
    outline(g, a[0], a[1] + [("L", outer[0][:2])] + edge(outer, SQUARE) + [("L", i0)] + i_cmds + [("L", b0)] + b_cmds)
    return g


def _single_g(p: Graver) -> GlyphCanvas:
    """The default g: the bowl of q on a stem that hooks to the left."""
    g = p.canvas()
    v, h, xh, pick = p.v, p.h, p.xh, p.pick
    right, low = p.W - p.stem_x, p.desc - 4
    p.bowl(g, right - v, p.round_x + 1, 4, xh)
    end = p.end("bl", p.round_x + 34, p.desc + pick(70, 80), False)
    p.band(
        g,
        [(right, xh, -90), (right, low + 190, -90), (p.c + 26, low, 180), end[0]],
        [(right - v, xh, -90), (right - v, low + 188, -90), (p.c + 16, low + h, 180), end[1]],
        fit=[(1, 1, p.mean * 1.01)], head=Corners((spur(), None)), spur_end=2,
    )
    return g


def _spectacle_g(p: Graver) -> GlyphCanvas:
    """Two storeys: a small bowl with an ear, and a link that swings into the wide loop below."""
    g = p.canvas()
    left, right, xh, pick = p.round_x, p.W - p.round_x, p.xh, p.pick
    v, h = p.v * pick(0.93, 0.86), p.h * pick(0.94, 0.80)
    # upper bowl
    ul, ur, y0 = left + 22, right - 78, pick(214.0, 206.0)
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
    p.bar(g, x, right + 2, xh + p.ov - p.h * pick(0.98, 0.86), xh + p.ov, None, (spur(), None))
    return g
