"""Kit of Grand Mono Paris: 1900 Art Nouveau corset stems, arched canopies, blossoms, pearls, and Copperplate helpers."""

from __future__ import annotations

import math

from grandmono.drawing import GlyphCanvas, Point
from grandmono.edges import Tool, edge as edge_chain, outline, reverse
from grandmono.metrics import StyleConfig
from grandmono.nodes import Bar, ball, beside, contour, cubic_at, curve, directions, oval

OVAL = 1.02  # squareness of rounds


class Atelier(Tool):
    square = OVAL
    k = 0.0  # slant tangent when used by Copperplate italic

    def __init__(self, s: StyleConfig):
        super().__init__(s)
        pick = self.pick
        self.S, self.SR = pick(90.0, 76.0), self.W - pick(90.0, 76.0)
        self.O, self.OR = pick(50.0, 38.0), self.W - pick(50.0, 38.0)
        self.r = self.v * pick(1.06, 1.03)
        self.T = self.h * pick(0.96, 0.94)
        self.e, self.i = pick(50.0, 42.0), pick(44.0, 30.0)
        self.R = pick(56.0, 66.0)  # pearl radius
        self.dot = pick(60.0, 72.0)
        # Art Nouveau parameters
        self.bar = self.h * 1.04
        self.tl = self.v * 0.96
        self.tr = self.h * pick(1.16, 1.12)
        self.flare = pick(52.0, 44.0)  # sweeping concave petal serif reach (S - flare >= 38 / 32)
        self.pinch = pick(0.14, 0.11)  # corset waist pinch per side

    def slope(self, p: Point, q: Point, w: float) -> list[Point]:
        return [(p[0] - w / 2, p[1]), (p[0] + w / 2, p[1]), (q[0] + w / 2, q[1]), (q[0] - w / 2, q[1])]

    # ---- Art Nouveau upright primitives ---------------------------------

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
        w = xr - xl
        h_s = y1 - y0
        p = w * self.pinch
        ym = y0 + h_s * waist_frac
        th = self.h * 0.98
        tl_x = xl - top_l
        tr_x = xr + top_r
        bl_x = xl - bot_l
        br_x = xr + bot_r

        segs = []
        if top_l > 0 or top_r > 0:
            segs.append(("L", (tr_x, y1)))
            if top_r > 0:
                segs.append(("L", (tr_x, y1 - th * 0.88)))
                segs += edge_chain([(tr_x, y1 - th * 0.88, 180), (xr - p, ym, -90)], 1.04)
            else:
                segs += edge_chain([(xr, y1, -98), (xr - p, ym, -90)], 1.0)
        else:
            segs.append(("L", (xr, y1)))
            segs += edge_chain([(xr, y1, -98), (xr - p, ym, -90)], 1.0)

        if bot_r > 0:
            segs += edge_chain([(xr - p, ym, -90), (br_x, y0 + th * 0.88, 0)], 1.04)
            segs.append(("L", (br_x, y0)))
        else:
            segs += edge_chain([(xr - p, ym, -90), (xr, y0, -82)], 1.0)

        segs.append(("L", (bl_x, y0)))

        if bot_l > 0:
            segs.append(("L", (bl_x, y0 + th * 0.88)))
            segs += edge_chain([(bl_x, y0 + th * 0.88, 0), (xl + p, ym, 90)], 1.04)
        else:
            segs += edge_chain([(xl, y0, 82), (xl + p, ym, 90)], 1.0)

        if top_l > 0:
            segs += edge_chain([(xl + p, ym, 90), (tl_x, y1 - th * 0.88, 180)], 1.04)
            segs.append(("L", (tl_x, y1)))
        else:
            segs += edge_chain([(xl + p, ym, 90), (xl, y1, 98)], 1.0)

        outline(g, (tl_x, y1), segs, hole=False)

    def arched_bar(self, g: GlyphCanvas, xl: float, xr: float, y: float, arch: float = 30.0, t: float | None = None) -> None:
        """Sweeping Paris Métro / Art Nouveau gracefully arched crossbar or canopy."""
        t = self.bar if t is None else t
        xm = (xl + xr) / 2
        a_out = 18.0 if arch > 0 else -18.0
        top_e = edge_chain([(xl, y + t * 0.5, a_out), (xm, y + t * 0.5 + arch, 0), (xr, y + t * 0.5, -a_out)], 1.0)
        bot_e = edge_chain([(xr, y - t * 0.5, 180 - a_out), (xm, y - t * 0.5 + arch * 0.84, 180), (xl, y - t * 0.5, 180 + a_out)], 1.0)
        outline(g, (xl, y + t * 0.5), top_e + [("L", (xr, y - t * 0.5))] + bot_e, hole=False)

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
    ) -> None:
        """High-springing Art Nouveau arch deeply anchored into its left stem, descending into a corset pillar."""
        v = self.v if v is None else v
        h = self.h if h is None else h
        top, xi, xh = self.xh + self.ov, xr - v, self.xh
        xm = xs + (xr - xs) * 0.58
        p = v * self.pinch
        ym = xh * 0.44
        rx = xs - v * 0.55
        one = [(rx, xh - 144, 56), (xm, top, 0), (xr, xh - 154, -90), (xr - p, ym, -90), (xr, 0.0, -82)]
        two = [(rx, xh - 144 - h * 1.10, 60), (xm - 8, top - h, 0), (xi, xh - 166, -90), (xi + p, ym, -90), (xi, 0.0, -98)]
        if turned:
            one, two = ([(self.W - px, xh - py, a + 180) for px, py, a in nodes] for nodes in (one, two))
        self.band(g, one, two, square=1.04)
        if not turned and (bot_r > 0 or bot_l > 0):
            self.corset_stem(g, xi, xr, 0.0, xh * 0.54, bot_l=bot_l, bot_r=bot_r, waist_frac=0.66)

    def nouveau_bowl(self, g: GlyphCanvas, xs: float, xr: float, y0: float = 0.0, y1: float | None = None) -> None:
        """High-waisted blossom bowl deeply rooted into its stem (zero auto-hinter seams)."""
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

    def cap_half(self, g: GlyphCanvas, xs: float, xr: float, y0: float, y1: float, v: float | None = None, h: float | None = None) -> None:
        v = self.r if v is None else v
        h = self.h if h is None else h
        cy = y0 + (y1 - y0) * 0.53
        xm = xs + (xr - xs) * 0.42
        outer = edge_chain([(xs, y1, 0), (xm, y1, 0), (xr, cy, -90), (xm, y0, 180), (xs, y0, 180)], 1.04)
        nodes_i = [(xs, y1 - h, 0), (xm, y1 - h, 0), (xr - v, cy, -90), (xm, y0 + h, 180), (xs, y0 + h, 180)]
        i0, inner = reverse((nodes_i[0][:2], edge_chain(nodes_i, 1.02)))
        outline(g, (xs, y1), outer + [("L", i0)] + inner)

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
