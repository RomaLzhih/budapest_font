"""What the italics share: the slant, and for Budapest and Prague the skeleton of the written lowercase.

Capitals and figures are the upright ones leaning over, in every member. The
lowercase is written: a single-storey a, descenders that sweep to the left
(f g j y), strokes that enter from the left and leave to the right. Budapest
and Prague write it with a hand of their own (Quill, Reed), which decides how a
stem starts, turns and ends; the other members draw theirs node by node.
"""

from __future__ import annotations

import math
from collections.abc import Callable

from grandmono.drawing import GlyphCanvas
from grandmono.edges import Cap, Node, Tool, edge, level_width, outline, polar, reverse, root
from grandmono.metrics import StyleConfig


def slanted(glyphs: dict[str, GlyphCanvas], s: StyleConfig, height: float, offset: float) -> dict[str, GlyphCanvas]:
    """Lean every glyph and put it back `offset` right of the middle of the cell, where it looks centred."""
    for g in glyphs.values():
        g.shear(s.italic_angle, pivot_y=height * 0.45)
        g.center_x_in_cell(s.cx + offset)
    return glyphs


class Hand(Tool):
    """The strokes of a written lowercase, before the slant: it moves the baseline to the left and the x-height to the right.

    `head` of a stem is a cap, `entry` or `loop`, or None for a straight cut.
    """

    W_THIN = (1.0, 1.0)  # the upstrokes of w, as a part of the others
    GROWTH = (4,)  # where an arch that grows out of a stem gets its thickness (see edges.inner_square)
    BRANCH_H = 132.0  # how far below the x-height the arch of h leaves the stem
    L_LEFT = 106.0  # how far left of the middle of the cell the stem of l begins

    def __init__(self, s: StyleConfig):
        super().__init__(s)
        self.flat = self.pick(88.0, 114.0)  # where two diagonals meet
        self.up = s.thin_stem  # thickness of an upstroke
        self.L, self.R = self.pick(87.0, 76.0), self.pick(501.0, 512.0)  # outer edges of the stems of n
        self.top, self.low = self.xh + self.ov, -self.ov

    # ---- what every hand writes in its own way --------------------------

    def entry(self, xl, v=None, reach=73.0, lean=0.0) -> Cap:
        """The stroke that comes in from the left and becomes a stem with its left edge at xl.

        lean: how far the stem moves to the right for every unit it goes down.
        """
        raise NotImplementedError

    def loop(self, g, xl, alone=False) -> Cap:
        """The head of an ascender (b h k l) with its left edge at xl. alone: a stem that has the cell to itself (l)."""
        raise NotImplementedError

    def flick(self, g, xl, head, y1=0.0, reach=95.0, base=0.0) -> None:
        """A stem that leaves the letter to the right. y1: its height, if no cap gives it."""
        raise NotImplementedError

    def sweep(self, g, xr, head, reach) -> None:
        """A stem that runs down below the baseline and sweeps out to the left (g j y)."""
        raise NotImplementedError

    def leave(self, xs, yo, t) -> tuple[list, list]:
        """(upper, lower) edge of a thin stroke that grows out of the stem edge xs."""
        raise NotImplementedError

    def spring(self, g, xs, xr, v=None, h=None, t=None, branch=132.0, reach=0.0, foot=None, turned=False, hook=0.0) -> None:
        """The arch of n: a thin stroke that grows out of a stem's edge xs, swings over and comes down as a stem to xr.

        reach: the stem leaves with a flick that long; without one it stands on the baseline.
        hook: it runs on below the line and sweeps out to the left as far as that, for ŋ.
        turned: by 180 degrees, for u and y; `foot` is then the start of the left stem.
        """
        raise NotImplementedError

    def pod(self, g, xl, xs) -> None:
        """The bowl of a d g q, left of the stem edge xs: a level roof, round on the left, and a thin stroke back up into the stem."""
        raise NotImplementedError

    def ring(self, g, xl, xr, y0, y1) -> None:
        raise NotImplementedError

    def eth(self, g, xl, xr) -> None:
        """ð between xl and xr, the way it is drawn in the upright letters."""
        raise NotImplementedError

    def end(self, where: str, x: float, y: float, start: bool, scale: float = 1.0) -> tuple[Node, Node]:
        """(outer, inner) node of a curved stroke's end at x with its middle at y; where: "tr", "tl", "br" or "bl"."""
        raise NotImplementedError

    def tail(self, x: float, y: float, a: float) -> tuple[Node, Node]:
        """(lower, upper) node where the last stroke of c e z runs out in direction a, with its lower corner near (x, y)."""
        raise NotImplementedError

    def tip(self, x: float, y: float, a: float, k: float, start: bool = False) -> tuple[Node, bool]:
        """Middle-line node near (x, y) where a stroke of k and x runs out, or comes in at its start, and whether it is cut upright there.

        k: its thickness over that of an upstroke, if the hand lets it thin out.
        """
        raise NotImplementedError

    def cup(self, g, xl, points: list[float], xr, thick, thin, flat, reach=73.0) -> None:
        """v and w: in from the left at xl, down and up through the points on the baseline, up to xr, where the stroke bends in."""
        raise NotImplementedError

    def dot(self, g, x) -> None:
        """The dot of i and j."""
        raise NotImplementedError

    # ---- what they have in common ---------------------------------------

    def post(self, g, xl, head: Cap, v=None, y0=0.0, foot: Cap | None = None) -> None:
        """A stem that stands on y0."""
        v, y1 = self.v if v is None else v, self.xh
        self.band(g, [(xl, y1, -90), (xl, y0, -90)], [(xl + v, y1, -90), (xl + v, y0, -90)], head=head, foot=foot)

    def zigzag_nodes(self, xl, points: list[float], thick, flat) -> tuple[list, list, float, float]:
        """Of the strokes of v and w that run through the points on the baseline: xs and ys for `zigzag`, the
        level width of the first one, and how far it leans."""
        w = thick
        for _ in range(8):  # its left edge depends on its width, and the width on the edge
            foot = points[0] - flat / 2 if len(points) > 1 else points[-1] + flat / 2 - w
            w = level_width((xl, self.xh), (foot, 0), thick)
        xs, ys = [xl], [self.xh]
        for a, b in zip(points, points[1:]):
            xs += [a, (a + b) / 2]
            ys += [0.0, self.xh * 0.94]
        return xs, ys, w, (foot - xl) / self.xh

    def double_curve(self, g, xl, xr, y0, y1, v, h, phi, dx, dy, spine=0.99) -> None:
        """The written s. phi: slope of the spine; dx, dy: how far the ends stay inside; spine: its thickness over v."""
        c, m = (xl + xr) / 2, (y0 + y1) / 2 + (y1 - y0) * 0.006
        top, low = self.end("tr", xr - dx, y1 - dy, True), self.end("bl", xl + dx - 10, y0 + dy, False)
        n, tn = polar(phi + 90, v * spine / 2), math.tan(math.radians(-phi))
        a, b = (c - n[0], m - n[1]), (c + n[0], m + n[1])  # the spine's lower and upper edge
        x0, x1 = xl + 6, xr
        y_left = (y1 + a[1] + (a[0] - x0) * tn) / 2 - 6
        y_left_in = (y1 - h + b[1] + (b[0] - x0 - v) * tn) / 2
        y_right = (y0 + b[1] - (x1 - b[0]) * tn) / 2 + 6
        y_right_in = (y0 + h + a[1] - (x1 - v - a[0]) * tn) / 2
        self.band(
            g,
            [top[0], (c + 2, y1, 180), (x0, y_left, -90), (*a, phi), (x1 - v, y_right_in, -90), (c - 2, y0 + h, 180), low[1]],
            [top[1], (c + 4, y1 - h, 180), (x0 + v, y_left_in, -90), (*b, phi), (x1, y_right, -90), (c - 4, y0, 180), low[0]],
            square=1.19,
        )


def write_e(p: Hand, g: GlyphCanvas, xl, xr, c, tail) -> None:
    """One stroke: the bar rises from the left, bends up into the round and goes on around. c: the middle of its curves."""
    v, h, hv, top, low, m, mean = p.v, p.h, p.v / 2, p.top, p.low, p.xh * 0.48, p.mean * 1.02
    y0, below, above = 200.0, p.up * 0.44, p.up * 0.56
    p.band(
        g,
        [(xl + hv, y0 - 14 - below, 2, 1.0), (c - 20, y0 + 4 - below, 12, 1.0),
         (xr, 352, 90), (c + 6, top, 180), (xl, m, -90), (c + 18, low, 0), tail[0]],
        [(xl + hv, y0 - 14 + above, 2, 1.0), (c - 30, y0 + 4 + above, 12, 1.0),
         (xr - v, 356, 90), (c + 6, top - h, 180), (xl + v, m, -90), (c + 28, low + h, 0), tail[1]],
        fit=[(2, 2, mean), (3, 3, mean), (4, 4, mean)],
    )


def build_joined(p: Hand, high_a: Callable[[GlyphCanvas, float, float], None]) -> dict[str, GlyphCanvas]:
    """æ and œ: an a, or an o, and an e whose left side is the upright they share. p: a hand with a finer pen.

    high_a draws the a from its left edge to the left edge of the upright. It is two stories high, as in the
    upright letters: a pod would make æ and œ look the same in a terminal.
    """
    pick, v, c = p.pick, p.v, p.c
    xl, xs, xr = pick(50.0, 40.0), c - v / 2 - 4.0, pick(540.0, 549.0)
    G: dict[str, GlyphCanvas] = {}
    for name in ("ae", "oe"):
        g = p.canvas()
        if name == "ae":
            high_a(g, xl, xs)
        else:
            p.ring(g, xl, xs + v, p.low, p.top + 2)
        write_e(p, g, xs, xr, (xs + xr) / 2 + 2.0, p.tail(xr + 34.0, 66.0, 40.0))
        g.shear(p.s.italic_angle, pivot_y=p.xh * 0.5)
        G[name] = g
    return G


def build_lowercase(p: Hand) -> dict[str, GlyphCanvas]:
    v, h, t, pick = p.v, p.h, p.up, p.pick
    xh, asc, desc, L, R, top, low = p.xh, p.asc, p.desc, p.L, p.R, p.top, p.low
    xi, hv, mean, c = R - v, v / 2, p.mean * 1.02, p.c
    OL, OR = pick(71.0, 60.0), p.W - pick(71.0, 60.0)
    G: dict[str, GlyphCanvas] = {}

    # a d g q: the pod and a stem on its right
    PL = pick(58.0, 47.0)
    g = p.canvas()
    p.pod(g, PL, xi)
    p.flick(g, xi, None, xh)
    G["a"] = g

    g = p.canvas()
    p.pod(g, PL - 11, xi - 11)
    p.flick(g, xi - 11, None, asc)
    G["d"] = g

    g = p.canvas()
    p.pod(g, PL + 6, xi + 6)
    p.sweep(g, R + 6, None, pick(391.0, 400.0))
    G["g"] = g
    G["g.ss03"] = g.copy()

    g = p.canvas()
    p.pod(g, PL + 2, xi + 2)
    p.flick(g, xi + 2, None, xh, 71.0, desc + 6)
    G["q"] = g

    # h n ŋ r u m
    for name in "hn":
        g = p.canvas()
        p.post(g, L, p.loop(g, L) if name == "h" else p.entry(L))
        p.spring(g, L + v, R, branch=p.BRANCH_H if name == "h" else 132.0, reach=95.0)
        G[name] = g

    g = p.canvas()
    p.post(g, L, p.entry(L))
    p.spring(g, L + v, R, hook=pick(330.0, 338.0))
    G["eng"] = g

    g = p.canvas()
    x = L + pick(27.0, 24.0)
    xs, xe = x + v, R + 9
    p.post(g, x, p.entry(x))
    end = p.end("tr", xe, xh - pick(64.0, 72.0), False)
    one, two = p.leave(xs, xh - 132, t)
    p.band(
        g,
        [*one, (xs + (xe - xs) * 0.62, top, 0), end[0]],
        [*two, (xs + (xe - xs) * 0.68, top - h, 0), end[1]],
        fit=[(1, 1, t * 1.04, p.GROWTH)],
    )
    G["r"] = g

    g = p.canvas()
    p.spring(g, L, xi, foot=p.entry(L), turned=True)
    p.flick(g, xi, None, xh)
    G["u"] = g

    g = g.copy()  # µ
    p.post(g, L, p.entry(L), y0=desc)
    G["mu"] = g

    g = p.canvas()
    w, x0, x1 = v * pick(0.80, 0.70), pick(80.0, 69.0), pick(537.0, 546.0)
    mid, arch = (x0 + x1) / 2 + w / 2, (w, h * 0.90, t * pick(0.82, 0.74), 92.0)
    p.post(g, x0, p.entry(x0, w, 53.0), w)
    p.spring(g, x0 + w, mid, *arch)
    p.spring(g, mid, x1, *arch, reach=60.0)
    G["m"] = g

    # b p þ
    g = p.canvas()
    x, r = L - 4, OR - 8
    w, m, xs, yo = r - x, xh * 0.49, x + v, xh - 126
    p.band(
        g,
        [(x, xh, -90), (x, 180, -90), (x + w * 0.50, low, 0), (r, m, 90), (xs + (r - xs) * 0.54, top, 180), (xs, yo, 238), root((xs, yo, 238), 1)],
        [(xs, xh, -90), (xs, 176, -90), (x + w * 0.52, low + h, 0), (r - v, m, 90), (xs + (r - xs) * pick(0.50, 0.45), top - h, 180),
         (xs, yo - t * 2.7, -90), (xs - 44, yo - t * 2.7, None)],
        fit=[(1, 1, mean), (2, 2, mean), (3, 3, mean), (4, 4, t * 1.04, p.GROWTH)], head=p.loop(g, x),
    )
    G["b"] = g

    for name in ("p", "thorn"):
        g = p.canvas()
        x, r = L + pick(29.0, 25.0), OR + pick(22.0, 16.0)
        xs, yo = x + v, xh - 132
        w = r - xs
        p.post(g, x, p.entry(x) if name == "p" else p.loop(g, x), y0=desc)
        p.band(
            g,
            [root((xs, yo, 60)), (xs, yo, 60), (xs + w * 0.52, top, 0), (r, m, -90), (xs + w * 0.44, low, 180), (xs, 30, 158), root((xs, 30, 158), 1)],
            [(xs - 44, yo - t * 2.9, None), (xs, yo - t * 2.9, 90), (xs + w * pick(0.50, 0.44), top - h, 0), (r - v, m, -90), (xs + w * 0.44, low + h, 180),
             (xs, 34 + h * 1.02, 160), root((xs, 34 + h * 1.02, 160), 1)],
            fit=[(1, 1, t * 1.04, p.GROWTH), (2, 2, mean), (3, 3, mean)],
        )
        G[name] = g

    # c e o ð s
    m, xl = xh * 0.48, OL - 4
    g = p.canvas()
    end, tail = p.end("tr", OR - 16, xh - pick(92.0, 102.0), True), p.tail(OR + 29, 66.0, 40.0)
    p.band(
        g,
        [end[0], (c + 16, top, 180), (xl, m, -90), (c + 18, low, 0), tail[0]],
        [end[1], (c + 12, top - h, 180), (xl + v, m, -90), (c + 28, low + h, 0), tail[1]],
        fit=[(1, 1, mean), (2, 2, mean)],
    )
    G["c"] = g

    g = p.canvas()
    write_e(p, g, xl, OR - 12, c, tail)
    G["e"] = g

    g = p.canvas()
    p.ring(g, OL, OR, low, top + 2)
    G["o"] = g

    g = p.canvas()
    p.eth(g, OL, OR)
    G["eth"] = g

    g = p.canvas()
    p.double_curve(g, OL + 13, OR - 13, low, top + 2, v * 0.985, h, -17.0, 10.0, pick(98.0, 108.0))
    G["s"] = g

    # f t
    g = p.canvas()  # from the hook below, up the stem, to the hook at the top
    x = c + 2
    low_end = p.end("bl", x - pick(195, 200), desc + pick(58, 66), True)
    top_end = p.end("tr", x + pick(190, 195), asc - pick(56, 66), False)
    p.band(
        g,
        [low_end[1], (x - 108, desc - 6 + h, 0), (x - hv, desc + 176, 90), (x - hv, asc - 180, 90), (x + 95, asc + 10, 0), top_end[0]],
        [low_end[0], (x - 97, desc - 6, 0), (x + hv, desc + 180, 90), (x + hv, asc - 176, 90), (x + 106, asc + 10 - h, 0), top_end[1]],
        fit=[(3, 3, p.mean)], fit_one=[(1, 1, p.mean)],
    )
    g.rect(x - hv - pick(113, 98), xh - h * 0.98, x + hv + pick(124, 109), xh)
    G["f"] = g

    g = p.canvas()
    x = c - 96
    p.flick(g, x, None, xh + 146, pick(153.0, 145.0))
    g.rect(x - pick(113, 98), xh - h * 0.98, x + v + pick(151, 136), xh)
    G["t"] = g

    # i j l: what comes in and what runs out is long, or a gap opens beside the stem in the middle of a word
    for name, dotted in (("i", True), ("dotlessi", False)):
        g = p.canvas()
        x = c - 54
        p.flick(g, x, p.entry(x, reach=pick(134.0, 122.0)), reach=pick(170.0, 158.0))
        if dotted:
            p.dot(g, x + hv + 8)
        G[name] = g

    g = p.canvas()
    x = c + 48
    p.sweep(g, x + v, p.entry(x, reach=pick(120.0, 107.0)), pick(300.0, 309.0))
    p.dot(g, x + hv + 8)
    G["j"] = g

    g = p.canvas()
    x = c - p.L_LEFT
    p.flick(g, x, p.loop(g, x, alone=True), reach=pick(208.0, 190.0))
    G["l"] = g

    # k: the arm closes into a small bowl, and the leg leaves from there
    g = p.canvas()
    x, r, yo = L - 4, R - pick(16.0, 11.0), xh - 160
    xs, y0 = x + v, xh * 0.46
    w = r - xs
    p.post(g, x, p.loop(g, x))
    p.band(
        g,
        [root((xs, yo, 60)), (xs, yo, 60), (xs + w * 0.60, top, 0), (r, xh - 126, -90), (xs + w * 0.42, y0 - h * 0.44, 188), (xs - 30, y0 - h * 0.44 - 14, 188)],
        [(xs - 44, yo - t * 2.6, None), (xs, yo - t * 2.6, 90), (xs + w * pick(0.58, 0.53), top - h * 0.96, 0), (r - v * 0.95, xh - 130, -90),
         (xs + w * 0.42, y0 + h * 0.44, 188), (xs - 30, y0 + h * 0.44 - 14, 188)],
        fit=[(1, 1, t, p.GROWTH), (2, 2, mean * 0.98), (3, 3, mean * 0.96)],
    )
    tip, cut = p.tip(R + 95, 68.0, 44.0, 0.60)
    p.trace(g, [
        (xs + w * 0.16, y0 - 6, -12, h * 0.80), (xs + w * 0.66, y0 * 0.50, -56, v * 0.98), (r + 4, low + h * 0.46, 0, h * 0.92), tip,
    ], square=1.04, cut_end=cut)
    G["k"] = g

    # v w x y z
    g = p.canvas()
    p.cup(g, L + 9, [c - 15], R + 22, v * 0.97, t * 1.06, p.flat * 0.86)
    G["v"] = g

    g = p.canvas()
    a, b = pick(71.0, 62.0), pick(542.0, 549.0)
    p.cup(g, a, [a + (b - a) * 0.235, a + (b - a) * 0.70], b, v * pick(0.82, 0.70), t * pick(*p.W_THIN), p.flat * pick(0.72, 0.64), 53.0)
    G["w"] = g

    g = p.canvas()
    a, b = L - 6, R + 4
    wa = level_width((b, xh), (a + 82, 0), t) / 2
    p.diagonal(g, (b + 11 - wa, xh), (a + wa, 0), t)
    first, cut = p.tip(a - 53, xh - 126, pick(52.0, 50.0), pick(0.585, 0.61), start=True)
    last, _ = p.tip(b + 67, 82.0, 46.0, 0.66)
    p.trace(g, [
        first, (a + 38, top - h * 0.46, 0, h * 0.92), (c - 6, xh * 0.5, -66, v * 0.98), (b - 36, low + h * 0.46, 0, h * 0.92), last,
    ], square=1.0, cut_start=cut, cut_end=cut)
    G["x"] = g

    g = p.canvas()
    p.spring(g, L, xi + 6, foot=p.entry(L), turned=True)
    p.sweep(g, R + 6, None, pick(391.0, 400.0))
    G["y"] = g

    g = p.canvas()  # one outline: the bar at the top, the diagonal, and a foot that leaves with a flick
    a, b, k = L - 2, R + 4, h * 0.98
    w, tail = level_width((b, xh), (a, 0), t * 1.04), p.tail(b + 42, 62.0, 42.0)
    _, under = reverse(((a, 0.0), edge([(a, 0, 0), (b - 91, 0, 0), tail[0]])))
    over = edge([(a + w, k, 0), (b - 87, k, 0), tail[1]])
    outline(g, (a, xh), [
        ("L", (b, xh)), ("L", (b, xh - k)), ("L", (a + w, k)), *over, ("L", tail[0][:2]), *under, ("L", (a, k)), ("L", (b - w, xh - k)), ("L", (a, xh - k)),
    ])
    G["z"] = g

    for g in G.values():
        g.shear(p.s.italic_angle, pivot_y=xh * 0.5)
    return G
