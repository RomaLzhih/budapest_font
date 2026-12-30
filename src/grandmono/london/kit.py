"""Drawing kit of Grand Mono London — Oxford Gothic.

Lancet holds the measurements and architectural primitives for the 600-unit cell:
- diamond: 4-corner broad-nib gothic diamond dot (used on i j punctuation and Marks)
- pillar: vertical gothic shaft whose ends are cut with a broad nib and run out into diamond spurs
- arm: a level stroke with a diamond beak at its ends
- lancet_ring: pointed Westminster lancet octagon/hexagon with inner hole
- broken_arch: angular diagonal gothic shoulder breaking down into a pillar
- lancet_bowl / half_lancet: pointed gothic bowls overlapping deeply into stems (zero seams)

Every primitive is one outline without a notch of its own, and strokes that meet share their edges,
so that nothing but the letter is left once the builder has welded them together (weld.py).
"""

from __future__ import annotations

from typing import Sequence

from grandmono.drawing import GlyphCanvas, Point
from grandmono.edges import Tool, level_width
from grandmono.metrics import StyleConfig
from grandmono.nodes import Bar, meet


class Lancet(Tool):
    """Westminster / Oxford Gothic architectural tool tuned for the 600-unit cell."""

    def __init__(self, s: StyleConfig):
        super().__init__(s)
        pick = self.pick
        # Stems inset far enough that outer diamond spurs stay well inside sidebearing floor (30 / 24)
        self.S = pick(82.0, 70.0)
        self.SR = self.W - self.S
        self.O = pick(44.0, 34.0)
        self.OR = self.W - self.O
        self.r = self.v * 1.02
        self.bar = self.h * 1.06
        self.tl = self.v * 0.98
        self.tr = self.v * pick(0.76, 0.72)
        self.flat = pick(60.0, 76.0)
        self.nib = pick(52.0, 48.0)     # outer spur reach = nib * 0.84 -> ~43 / 40u (S - sp >= 38 / 30)
        self.dot = pick(62.0, 74.0)
        self.stud = (pick(64.0, 74.0), pick(77.0, 88.0))  # half width and half height of the diamonds in text: . : ; ! ? i j

    def slope(self, p: Point, q: Point, w: float) -> list[Point]:
        return [(p[0] - w / 2, p[1]), (p[0] + w / 2, p[1]), (q[0] + w / 2, q[1]), (q[0] - w / 2, q[1])]

    def diamond(self, g: GlyphCanvas, cx: float, cy: float, rx: float | None = None, ry: float | None = None) -> None:
        """Crisp 4-corner gothic diamond dot (also passed to PenStyle.dot as dot(g, x, y, r))."""
        rx = self.dot * 0.90 if rx is None else rx
        ry = rx * 1.24 if ry is None else ry
        g.polygon([(cx, cy + ry), (cx + rx, cy), (cx, cy - ry), (cx - rx, cy)])

    def pen_dot(self, g: GlyphCanvas, x: float, y: float, r: float) -> None:
        """Adapter for PenStyle(dot=...) and Marks: keeps top point <= y + r (CEILING-safe!)."""
        self.diamond(g, x, y, r * 0.84, r * 1.00)

    # ---- pillars ----------------------------------------------------------

    def spur(self, where: str, x: float, y: float, w: float, k: float = 1.0) -> list[Point]:
        """A diamond spur at the end of a pillar: from its point, round the cut of the nib, to the edge of the shaft.

        where: "head left", "head right", "foot left" or "foot right". (x, y): that corner of the shaft; w: how
        wide the shaft is. The spur leans against the shaft without an acute notch.
        """
        bevel, reach, th = min(w * 0.52, 52.0), self.nib * 0.84 * k, self.h * 1.08
        drop, run, rise = {
            "head left": (bevel + reach * 0.44, th * 0.40, th * 0.60),
            "head right": (bevel * 0.40, th * 0.40, th),
            "foot left": (bevel * 0.45, th * 0.35, th),
            "foot right": (bevel + reach * 0.35, th * 0.35, th * 0.72),
        }[where]
        side, way = (1 if where.endswith("right") else -1), (1 if where.startswith("foot") else -1)
        if reach - run > 14.0:
            pts = [(reach, drop), (reach - run, drop + rise), (0.0, drop + rise + (reach - run) * 0.45)]
        else:  # the cut of the nib reaches the shaft
            pts = [(reach, drop), (0.0, drop + rise * reach / run)]
        return [(x + side * dx, y + way * dy) for dx, dy in pts]

    def pillar(
        self,
        g: GlyphCanvas,
        xl: float,
        xr: float,
        y0: float,
        y1: float,
        head_spur: str = "left",
        foot_spur: str = "right",
        spur_scale: float = 1.0,
        apex: float = 0.65,
    ) -> None:
        """Gothic Textura vertical pillar. Its left head spur rises to a flat top that begins at `apex` of its width."""
        w = xr - xl
        end = lambda where, x, y: self.spur(where, x, y, w, spur_scale)  # noqa: E731
        head = [*reversed(end("head left", xl, y1)), (xl + w * apex, y1)] if head_spur in ("left", "both") else [(xl, y1)]
        head += [(xr, y1)] + (end("head right", xr, y1) if head_spur in ("right", "both") else [])
        foot = ([*reversed(end("foot right", xr, y0))] if foot_spur in ("right", "both") else []) + [(xr, y0), (xl, y0)]
        foot += end("foot left", xl, y0) if foot_spur in ("left", "both") else []
        g.polygon([*head, *foot])

    # ---- level strokes and diagonals ----------------------------------------

    def beak(self, x: float, y: float, side: int, way: int, spec: Sequence[float] | None) -> list[Point]:
        """The end of an arm, from its outer corner (x, y) round a diamond beak to its inner edge.

        side: 1 for a right end, -1 for a left one; way: 1 if the arm lies above y, -1 if it hangs below.
        spec: where the diamond stands (how far in from the end, how far from the outer edge) and half its
        width and height; None is a plain upright cut.
        """
        if spec is None:
            return [(x, y), (x, y + way * self.bar)]
        into, down, rx, ry = spec
        ry = max(ry, self.bar - down + 28.0)  # it stands out from a bold arm as well
        cx, cy = x - side * into, y + way * down
        back = cx - side * rx * (1.0 - max(self.bar - down, 0.0) / ry)
        return [(x, y), (cx + side * rx, cy), (cx, cy + way * ry), (back, y + way * self.bar)]

    def arm(self, g: GlyphCanvas, x0: float, x1: float, y: float, way: int, left=None, right=None) -> None:
        """A level stroke whose outer edge lies at y: it lies above it if way is 1, below it if way is -1."""
        g.polygon([*self.beak(x1, y, 1, way, right), *reversed(self.beak(x0, y, -1, way, left))])

    def spear(self, g: GlyphCanvas, x0: float, x1: float, y: float) -> None:
        """A level stroke about y that ends in the point of a spear at x1."""
        a, b = self.bar * 0.5, self.bar * 0.58
        g.polygon([(x0, y + a), (x1 - 66, y + a), (x1 - 30, y + b), (x1, y), (x1 - 30, y - b), (x1 - 66, y - a), (x0, y - a)])

    def zed(self, g: GlyphCanvas, x0: float, x1: float, top: float, spec: Sequence[float]) -> None:
        """z and Z in one outline: the diagonal grows out of the ends of the two arms."""
        b = self.bar
        w = level_width((x1 - 34, top - b), (x0 + 34, b), self.tl)
        d = Bar.from_ends((x1 - w / 2, top - b / 2), (x0 + w / 2, b / 2), w)
        head, foot = self.beak(x0, top, -1, -1, spec), self.beak(x1, 0.0, 1, 1, spec)
        g.polygon([
            (x1, top), (x1, top - b / 2), (d.right(b), b), *reversed(foot),
            (x0, 0.0), (x0, b / 2), (d.left(top - b), top - b), *reversed(head),
        ])

    def crotch(self, g: GlyphCanvas, xs: float, top: Point, low: Point, start: Point, end: Point) -> None:
        """The arm and the leg of k and K. The arm runs from `top` down into the stem, whose edge is at xs; the leg
        grows out of the middle of the arm."""
        arm = Bar.from_ends(top, low, level_width(top, low, self.tr))
        leg = Bar.from_ends(start, end, level_width(start, end, self.tl))
        mid = Bar.from_ends(top, low, 0.0)
        x = xs - 20.0  # the arm is cut upright inside the stem
        g.polygon([
            (arm.left(top[1]), top[1]), (arm.right(top[1]), top[1]),
            (x, (x - arm.right(0.0)) / arm.slope), (x, (x - arm.left(0.0)) / arm.slope),
        ])
        g.polygon([meet(leg, "left", mid, "left"), meet(leg, "right", mid, "left"), (leg.right(end[1]), end[1]), (leg.left(end[1]), end[1])])

    # ---- lancets ------------------------------------------------------------

    def lancet_ring(
        self,
        g: GlyphCanvas,
        xl: float,
        xr: float,
        y0: float,
        y1: float,
        v: float | None = None,
        h: float | None = None,
        roof: float = 114.0,
    ) -> None:
        """Westminster pointed gothic lancet octagon with matching inner counter hole."""
        v = self.r if v is None else v
        h = self.h if h is None else h
        cx = (xl + xr) / 2
        roof = min(roof, (y1 - y0) * 0.35)
        tip = 16.0
        g.polygon([
            (cx - tip, y1), (cx + tip, y1),
            (xr, y1 - roof), (xr, y0 + roof),
            (cx + tip, y0), (cx - tip, y0),
            (xl, y0 + roof), (xl, y1 - roof),
        ])
        xi_l, xi_r = xl + v, xr - v
        yh = h * 1.15
        roof_i = max(42.0, roof - yh * 0.44)
        yi1, yi0 = y1 - yh, y0 + yh
        tip_i = 10.0
        g.polygon([
            (cx - tip_i, yi1), (xi_l, yi1 - roof_i), (xi_l, yi0 + roof_i),
            (cx - tip_i, yi0), (cx + tip_i, yi0),
            (xi_r, yi0 + roof_i), (xi_r, yi1 - roof_i), (cx + tip_i, yi1),
        ], hole=True)

    def broken_arch(
        self,
        g: GlyphCanvas,
        xs: float,
        xr: float,
        y_top: float,
        v: float | None = None,
        h: float | None = None,
        roof: float = 116.0,
        turned: bool = False,
        spur_scale: float = 1.0,
        leave: float | None = None,
        foot: list[Point] | None = None,
    ) -> None:
        """Broken-arch gothic shoulder deeply rooted into its left pillar (zero auto-hinter seams).

        It comes down into a pillar with a spur on its right foot. Turned, it is the left stem of u, with the
        head of every other pillar. leave: how high its outer edge leaves the left pillar, in place of the usual
        height; the second arch of m sets out from the shoulder of the first. foot: what the pillar ends in, from its
        right edge around to its left one, in place of that spur.
        """
        v = self.v if v is None else v
        h = self.h if h is None else h
        xm = xs + (xr - xs) * 0.54
        yh = h * 1.14
        root_x = xs - v * 0.62  # anchored deep inside stem
        spur = self.spur("foot right", xr, 0.0, v, spur_scale)
        if turned:
            spur = [(self.W - px, self.xh - py) for px, py in self.spur("head left", self.W - xr, self.xh, v, spur_scale)]
        rise = y_top - roof - 16.0
        if leave is not None:
            rise = y_top - (y_top - leave) * (xm - root_x) / (xm - xs)
        pts = [
            (root_x, rise),
            (xm, y_top),
            (xr, y_top - roof * 0.72),
            *(foot or [*reversed(spur), (xr - v * 0.65, 0.0), (xr - v, 0.0)]),
            (xr - v, y_top - roof * 0.72 - yh * 0.45),
            (xm - 6, y_top - yh),
            (root_x, y_top - roof - 16.0 - yh * 0.95),
        ]
        if turned:
            pts = [(self.W - px, self.xh - py) for px, py in pts]
        g.polygon(pts)

    def hook(self, xl: float, xr: float, reach: float) -> list[Point]:
        """A pillar that breaks to the left below the line, from its right edge around to its left one. reach: how far its point lies from xr."""
        low, yh, x = self.desc, self.h * 1.14, xr - reach
        m = (x + xr) / 2 - self.v * 0.06
        return [(xr, low + 78), (m, low), (x, low + 74), (x + yh * 0.45, low + 74 + yh * 0.8), (m, low + yh), (xl, low + 78 + yh * 0.35)]

    def lancet_bowl(self, g: GlyphCanvas, xs: float, xr: float, y0: float = 0.0, y1: float | None = None) -> None:
        """Pointed gothic lancet bowl rooted deeply into its vertical pillar (b d p q a)."""
        y1 = self.xh if y1 is None else y1
        v, h, ov = self.r, self.h, self.ov
        side = 1 if xr > xs else -1
        xi = xr - side * v
        xm = xs + (xr - xs) * 0.52
        roof = min(114.0, (y1 - y0) * 0.34)
        yh = h * 1.15
        yt, yb = y1 + ov, y0 - ov
        root_x = xs - side * v * 0.58  # rooted deep inside stem so FreeType never splits a seam
        g.polygon([
            (root_x, yt - roof - 12.0),
            (xm, yt),
            (xr, yt - roof * 0.78),
            (xr, yb + roof * 0.78),
            (xm, yb),
            (root_x, yb + roof + 12.0),
            (root_x, yb + roof + 12.0 + yh * 0.95),
            (xm - side * 8, yb + yh),
            (xi, yb + roof * 0.78 + yh * 0.35),
            (xi, yt - roof * 0.78 - yh * 0.35),
            (xm - side * 8, yt - yh),
            (root_x, yt - roof - 12.0 - yh * 0.95),
        ])

    def half_lancet(self, g: GlyphCanvas, xl: float, xr: float, y0: float, y1: float) -> None:
        """Architectural pointed gothic capital bowl (B D P R) on the pillar whose left edge is xl."""
        v, h = self.r, self.h
        xs, xm = xl + self.v * 0.80, xl + self.v / 2 + (xr - xl - self.v / 2) * 0.56
        roof = min(118.0, (y1 - y0) * 0.34)
        yh = h * 1.10
        g.polygon([
            (xs, y1), (xm, y1), (xr, y1 - roof), (xr, y0 + roof), (xm, y0), (xs, y0),
            (xs, y0 + yh), (xm - 14, y0 + yh), (xr - v, y0 + roof + yh * 0.3),
            (xr - v, y1 - roof - yh * 0.3), (xm - 14, y1 - yh), (xs, y1 - yh),
        ])
