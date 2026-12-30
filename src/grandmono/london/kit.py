"""Drawing kit of Grand Mono London — Oxford Gothic.

Lancet holds the measurements and architectural primitives for the 600-unit cell:
- diamond: 4-corner broad-nib gothic diamond dot (used on i j punctuation and Marks)
- pillar: vertical gothic shaft with 38° beveled ends and diamond nib spurs
- lancet_ring: pointed Westminster lancet octagon/hexagon with inner hole
- broken_arch: angular diagonal gothic shoulder breaking down into a pillar
- lancet_bowl / half_lancet: pointed gothic bowls overlapping deeply into stems (zero seams)
"""

from __future__ import annotations

from grandmono.drawing import GlyphCanvas, Point
from grandmono.edges import Tool
from grandmono.metrics import StyleConfig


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
    ) -> None:
        """Gothic Textura vertical pillar with crisp 38° beveled ends and diamond nib spurs."""
        w = xr - xl
        bevel = min(w * 0.52, 52.0)
        top_pts = [(xl, y1 - bevel), (xr, y1)] if head_spur != "flat" else [(xl, y1), (xr, y1)]
        bot_pts = [(xr, y0 + bevel), (xl, y0)] if foot_spur != "flat" else [(xr, y0), (xl, y0)]
        g.polygon([*top_pts, *bot_pts])

        sp = self.nib * 0.84 * spur_scale
        th = self.h * 1.08
        if head_spur in ("left", "both"):
            g.polygon([
                (xl - sp, y1 - bevel - sp * 0.44),
                (xl + w * 0.65, y1),
                (xl + w * 0.65, y1 - th),
                (xl - sp + th * 0.40, y1 - bevel - sp * 0.44 - th * 0.60),
            ])
        if head_spur in ("right", "both"):
            g.polygon([
                (xr - w * 0.65, y1),
                (xr + sp, y1 - bevel * 0.40),
                (xr + sp - th * 0.40, y1 - bevel * 0.40 - th),
                (xr - w * 0.65, y1 - th),
            ])
        if foot_spur in ("right", "both"):
            g.polygon([
                (xl, y0),
                (xr, y0),
                (xr + sp, y0 + bevel + sp * 0.35),
                (xr + sp - th * 0.35, y0 + bevel + sp * 0.35 + th * 0.72),
                (xr - w * 0.65, y0 + th),
                (xl, y0 + th),
            ])
        if foot_spur in ("left", "both"):
            g.polygon([
                (xl - sp, y0 + bevel * 0.45),
                (xl + w * 0.65, y0),
                (xl + w * 0.65, y0 + th),
                (xl - sp + th * 0.35, y0 + bevel * 0.45 + th),
            ])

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
        foot: str = "right",
        turned: bool = False,
        spur_scale: float = 1.0,
    ) -> None:
        """Broken-arch gothic shoulder deeply rooted into its left pillar (zero auto-hinter seams)."""
        v = self.v if v is None else v
        h = self.h if h is None else h
        xm = xs + (xr - xs) * 0.54
        yh = h * 1.14
        bevel = min(v * 0.52, 50.0)
        root_x = xs - v * 0.62  # anchored deep inside stem
        pts = [
            (root_x, y_top - roof - 16.0),
            (xm, y_top),
            (xr, y_top - roof * 0.72),
            (xr, bevel if foot != "flat" else 0.0),
            (xr - v, 0.0),
            (xr - v, y_top - roof * 0.72 - yh * 0.45),
            (xm - 6, y_top - yh),
            (root_x, y_top - roof - 16.0 - yh * 0.95),
        ]
        if turned:
            pts = [(self.W - px, self.xh - py) for px, py in pts]
            pts.reverse()
        g.polygon(pts)
        if not turned and foot == "right":
            sp, th = self.nib * 0.84 * spur_scale, self.h * 1.08
            g.polygon([
                (xr - v * 0.65, 0.0),
                (xr + sp, bevel + sp * 0.35),
                (xr + sp - th * 0.35, bevel + sp * 0.35 + th * 0.72),
                (xr - v * 0.65, th),
            ])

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
        pts = [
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
        ]
        if side < 0:
            pts.reverse()
        g.polygon(pts)

    def half_lancet(self, g: GlyphCanvas, xs: float, xr: float, y0: float, y1: float, v: float, h: float) -> None:
        """Architectural pointed gothic capital bowl (B D P R)."""
        xm = xs + (xr - xs) * 0.56
        roof = min(118.0, (y1 - y0) * 0.34)
        yh = h * 1.10
        g.polygon([
            (xs, y1), (xm, y1), (xr, y1 - roof), (xr, y0 + roof), (xm, y0), (xs, y0),
            (xs, y0 + yh), (xm - 14, y0 + yh), (xr - v, y0 + roof + yh * 0.3),
            (xr - v, y1 - roof - yh * 0.3), (xm - 14, y1 - yh), (xs, y1 - yh),
        ])
