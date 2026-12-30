"""Prague italic: the carved capitals and figures slanted, and a lowercase written with a broad pen.

Nothing loops here. A stem starts with a slanting flag, as a brush sets down,
and leaves in a point. The way up is thin and leaves the stem early; the way
down is heavy, with an angular shoulder. Dots are lozenges. The skeleton of the
letters is glyphs/cursive.py.
"""

from __future__ import annotations

import math

from grandmono.clipping import ABOVE
from grandmono.drawing import GlyphCanvas
from grandmono.edges import Cap, root
from grandmono.glyphs.cursive import Hand, build_lowercase, slanted
from grandmono.metrics import StyleConfig
from grandmono.prague.digits import build_digits
from grandmono.prague.kit import Chisel
from grandmono.prague.lowercase import eth
from grandmono.prague.uppercase import build_uppercase


def build_italic_uppercase(s: StyleConfig) -> dict[str, GlyphCanvas]:
    return slanted(build_uppercase(s), s, s.cap_height, 10.0)


def build_italic_digits(s: StyleConfig) -> dict[str, GlyphCanvas]:
    return slanted(build_digits(s), s, s.fig_height, 6.0)


def build_italic_lowercase(s: StyleConfig) -> dict[str, GlyphCanvas]:
    return build_lowercase(Reed(s))


class Reed(Hand):
    """The hand of Prague: a broad pen, so what goes up is thin and what comes down is heavy."""

    square = 1.12
    W_THIN = (0.98, 1.0)
    L_LEFT = 90.0

    def __init__(self, s: StyleConfig):
        super().__init__(s)
        self.up = s.thin_stem * self.pick(1.14, 1.08)
        self.L, self.R = self.pick(88.0, 77.0), self.pick(504.0, 514.0)
        self.tool = Chisel(s)

    # ---- heads and feet ------------------------------------------------

    def _head(self, xl, y, v, reach, lean=0.0) -> Cap:
        """A flag: the pen comes down at a slant on the left and pulls away into the stem."""
        t, fall = self.up * 0.62, 0.40
        tip = (xl - reach, y + 8 - fall * (reach + v) * 0.92)
        low = y - tip[1] + t + reach * 0.62 + 6 * v / self.v
        return Cap.around([(xl + v, y + 8), tip, (tip[0] + 3, tip[1] - t), (xl + lean * low, y - low)])

    def entry(self, xl, v=None, reach=73.0, lean=0.0) -> Cap:
        return self._head(xl, self.xh, self.v if v is None else v, reach * 0.84, lean)

    def loop(self, g, xl, alone=False) -> Cap:
        return self._head(xl, self.asc, self.v, self.pick(88.0, 76.0) if alone else self.pick(62.0, 52.0))

    def post(self, g, xl, head, v=None, y0=0.0, foot=None) -> None:
        """A stem on the slanting cut a broad pen leaves."""
        v = self.v if v is None else v
        super().post(g, xl, head, v, y0, Cap.around([(xl, y0 - 4), (xl + v, y0 + v * 0.26)]))

    def dot(self, g, x) -> None:
        g.diamond(x, self.pick(694.0, 704.0), *self.tool.dot)

    def _flick(self, xl, v, reach, base=0.0) -> tuple[list, list]:
        """Left and right edge of a foot that turns sharply and leaves in a point."""
        h, xr, y, low = self.h, xl + v, base + 118.0, base + self.low
        tip = (xr + reach * 1.02, base + self.pick(74.0, 78.0))
        near, far = (xr + min(20.0, reach * 0.22), low + h * 0.86), (tip[0] - 10, tip[1] + self.up * 0.40)
        rise = math.degrees(math.atan2(far[1] - near[1], far[0] - near[0]))
        a = min(16.0, max(3.0, 2 * rise - 47))  # a long tail (i l t) starts out level, so that it bends all the way
        return (
            [(xl, y, -90), (xl + v * 0.80, low, 0, 1.12), (*tip, 47)],
            [(xr, y - 22, -90), (*near, a), (*far, min(47.0, 2 * rise - a))],
        )

    def flick(self, g, xl, head, y1=0.0, reach=95.0, base=0.0) -> None:
        if y1 >= self.asc - 1:  # d
            head = self.loop(g, xl)
        elif y1 > self.xh + 60:  # t: one slanting cut
            head = Cap.around([(xl + self.v, y1 + 16), (xl, y1 - 26)])
        left, right = self._flick(xl, self.v, reach, base)
        self.band(g, [(xl, y1, -90), *left], [(xl + self.v, y1, -90), *right], square=1.04, head=head)

    def _sweep(self, xr, reach) -> tuple[list, list]:
        """Left and right edge of a foot that swings to the left below the line, where it ends in a slanting cut."""
        low, x = self.desc - 8, xr - self.v
        a, b = (xr - reach, low + self.pick(40, 46), 158), (xr - reach + 12, low + self.pick(40, 46) + self.h * 1.06, 150)
        return [(x, low + 214, -90), (xr - reach * 0.57, low + self.h * 0.86, 180), b], [(xr, low + 226, -90), (xr - reach * 0.52, low, 180), a]

    def sweep(self, g, xr, head, reach) -> None:
        left, right = self._sweep(xr, reach)
        self.band(g, [(xr, self.xh, -90), *right], [(xr - self.v, self.xh, -90), *left], head=head, square=1.02)

    # ---- arches and bowls ----------------------------------------------

    def eth(self, g, xl, xr) -> None:
        eth(self.tool, g, xl, xr)

    def leave(self, xs, yo, t, a=58.0) -> tuple[list, list]:
        """The two edges run side by side: a stroke of the same thin width all the way up."""
        low = yo - t / math.cos(math.radians(a))
        return [root((xs, yo, a)), (xs, yo, a)], [root((xs, low, a + 2), depth=24.0), (xs, low, a + 2)]

    def spring(self, g, xs, xr, v=None, h=None, t=None, branch=132.0, reach=0.0, foot=None, turned=False, hook=0.0) -> None:
        """An arch that leaves its stem low down, thin, and turns hard at the shoulder."""
        v, h, t = self.v if v is None else v, self.h * 0.96 if h is None else h, self.up if t is None else t
        w, xh, pick = xr - xs, self.xh, self.pick
        narrow = branch < 100  # m
        if narrow:
            t *= pick(1.18, 1.26)
        h *= 1.12
        xi = xs + (w - v) * pick(0.86, 0.94)  # the top of the counter lies far to the right
        xt = xi - v * pick(0.12, 0.24)
        yo = xh - branch * (1.30 if narrow else 1.56)
        up, low = self.leave(xs, yo, t, min(max(58.0, math.degrees(math.atan2(self.top - yo, xt - xs)) + 11), 66.0))
        up[1] = (*up[1], 1.04)
        one = [*up, (xt, self.top, 0, 1.20), (xr, xh - 150, -90)]
        two = [*low, (xi, self.top - h, 0, 0.96), (xr - v, xh - 196, -90)]
        left, right = self._sweep(xr, hook) if hook else self._flick(xr - v, v, reach) if reach else ([(xr - v, -4, -90)], [(xr, v * 0.26, -90)])
        one, two = one + right, two + left
        if turned:
            one, two = ([(xs + xr - n[0], xh - n[1], None if n[2] is None else n[2] + 180, *n[3:]) for n in nodes] for nodes in (one, two))
        self.band(g, one, two, fit=[(1, 1, t * 1.02)], foot=foot, square=1.04)

    def pod(self, g, xl, xs) -> None:
        """Heavy on the left, pointed below, where a thin stroke goes back up into the stem."""
        v, h, t, xh = self.v, self.h, self.up, self.xh
        w, m = xs - xl, xh * 0.46
        rise = (xs, 196, 56)
        one = [(xs + 40, xh, 180), (xl + w * 0.66, xh, 180), (xl, m - 6, -90), (xl + w * 0.34, self.low, 0), rise, root(rise, 1)]
        two = [
            (xs + 40, xh - h, 180), (xl + w * 0.70, xh - h, 180), (xl + v * 1.02, m, -90),
            (xl + w * self.pick(0.42, 0.48), self.low + h * 0.92, 8), (xs, 196 + t * 2.4, 74), (xs + 40, 196 + t * 2.4, None),
        ]
        self.band(g, one, two, square=1.02)

    def ring(self, g, xl, xr, y0, y1) -> None:
        self.tool.leaning(g, xl, xr, y0, y1, k=0.9, square=1.02)

    def cup(self, g, xl, points, xr, thick, thin, flat, reach=73.0) -> None:
        xs, ys, w, lean = self.zigzag_nodes(xl, points, thick, flat)
        end, xh = points[-1] + flat / 2, self.xh
        self.zigzag(g, xs + [end], ys + [0.0], [thick, thin] * (len(points) - 1) + [thick], flat, head=self.entry(xl, w, reach, lean))
        # the last stroke grows out of the foot, which is w wide, and stays inside it on the left
        y = xh - 104.0
        a = math.degrees(math.atan2(y, xr - thin - end)) - 5
        slope = math.radians(a)
        foot = max(end - thin * 0.62, end - w + 1 + thin / 2 / math.sin(slope) - 8 / math.tan(slope))
        self.trace(g, [
            (foot, -8, a, thin), (xr - thin * 0.54, y, 87, thin * 1.06), (xr - thin * 1.02, xh - thin * 0.20, 138, thin * 0.86),
        ], square=0.96, clip=[ABOVE(0.0)])

    # ---- where a stroke thins out: the pen is lifted, and the cut stands upright

    def tail(self, x, y, a):
        return (x, y, a), (x, y + self.up * 0.80, a + 2)

    def tip(self, x, y, a, k, start=False):
        return (x, y, a, self.up * k), True

    def end(self, where, x, y, start, scale=1.0):
        """An arm swells towards its end and is cut at a slant."""
        half = self.h * 0.60 * scale
        up, right = where[0] == "t", where[1] == "r"
        nodes = ((half, -24.0, 0.0), (-half, -44.0, 9.0)) if up else ((-half, 24.0, 0.0), (half, 44.0, 9.0))
        out = []
        for dy, a, dx in nodes:
            out.append((x - dx if right else x + dx, y + dy, (a if right else 180 - a) + (180 if start else 0)))
        return out[0], out[1]
