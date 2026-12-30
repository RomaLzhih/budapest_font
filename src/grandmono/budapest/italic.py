"""Budapest italic: the upright capitals and figures slanted, and a cursive lowercase.

The cursive is what the pen adds to the number plate: ascenders that loop over
(b h k l), strokes that enter from the left and leave with an upward flick.
The skeleton of the letters is glyphs/cursive.py.
"""

from __future__ import annotations

import math

from grandmono.budapest.digits import build_digits
from grandmono.budapest.kit import Cutter
from grandmono.budapest.lowercase import eth
from grandmono.budapest.uppercase import build_uppercase
from grandmono.drawing import GlyphCanvas
from grandmono.edges import Cap, Node, edge, inner_square, outline, polar, reverse, root
from grandmono.glyphs.cursive import Hand, build_lowercase, slanted
from grandmono.metrics import StyleConfig


def build_italic_uppercase(s: StyleConfig) -> dict[str, GlyphCanvas]:
    return slanted(build_uppercase(s), s, s.cap_height, 10.0)


def build_italic_digits(s: StyleConfig) -> dict[str, GlyphCanvas]:
    return slanted(build_digits(s), s, s.fig_height, 6.0)


def build_italic_lowercase(s: StyleConfig) -> dict[str, GlyphCanvas]:
    return build_lowercase(Quill(s))


class Quill(Hand):
    """The hand of Budapest: one round bit draws every stroke, so an upstroke is hardly thinner than a stem.

    Where a stroke comes in or runs out it is cut square to its direction, so that the bit leaves a clean half circle.
    """

    square = 1.24  # close to the upright's
    W_THIN = (0.92, 0.82)
    GROWTH = (1, 2, 3, 4, 5, 6, 7)
    BRANCH_H = 160.0  # lower than in n: the loop above needs white below it

    def __init__(self, s: StyleConfig):
        super().__init__(s)
        self.up = self.v * self.pick(0.94, 0.82)
        self.fine = self.up * 0.86  # thickness of a stroke that comes in or runs out
        self.top = self.xh + self.ov * 0.8
        self.tool = Cutter(s)
        self.ring = self.tool.ring

    def _cut(self, x, y, a, w) -> tuple[Node, Node]:
        """(left, right) corner of a stroke of thickness w that passes (x, y) in direction a, cut square there."""
        n = polar(a + 90, w / 2)
        return (x + n[0], y + n[1], a), (x - n[0], y - n[1], a)

    # ---- how a stem starts ---------------------------------------------

    def entry(self, xl, v=None, reach=73.0, lean=0.0) -> Cap:
        v = self.v if v is None else v
        w, y1 = self.fine * max(v / self.v, 0.86), self.xh
        rise, run = 107.0, reach + 14 + 0.45 * v  # from the tip to where the stroke levels out
        a = math.degrees(math.atan2(rise, run))
        c = polar(a, w / 2)[0]
        upper, lower = self._cut(xl - reach + 8, y1 - rise - c, a, w)
        slope = math.tan(math.radians(a))
        low = (y1 - lower[1] - (xl - lower[0]) * slope) / (1 + lean * slope)  # where its lower edge meets the stem
        over = edge([(xl + v, y1, 180), (*upper[:2], a + 180)], 1.0)
        return Cap((xl + v, y1), [*over, ("L", lower[:2]), ("L", (xl + lean * low, y1 - low))])

    def loop(self, g, xl, alone=False) -> Cap:
        """A stroke out of the stem that turns over and comes down as the stem."""
        v, w, h = self.v, self.v * self.pick(0.84, 0.68), self.h * self.pick(0.90, 0.76)
        a, y0, y = 42.0, 486.0, 694.0
        xr, top, gap = xl + v, self.asc + 24, self.pick(86.0, 76.0)
        x1, y1, xt = xr + gap + w, y0 + w / math.cos(math.radians(a)), xl + (v + gap + w) * 0.56
        outer = [(xr, y0, a), (x1, y, 90), (xt, top, 180), (xl, y - 6, -90)]
        inner = [(xr, y1, a + 1), (x1 - w, y - 2, 90), (xr + gap * 0.44, top - h, 180), (xr, y - 20, -90), (xr, y1, -90)]
        inner[1] = (*inner[1], inner_square(outer[1], outer[2], inner[1], inner[2], 1.06, (w + h) / 2))
        outline(g, inner[0][:2], edge(inner, 1.06), hole=True)
        return Cap((xr, y0), edge(outer, 1.06))

    def dot(self, g, x) -> None:
        r = self.pick(60.0, 76.0)
        g.oval(x, self.pick(682.0, 692.0), r, r, k=0.5523)

    # ---- how a stroke runs out -----------------------------------------

    def _flick(self, xl, v, reach, base=0.0) -> tuple[list, list]:
        """Left and right edge of a stem's foot that turns on the line and leaves the letter to the right."""
        h, xr, y, low = self.h * 0.95, xl + v, base + 126.0, base + self.low
        w = self.fine * max(v / self.v, 0.86)
        a, rise, reach = (38.0, self.pick(78.0, 88.0), reach) if reach > 80 else (30.0, self.pick(64.0, 72.0), max(reach, 66.0))
        upper, lower = self._cut(xr + reach - w * 0.11, base + rise, a, w)

        def back(q, level):
            """How far right of the stem the flick, drawn back from its corner q, meets a level."""
            return q[0] - (q[1] - level) / math.tan(math.radians(a)) - xr

        x0 = min(v * 0.90, v + back(lower, low) - 14)
        turn = min(29.0, max(6.0, back(upper, low + h) * 0.62))
        return (
            [(xl, y, -90), (xl + x0, low, 0), lower],
            [(xr, y - 6, -90), (xr + turn, low + h, 0), upper],
        )

    def flick(self, g, xl, head, y1=0.0, reach=95.0, base=0.0) -> None:
        left, right = self._flick(xl, self.v, reach, base)
        self.band(g, [(xl, y1, -90), *left], [(xl + self.v, y1, -90), *right], head=head)

    def _sweep(self, xr, reach) -> tuple[list, list]:
        """Left and right edge of a stem's foot that swings to the left below the line."""
        low, x = self.desc - 6, xr - self.v
        end = self.end("bl", xr - reach, self.desc + self.pick(58, 66), False, 0.98)
        return (
            [(x, low + 198, -90), (xr - reach * 0.53, low + self.h * 0.97, 180), end[1]],
            [(xr, low + 200, -90), (xr - reach * 0.50, low, 180), end[0]],
        )

    def sweep(self, g, xr, head, reach) -> None:
        left, right = self._sweep(xr, reach)
        self.band(g, [(xr, self.xh, -90), *right], [(xr - self.v, self.xh, -90), *left], fit=[(1, 1, self.mean)], head=head)

    def end(self, where, x, y, start, scale=1.0) -> tuple[Node, Node]:
        w, up, right = self.h * 0.97 * scale, where[0] == "t", where[1] == "r"
        a = -30.0 if up else 30.0
        a = a if right else 180 - a
        sides = self._cut(x - (w * 0.07 if right else -w * 0.07), y, a, w)
        outer, inner = sides if up == right else reversed(sides)
        return (*outer[:2], a + 180 if start else a), (*inner[:2], a + 180 if start else a)

    def tail(self, x, y, a) -> tuple[Node, Node]:
        upper, lower = self._cut(x - self.fine * 0.11, y + self.pick(16.0, 24.0), 38.0, self.fine)
        return lower, upper

    def tip(self, x, y, a, k, start=False) -> tuple[Node, bool]:
        way = -1 if start else 1
        return (x - way * self.fine * 0.11, y + 8.0 * way, 40.0, self.fine), False

    # ---- arches and bowls ----------------------------------------------

    def eth(self, g, xl, xr) -> None:
        eth(self.tool, g, xl, xr)

    def leave(self, xs, yo, t) -> tuple[list, list]:
        return [root((xs, yo, 60)), (xs, yo, 60)], [(xs - 44, yo - t * 2.9, None), (xs, yo - t * 2.9, 90)]

    def spring(self, g, xs, xr, v=None, h=None, t=None, branch=132.0, reach=0.0, foot=None, turned=False, hook=0.0) -> None:
        v, h, t = self.v if v is None else v, self.h * 0.98 if h is None else h, self.up if t is None else t
        w, xh = xr - xs, self.xh
        up, low = self.leave(xs, xh - branch, t)
        # the top of the counter lies far enough to the right for the arch to keep its thickness on the way up
        share = self.pick(0.74, 0.86) if branch > 100 else self.pick(0.84, 0.92)
        one = [*up, (xs + w * 0.60, self.top, 0), (xr, xh - 178, -90)]
        two = [*low, (xs + (w - v) * share, self.top - h, 0), (xr - v, xh - 184, -90)]
        left, right = self._sweep(xr, hook) if hook else self._flick(xr - v, v, reach) if reach else ([(xr - v, 0, -90)], [(xr, 0, -90)])
        one, two = one + right, two + left
        if turned:
            one, two = ([(xs + xr - n[0], xh - n[1], None if n[2] is None else n[2] + 180, *n[3:]) for n in nodes] for nodes in (one, two))
        bends = [(4, 4, self.mean)] if hook else []
        self.band(g, one, two, fit=[(1, 1, t * 0.98, self.GROWTH), (2, 2, (v + h) / 2 * 1.02), *bends], foot=foot)

    def pod(self, g, xl, xs) -> None:
        v, h, t, xh = self.v, self.h, self.up, self.xh
        w, m = xs - xl, xh * 0.475
        rise = (xs, 150, 55)
        one = [(xs + 44, xh, 180), (xl + w * 0.62, xh, 180), (xl, m, -90), (xl + w * 0.40, self.low, 0), rise, root(rise, 1)]
        two = [
            (xs + 44, xh - h, 180), (xl + w * 0.66, xh - h, 180), (xl + v, m, -90),
            (xl + w * self.pick(0.43, 0.485), self.low + h * 0.95, 0), (xs, 150 + t * 2.7, 90), (xs + 44, 150 + t * 2.7, None),
        ]
        mean = (v + h) / 2 * 1.02
        self.band(g, one, two, fit=[(1, 1, mean), (2, 2, mean), (3, 3, t * 1.04)])

    def cup(self, g, xl, points, xr, thick, thin, flat, reach=73.0) -> None:
        """The last stroke starts straight and bends upright: with the others it is one outline."""
        xs, ys, w, lean = self.zigzag_nodes(xl, points, thick, flat)
        end, y, bend = points[-1] + flat / 2, self.xh * self.pick(0.32, 0.44), self.xh - self.pick(104.0, 144.0)
        a = math.degrees(math.atan2(self.xh * 0.60, xr - end))
        xs, ys, ts = [*xs, points[-1], end + y / math.tan(math.radians(a))], [*ys, 0.0, y], [thick, thin] * len(points)
        level = self.legs(xs, ys, ts, flat)[-1][2]
        inside, outside = self._cut(xr - thin * 0.94, self.xh - thin * 0.26, 132.0, thin * 0.90)
        inner = [(xs[-1] - level, y, a), (xr - thin * 1.02, bend, 89), inside]
        outer = [(xs[-1], y, a), (xr, bend, 89), outside]
        _, back = reverse((outer[0][:2], edge(outer, 1.0)))
        tail = Cap(inner[0][:2], [*edge(inner, 1.0), ("L", outside[:2]), *back])
        self.zigzag(g, xs, ys, ts, flat, head=self.entry(xl, w, reach, lean), tail=tail)
