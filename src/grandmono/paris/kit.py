"""Kit of Grand Mono Paris: 1900 Art Nouveau corset stems, arched canopies, blossoms, pearls, and Copperplate helpers."""

from __future__ import annotations

import math

from grandmono.drawing import GlyphCanvas, Point
from grandmono.edges import Tool, edge as edge_chain, level_width, outline, polar, reverse
from grandmono.metrics import StyleConfig
from grandmono.nodes import Bar, backwards, ball, beside, contour, cubic_at, curve, directions, mirrored, oval
from grandmono.nodes import turned as turn_over

OVAL = 1.02  # squareness of rounds
PETAL = (0.82, 0.64)  # how far the handles of the edge between a waist and the end of a serif reach: along the stem, and along the serif


class Corset:
    """A waisted stem as its two edges: what an outline needs to run along it and on into an arch, a hook or a hood.

    pinch: how far each edge draws in at the waist. tip: how thick the serifs are at their ends.
    """

    def __init__(self, xl: float, xr: float, waist: float, pinch: float, tip: float):
        self.xl, self.xr, self.waist, self.pinch, self.tip = xl, xr, waist, pinch, tip

    def up(self, k=None) -> list[tuple]:
        """The waist of the left edge, on the way up. k: the curve above it, if that does not run into a serif."""
        return [(self.xl + self.pinch, self.waist, 90, PETAL if k is None else k)]

    def down(self, k=None) -> list[tuple]:
        """The waist of the right edge, on the way down."""
        return [(self.xr - self.pinch, self.waist, -90, PETAL if k is None else k)]

    def head(self, y: float, left: float = 0.0, right: float = 0.0) -> list[tuple]:
        """From the left edge over the head to the right one. left, right: how far the petal serifs reach."""
        out = [(self.xl - left, y - self.tip, (180, None)), (self.xl - left, y)] if left > 0 else [(self.xl, y, (98, None))]
        return out + ([(self.xr + right, y), (self.xr + right, y - self.tip, (None, 180), PETAL[::-1])] if right > 0 else [(self.xr, y, (None, -98), 1.0)])

    def foot(self, y: float, left: float = 0.0, right: float = 0.0) -> list[tuple]:
        """From the right edge under the foot to the left one."""
        out = [(self.xr + right, y + self.tip, (0, None)), (self.xr + right, y)] if right > 0 else [(self.xr, y, (-82, None))]
        return out + ([(self.xl - left, y), (self.xl - left, y + self.tip, (None, 0), PETAL[::-1])] if left > 0 else [(self.xl, y, (None, 82), 1.0)])


class Atelier(Tool):
    square = OVAL
    k = 0.0  # slant tangent when used by Copperplate italic

    def __init__(self, s: StyleConfig):
        super().__init__(s)
        pick = self.pick
        self.S, self.SR = pick(92.2, 73.2), self.W - pick(92.2, 73.2)
        self.O, self.OR = pick(50.0, 38.0), self.W - pick(50.0, 38.0)
        self.r = self.v * pick(1.06, 1.03)
        self.T = self.h * pick(0.96, 0.94)
        self.e, self.i = pick(50.0, 42.0), pick(44.0, 30.0)
        self.R = pick(56.0, 66.0)  # pearl radius
        self.dot = pick(60.0, 72.0)
        self.tittle = pick(711.0, 692.0)  # the middle of the dot on i and j
        # Art Nouveau parameters
        self.bar = self.h * 1.04
        self.tl = self.v * 0.96
        self.tr = self.h * pick(1.16, 1.12)
        self.flare = pick(52.0, 44.0)  # how far the concave petal serifs of the stems reach out
        self.pinch = pick(0.065, 0.06)  # how far each edge draws in at the corset waist, as a part of the stem
        self.tip = pick(40.0, 48.0)  # thickness of the petal serifs at their ends

    def slope(self, p: Point, q: Point, w: float) -> list[Point]:
        return [(p[0] - w / 2, p[1]), (p[0] + w / 2, p[1]), (q[0] + w / 2, q[1]), (q[0] - w / 2, q[1])]

    # ---- Art Nouveau upright primitives ---------------------------------

    def corset(self, xl: float, xr: float, waist: float) -> "Corset":
        return Corset(xl, xr, waist, (xr - xl) * self.pinch, self.tip)

    def corset_stem(
        self,
        g: GlyphCanvas,
        xl: float,
        xr: float,
        y0: float,
        y1: float,
        top_l: float = 0.0,
        top_r: float = 0.0,
        bot_l: float = 0.0,
        bot_r: float = 0.0,
        waist_frac: float = 0.52,
    ) -> None:
        """Signature Parisian Art Nouveau corset-waisted stem flaring smoothly into floral serifs."""
        st = self.corset(xl, xr, y0 + (y1 - y0) * waist_frac)
        contour(g, [*st.up(None if top_l > 0 else 1.04), *st.head(y1, top_l, top_r), *st.down(None if bot_r > 0 else 1.04), *st.foot(y0, bot_l, bot_r)])

    def arched_bar(
        self, g: GlyphCanvas, xl: float, xr: float, y: float, arch: float = 30.0, t: float | None = None,
        left: tuple | None = None, right: tuple | None = None, flat: bool = False, foot: float | None = None, head: Point | None = None,
    ) -> None:
        """Sweeping Paris Métro / Art Nouveau gracefully arched crossbar or canopy. y: the middle of its ends.

        left, right: a pearl (x, y, radius) at that end. It hangs under the bar or sits on it, and the edge on
        the far side runs into its rim without a corner. flat: the lower edge is level, for a serif at the foot.
        foot, head: the bar grows out of the foot of a stem, whose right edge stands at this x on the baseline, or
        out of its head, whose flat top it leaves at this point.
        """
        t = self.bar if t is None else t
        xm, a, hi, lo = (xl + xr) / 2, 18.0, y + t * 0.5, y - t * 0.5
        over, under = (xm, hi + arch, 0), (xm, lo if flat else lo + arch * 0.84, 180)
        nw, ne = [(xl, hi, (None, a))], [(xr, hi, (-a, None))]
        se, sw = ([(xr, lo)], [(xl, lo)]) if flat else ([(xr, lo, (None, 180 - a))], [(xl, lo, (180 + a, None))])
        if foot is not None:
            sw, under = [(foot, 0.0, (180, None)), (xl, 0.0)], (max(xm, foot + 150.0), under[1], 180)
        if head is not None:
            nw = [(xl, head[1]), (*head, (None, 0))]
        for pearl, side in ((left, -1), (right, 1)):
            if not pearl:
                continue
            x, py, r = pearl
            hangs = py < y
            run = into_pearl(over if hangs else (*under[:2], 0), (xr, hi if hangs else lo, -a), (x if side > 0 else 2 * xm - x, py, r))
            run = run if side > 0 else mirrored(run, xm)
            if side > 0:
                ne, se = (run, se) if hangs else (ne, backwards(run))
            else:
                nw, sw = (backwards(run), sw) if hangs else (nw, run)
            self.bead(g, *pearl)
        contour(g, [*sw, *nw, over, *ne, *se] if flat else [*sw, *nw, over, *ne, *se, under])

    def blossom_ring(self, g: GlyphCanvas, xl: float, xr: float, y0: float, y1: float, v: float | None = None, h: float | None = None) -> None:
        """High-waisted Parisian blossom oval (belly perched at 53.5% height)."""
        v = self.r if v is None else v
        h = self.h if h is None else h
        cx, H = (xl + xr) / 2, y1 - y0
        cy_o = y0 + H * 0.535
        cy_i = y0 + H * 0.515
        nodes_o = [(cx, y1, 0), (xr, cy_o, -90), (cx, y0, 180), (xl, cy_o, 90), (cx, y1, 0)]
        outline(g, nodes_o[0][:2], edge_chain(nodes_o, 1.04), hole=False)
        nodes_i = [(cx, y1 - h, 0), (xr - v, cy_i, -90), (cx, y0 + h, 180), (xl + v, cy_i, 90), (cx, y1 - h, 0)]
        outline(g, nodes_i[0][:2], edge_chain(nodes_i, 1.02), hole=True)

    def nouveau_arch(
        self,
        g: GlyphCanvas,
        xs: float,
        xr: float,
        v: float | None = None,
        h: float | None = None,
        bot_l: float = 0.0,
        bot_r: float = 0.0,
        turned: bool = False,
        foot: list[tuple] | None = None,
    ) -> None:
        """High-springing Art Nouveau arch deeply anchored into its left stem, descending into a corset pillar.

        Arch and pillar are one outline. Turned, it is the left stem of u, and bot_r the reach of its head serif.
        foot: what the arch comes down into, from its right edge around to its left one, in place of that pillar.
        """
        v = self.v if v is None else v
        h = self.h if h is None else h
        top, xi, xh = self.xh + self.ov, xr - v, self.xh
        xm = xs + (xr - xs) * 0.58
        rx = xs - v * 0.55
        st = self.corset(xi, xr, xh * 0.40)
        nodes = [
            (rx, xh - 144, (None, 56), 1.04), (xm, top, 0, 1.04), (xr, xh - 154, -90, 1.0), *(foot or [*st.down(), *st.foot(0.0, bot_l, bot_r), *st.up(1.0)]),
            (xi, xh - 166, 90, 1.04), (min(xm - 8, xi - 0.20 * (xi - xs)), top - h, 180, 1.04), (rx, xh - 144 - h * 1.4, (238, None)),
        ]
        contour(g, turn_over(nodes, self.W / 2, xh / 2) if turned else nodes)

    def hook(self, g: GlyphCanvas, xl: float, xr: float, y1: float, x: float) -> list[tuple]:
        """A stem from the height y1 down that sweeps to the left below the line, from its right edge around to its left one.

        x: where its hairline ends in a pearl, which is drawn here."""
        low, h, m = self.desc, self.h, (x + xr) / 2 - 34.0
        st = self.corset(xl, xr, low + 114 + (y1 - low - 114) * 0.52)
        self.bead(g, x + 10, low + 84, self.R * 0.90)
        return [
            *st.down(1.0), (xr, low + 162, -90, 1.04), (m, low, 180, 1.04), (x, low + 76, (128, None)),
            (x + h * 0.7, low + 98, (None, 308), 1.04), (m + 4, low + h, 0, 1.04), (xl, low + 166, 90, 1.0), *st.up(1.0),
        ]

    def nouveau_bowl(self, g: GlyphCanvas, xs: float, xr: float, y0: float = 0.0, y1: float | None = None, flag: bool = False) -> None:
        """High-waisted blossom bowl deeply rooted into its stem (zero auto-hinter seams).

        flag: the head of the stem runs out level until it meets the crest of the bowl (q and the one-story g).
        """
        y1 = self.xh if y1 is None else y1
        v, h, ov = self.r, self.h, self.ov
        H, side = y1 - y0, 1 if xr > xs else -1
        cy = y0 + H * 0.53
        face = lambda a: a if side > 0 else 180 - a
        xi = xr - side * v
        xo, xn = xs + (xr - xs) * 0.54, xs + (xi - xs) * 0.50
        rx = xs - side * v * 0.55
        one = [(rx, y1 - 92, face(48)), (xo, y1 + ov, face(0)), (xr, cy, -90), (xo, y0 - ov, face(180)), (rx, y0 + 92, face(132))]
        two = [(rx, y1 - 92 - h * 1.14, face(54)), (xn, y1 + ov - h, face(0)), (xi, cy, -90), (xn, y0 - ov + h, face(180)), (rx, y0 + 92 + h * 1.14, face(126))]
        self.band(g, one, two, square=1.04)
        if flag:
            crest = curve(one[0][:2], one[1][:2], one[0][2], one[1][2], 1.04)[1:]
            u = min((i / 400 for i in range(400)), key=lambda t: abs(cubic_at(one[0][:2], crest, t)[1] - y1))
            x, back = cubic_at(one[0][:2], crest, u)[0], xs - side * v * 0.3
            g.polygon([(x, y1), (back, y1), (back, y1 - h * 1.1), (x, y1 - h * 0.3)])

    def cap_half(self, g: GlyphCanvas, xs: float, xr: float, y0: float, y1: float, v: float | None = None, h: float | None = None) -> None:
        v = self.r if v is None else v
        h = self.h if h is None else h
        cy = y0 + (y1 - y0) * 0.53
        xm = xs + (xr - xs) * 0.42
        outer = edge_chain([(xs, y1, 0), (xm, y1, 0), (xr, cy, -90), (xm, y0, 180), (xs, y0, 180)], 1.04)
        nodes_i = [(xs, y1 - h, 0), (xm, y1 - h, 0), (xr - v, cy, -90), (xm, y0 + h, 180), (xs, y0 + h, 180)]
        i0, inner = reverse((nodes_i[0][:2], edge_chain(nodes_i, 1.02)))
        outline(g, (xs, y1), outer + [("L", i0)] + inner)

    def crossed(self, g: GlyphCanvas, x: float, top: float) -> None:
        """x and X: a heavy and a light diagonal; the heavy one wears an arched serif at its head and at its foot."""
        W, h = self.W, self.h
        w1 = level_width((x, top), (W - x, 0), self.tl)
        w2 = level_width((W - x, top), (x, 0), self.tr)
        heavy = Bar.from_ends((x + w1 * 0.45, top), (W - x - w1 * 0.45, 0), w1)
        g.polygon(self.slope((x + w1 * 0.45, top), (W - x - w1 * 0.45, 0), w1))
        g.polygon(self.slope((W - x - w2 * 0.45, top), (x + w2 * 0.45, 0), w2))
        inner = heavy.right(top - h * 0.98)  # the serif ends where its lower corner lies on the stroke
        self.arched_bar(g, x - 16, inner, top - h * 0.5, arch=12, t=h * 0.96)
        self.arched_bar(g, W - inner, W - x + 16, h * 0.49, arch=12, t=h * 0.98, flat=True)

    def zed(self, g: GlyphCanvas, x: float, top: float, arch: float, base: float) -> None:
        """z and Z: a canopy, an arched base, and a heavy diagonal from the corner of the one to that of the other. top: the crest."""
        W, t = self.W, self.h * 1.04
        y1, y0 = top - arch - t / 2, self.h * 0.5
        self.arched_bar(g, x, W - x, y1, arch=arch, t=t)
        self.arched_bar(g, x, W - x, y0, arch=base, t=t)
        hi, lo, w = y1 - t / 2, y0 + t / 2, self.tl
        for _ in range(12):
            w = self.tl * 1.05 * math.hypot(1.0, (W - 2 * x - w) / (hi - lo))
        k = (W - 2 * x - w) / (hi - lo)
        g.polygon([(x, lo), (x + k * (y1 - lo), y1), (W - x, y1), (W - x, hi), (W - x - k * (hi - y0), y0), (x, y0)])

    def arm(self, g: GlyphCanvas, x: float, y: float, r: float, root: Point, a: float, b: float, **kw) -> None:
        """The thin arm of k and K, from a pearl at (x, y), whose rim its upper edge leaves without a corner, down to its root."""
        t = self.h * 1.06
        dx, dy = polar(a - 90.0, r - t / 2)
        self.trace(g, [(x + dx, y + dy, a, t), (*root, b, self.h * 1.02)], square=1.0, **kw)
        self.bead(g, x, y, r)

    def silk_leg(self, g: GlyphCanvas, start: tuple, hip: tuple, x: float, cut: float, tuck: tuple = (0.0, 0.0)) -> None:
        """The leg of k K R: a heavy stroke that swings out into a tail of silk, cut upright at x.

        start, hip: (x, y, direction, thickness) of its middle where it grows out of the arm or the bowl and where
        the tail begins. cut: the thickness of the tail at its end. tuck: how much of its right and of its left edge
        is left out at the start, where it would come out on the other side of the arm; below 0 it runs on straight,
        as far as the arm needs to cover its beginning.
        """
        y, sides = 22.0, []
        for k in (1, -1):
            sides.append([(px + k * n[0], py + k * n[1], a) for px, py, a, t in (start, hip) for n in (polar(a + 90.0, t / 2),)])
        way = lambda a, b: math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))  # noqa: E731

        def at(edge, u):
            p, q = edge
            if u < 0:
                dx, dy = polar(p[2], u * math.dist(p[:2], q[:2]))
                return p[0] + dx, p[1] + dy
            return cubic_at(p[:2], curve(p[:2], q[:2], p[2], q[2], 1.02)[1:], u)

        one, two = sides
        first, last, end = at(one, tuck[0]), at(two, tuck[1]), (x, y + cut / 2)
        thigh, knee = at(one, 0.70), at(one, 0.97)  # the hip is rounded, so that its edge reaches the tail without a corner
        contour(g, [
            (*first, (None, way(first, at(one, tuck[0] + 0.01)))), (*thigh, way(thigh, at(one, 0.71)), 1.0), (*knee, way(knee, (end[0] - 9.0, end[1])), 1.0),
            (*end, (0, None)), (x, y - cut / 2, (None, 194), 1.02),
            (*two[1][:2], two[1][2] + 180.0, 1.02), (*last, (way(at(two, tuck[1] + 0.01), last), None)),
        ])

    # ---- serifs & copperplate helpers (kept for italic.py & punctuation.py) ----

    def foot(self, st: Bar, y: float = 0.0, left=None, right=None, T=None) -> list[tuple]:
        left, right, T = self.e if left is None else left, self.i if right is None else right, self.T if T is None else T
        out: list[tuple] = []
        if left > 0:
            x = st.left(y) - left
            out += [(st.left(y + T), y + T), (x, y + T), (x, y)]
        else:
            out.append((st.left(y), y))
        if right > 0:
            x = st.right(y) + right
            out += [(x, y), (x, y + T), (st.right(y + T), y + T)]
        else:
            out.append((st.right(y), y))
        return out

    def head(self, st: Bar, y: float, left=None, right=0.0, T=None) -> list[tuple]:
        left, T = self.e if left is None else left, self.T if T is None else T
        out: list[tuple] = []
        if right > 0:
            x = st.right(y) + right
            out += [(st.right(y - T), y - T), (x, y - T), (x, y)]
        else:
            out.append((st.right(y), y))
        if left > 0:
            x = st.left(y) - left
            out += [(x, y), (x, y - T), (st.left(y - T), y - T)]
        else:
            out.append((st.left(y), y))
        return out

    def ring(self, g: GlyphCanvas, x0, x1, y0, y1, v=None, h=None, k: float = OVAL) -> None:
        v, h = self.r if v is None else v, self.h if h is None else h
        oval(g, x0, x1, y0, y1, k)
        oval(g, x0 + v, x1 - v, y0 + h, y1 - h, k * 0.99, True)

    def pearl(self, where: str, x: float, y: float, r=None, touch: float = 40.0, at: float = 124.0, out: float = 158.0) -> list[tuple]:
        return ball(where, x, y, self.R if r is None else r, touch, at, out)

    def hang(self, where: str, x: float, y: float, outer, inner, r=None, neck=None, q: float = 1.0) -> list[tuple]:
        r, neck = self.R if r is None else r, self.h * 1.0 if neck is None else neck
        fx, fy = (1 if "r" in where else -1), (1 if "t" in where else -1)
        (ax, ay), (bx, by) = ((fx * (px - x), fy * (py - y)) for px, py in (outer, inner))

        def point(t: float) -> tuple[float, float]:
            return r * math.cos(math.radians(t)), r * math.sin(math.radians(t))

        def lopsided(t: float) -> float:
            c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
            cross = (r - ay * s) / c
            return (cross - ax) - q * math.hypot(cross - r * c, ay - r * s)

        touch = min((t / 4 for t in range(8, 340)), key=lambda t: abs(lopsided(t)))
        run = curve((ax, ay), point(touch), 0.0, touch - 90.0, OVAL)
        pts = [cubic_at((ax, ay), run[1:], i / 60) for i in range(61)] if run[0] == "C" else [(ax, ay), point(touch)]
        at = next((a for a in range(int(touch) + 8, 176) if min(math.dist(point(a), e) for e in pts) >= neck), 150)
        px, py = point(at)
        steep = math.degrees(math.atan2(by - py, px - bx))
        return ball(where, x, y, r, touch, float(at), 180.0 - 2.0 * max(steep, 4.0))

    def bead(self, g: GlyphCanvas, x: float, y: float, r=None) -> None:
        r = self.dot if r is None else r
        oval(g, x - r, x + r, y - r, y + r)

    def pearl_join(self, x: float, y: float, r: float, deg: float, tangent: float) -> tuple[tuple[float, float, float], tuple[float, float, float]]:
        """Exact circle-rim outer node (G1 tangent) and centered inner node tucked safely inside a pearl."""
        rad = math.radians(deg)
        outer = (x + r * math.cos(rad), y + r * math.sin(rad), tangent)
        inner = (x - r * 0.14 * math.cos(rad), y - r * 0.14 * math.sin(rad), tangent)
        return outer, inner

    def star(self, g: GlyphCanvas, x: float, y: float, rx: float, ry: float, k: float = 0.60, hole: bool = False) -> None:
        """A star of four points with hollow concave sides."""
        contour(g, [(x, y + ry, (90, -90), k_pair(k)), (x + rx, y, (0, 180), k_pair(k)), (x, y - ry, (-90, 90), k_pair(k)), (x - rx, y, (180, 0), k_pair(k))], hole)

    def hair(self, p, q, a: float, b: float, k=None, side: int = 1, stop=None, end=None, t0=None, t1=None) -> list[tuple]:
        t0, t1 = self.h if t0 is None else t0, self.h if t1 is None else t1
        if end is None:
            return beside(p, q, a, b, k, t0, t1, side, self.k, stop)
        back = (k[1], k[0]) if isinstance(k, tuple) else k
        first, last = beside(q, p, b + 180.0, a + 180.0, back, t1, t0, -side, self.k, end)
        return [(*last[:2], a, (first[3][1], first[3][0])), (*first[:2], first[2] - 180.0)]

    def spur(self, x: float, y: float, height: float, way: int, side: int, bar=None, tip=None, level=None) -> list[tuple]:
        bar, tip = self.h if bar is None else bar, self.pick(17.0, 21.0) if tip is None else tip
        level = self.pick(98.0, 92.0) if level is None else level
        a, b = (0.0 if side > 0 else 180.0), (82.0 if way > 0 else -82.0)
        if side < 0:
            b = 180.0 - b
        end = y + way * height
        return [(x - side * level, y + way * bar, a, (0.62, 0.52)), (x - side * tip, end, (b, None)), (x, end), (x, y)]

    def leg(self, p, q, t: float, side: str) -> Bar:
        k = (q[0] - p[0]) / (q[1] - p[1])
        w = t * math.hypot(1.0, k)
        return Bar(p[0], p[0] + w, k, p[1]) if side == "left" else Bar(p[0] - w, p[0], k, p[1])


def flow(points) -> list[tuple]:
    pts, given = [n[:2] for n in points], [n[2] if len(n) > 2 else None for n in points]
    return [(*p, a) for p, a in zip(pts, directions(pts, given))]


def edge(points) -> list[tuple]:
    n = flow(points)
    return [(n[0][0], n[0][1], (None, n[0][2])), *n[1:-1], (n[-1][0], n[-1][1], (n[-1][2], None))]


def loop(points) -> list[tuple]:
    n = flow(points)
    return [(n[0][0], n[0][1], (n[-1][2], n[0][2])), *n[1:-1]]


def k_pair(k: float) -> tuple[float, float]:
    return (k, k)


def into_pearl(middle: tuple, end: tuple, pearl: tuple) -> list[tuple]:
    """The edge of an arched bar on its way from the middle to its right end (x, y, direction), led round into the rim of a pearl."""
    (x, y, r), up = pearl, 1 if pearl[1] < end[1] else -1
    run = curve(middle[:2], end[:2], middle[2], end[2])[1:]
    at = lambda t: cubic_at(middle[:2], run, t)  # noqa: E731
    u = min((i / 60 for i in range(60)), key=lambda t: abs(at(t)[0] - (x - 0.75 * r)))
    (x0, y0), (x1, y1) = at(u), at(u + 0.01)
    rim, way = (42.0, -48.0) if up > 0 else (-90.0, 0.0)  # a bead that sits on the bar is met at its lowest point
    dx, dy = polar(rim, r)
    return [(x0, y0, math.degrees(math.atan2(y1 - y0, x1 - x0))), (x + dx, y + dy, (way, None))]
