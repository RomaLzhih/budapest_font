"""Punctuation of Grand Mono Paris: pearls for dots, a star for the asterisk, crescents for brackets."""

from __future__ import annotations

import math
from dataclasses import replace

from grandmono.clipping import level_crossings
from grandmono.drawing import GlyphCanvas
from grandmono.edges import chevron
from grandmono.glyphs.marks import Marks, approx, crescents, infinity, pair, section, wave
from grandmono.glyphs.punctuation import build_punctuation as _shared, slant_punctuation
from grandmono.metrics import StyleConfig
from grandmono.nodes import Bar, arc, backwards, contour, mirrored, ribbon, turned
from grandmono.paris.kit import OVAL, Atelier
from grandmono.paris.lowercase import double_curve, train

HI, LO = 808.0, -154.0  # brackets: whole pixels at 26 px per em


def sturdy(s: StyleConfig) -> StyleConfig:
    """The style as the operators and arrows see it: their lines are a little stronger than the crossbars of the letters."""
    return replace(s, h_stem=78.0 if s.is_bold else 68.0)


def comma_nodes(p: Atelier, x: float, y: float, k: float = 1.0) -> list[tuple]:
    """A pearl that runs out into a curl. (x, y): the middle of the pearl."""
    r = p.pick(60.0, 72.0) * k
    round_ = arc(x, y, r, p.pick(-76.0, -74.0), -354.0)
    tip, t = (x - r * 0.62, y - r - p.pick(116.0, 122.0) * k), p.h * p.pick(0.76, 0.76) * k
    first, last = round_[0], round_[-1]
    return [
        (first[0], first[1], (72, first[2])), *round_[1:-1], (last[0], last[1], last[2], (0.62, 0.50)), (*tip, (212, None)), (tip[0] - t * 0.50, tip[1] + t * 0.86, (None, 34), (0.55, 0.55)),
    ]


def drop_nodes(x: float, low: float, top: float, a: float, b: float) -> list[tuple]:
    """A drop that stands on its thin end: 2b wide at the foot, 2a at the shoulder, where its straight sides turn into the round head."""
    y = top - a * 1.2
    side = math.degrees(math.atan2(y - low, b - a))
    return [(x - b, low), (x - a, y, (None, side), 1.04), (x, top, 0, 1.04), (x + a, y, (-side, None)), (x + b, low)]


def build_punctuation(s: StyleConfig) -> dict[str, GlyphCanvas]:
    G = _shared(sturdy(s))
    p = Atelier(s)
    v, h, c, W, om, cap, pick, ov = p.v, p.h, p.c, p.W, s.op_mid, p.cap, p.pick, p.ov
    L, R, line = s.left, s.right, sturdy(s).h_stem * 0.95
    lean = 1.06 if s.is_italic else 1.0
    r = pick(60.0, 72.0)
    y0, y1 = r, p.xh - r

    dots: list[tuple[str, float, float]] = []  # pearls are set last, so that they stay round in the italic

    def new(name: str) -> GlyphCanvas:
        G[name] = p.canvas()
        return G[name]

    # ---- dots -----------------------------------------------------------
    new("period")
    new("colon")
    dots += [("period", c, y0), ("colon", c, y0), ("colon", c, y1)]
    contour(new("comma"), comma_nodes(p, c + 12, y0))
    g = new("semicolon")
    contour(g, comma_nodes(p, c + 12, y0))
    dots.append(("semicolon", c + 12, y1))

    g = new("exclam")  # a drop
    a, b = v * pick(0.60, 0.56), h * 0.38
    contour(g, drop_nodes(c, 190.0, cap + 6, a, b))
    dots.append(("exclam", c, y0))

    g = new("question")
    xr, xc, yr = W - pick(92.0, 80.0), c - pick(8.0, 6.0), cap - pick(186.0, 190.0)
    pearl, n, rr = p.hang("tl", pick(84.0, 72.0) + p.R, cap - pick(130.0, 136.0), (xc, cap + ov), (xc, cap + ov - h)), h * 0.42, v * pick(1.04, 1.0)
    x = c + pick(4.0, 4.0)
    contour(g, [
        *backwards(pearl), (xc, cap + ov, 0, OVAL), (xr, yr, -90, 1.02), (pick(398.0, 404.0), pick(366.0, 370.0), -140, 1.0), (x + n, 214, (-90, None)), (x + n, 190), (x - n, 190),
        (x - n, 226, (None, 90), 1.02), (pick(352.0, 344.0), pick(424.0, 436.0), pick(55, 60), 1.02), (xr - rr, yr + 4, 90, OVAL), (xc, cap + ov - h, 180, OVAL),
    ])
    dots.append(("question", x, y0))

    # ---- quotes: drops ----------------------------------------------------
    q, top, low = pick(40.0, 50.0), 808.0, cap - 180.0
    drop = drop_nodes(c, low, top, q, h * 0.32)
    G["quotedbl"], G["quotesingle"] = p.canvas(), p.canvas()
    pair(G["quotedbl"], drop, pick(172.0, 184.0))
    contour(G["quotesingle"], drop)

    # ---- star, angles, caret, tilde --------------------------------------
    p.star(new("asterisk"), c, cap - 170.0, pick(176.0, 184.0), pick(200.0, 206.0), 0.50)
    m = Marks(p, v * pick(0.86, 0.80), h, None, 0.0)
    contour(new("grave"), mirrored(m.acute_nodes(c, cap - 118.0, 172.0), c - 6))
    for name, tip, back in (("less", L + 84, R - 26), ("greater", R - 84, L + 26)):
        chevron(new(name), (tip, om), (back, om + 206), (back, om - 206), line, upright=True)
    chevron(new("asciicircum"), (c, cap), (L + 40, cap - 222), (R - 40, cap - 222), line, upright=False)
    wave(new("asciitilde"), c, om, c - pick(58.0, 52.0), 108.0, 42.0 + line / 2, 62.0, line, h * 0.72, pick(20.0, 22.0), 69.0)

    # ---- lines ------------------------------------------------------------
    g, a = new("numbersign"), v * pick(0.56, 0.50)
    for dx in (-1, 1):
        g.diag_bar(c + dx * 90 - 34, 0, c + dx * 90 + 34, cap, a)
    for y in (cap * 0.655, cap * 0.335):
        g.rect(L - 12, y - line * 0.46, R + 12, y + line * 0.46)
    t = v * pick(0.60, 0.54)
    new("slash").diag_bar(L + 40, -116, R - 40, 808, t)
    new("backslash").diag_bar(L + 40, 808, R - 40, -116, t)
    new("bar").rect(c - t * 0.46, -192, c + t * 0.46, 846)

    # ---- brackets ------------------------------------------------------------
    mid = (HI + LO) / 2
    x, w = c - pick(66.0, 72.0), v * pick(0.72, 0.64)
    shape = [(x, HI), (R - 34, HI), (R - 34, HI - h), (x + w, HI - h), (x + w, LO + h), (R - 34, LO + h), (R - 34, LO), (x, LO)]
    contour(new("bracketleft"), shape)
    contour(new("bracketright"), backwards(turned(shape, c, mid)))

    G["parenleft"], G["parenright"] = crescents(p, c - pick(92.0, 96.0), c + pick(84.0, 82.0), LO, HI, v * pick(0.88, 0.78), h * pick(0.74, 0.74))

    x, t, beak = c + pick(4.0, 2.0), v * pick(0.80, 0.72), c - pick(190.0, 196.0)
    for name, side in (("braceleft", 1), ("braceright", -1)):
        g = new(name)
        for up in (1, -1):
            path = [
                (c + 158, mid + up * (HI - mid - h * 0.42), 180, h * 0.84), (x, mid + up * 322, -90 * up, t), (x, mid + up * 158, -90 * up, t),
                (beak, mid, 180 + 8 * up, h * 0.84),
            ]
            if side < 0:
                path = [(2 * c - n[0], n[1], 180 - n[2], n[3]) for n in path]
            ribbon(g, path, start=90, end=90, split=3)

    # ---- $ % & @ ----------------------------------------------------------------
    g = double_curve(p, pick(66.0, 54.0), W - pick(66.0, 54.0), 46.0, cap - 46.0, p.R * 0.92, v * pick(0.98, 0.94), -29.0)
    q = pick(29.0, 34.0)
    g.rect(c - q, cap - 80, c + q, cap + 77)
    g.rect(c - q, -77, c + q, 80)
    G["dollar"] = g

    g = new("percent")
    rx, H, x, t = pick(118.0, 124.0), pick(306.0, 308.0), pick(32.0, 26.0), pick(46.0, 52.0)
    b = Bar.between((x + 78, 0.0), (W - x - 78, cap), t)
    contour(g, [(b.left(0), 0), (b.right(0), 0), (b.right(cap), cap), (b.left(cap), cap)])
    for x0, y in ((x, cap + ov - H), (W - x - 2 * rx, -ov)):
        p.ring(g, x0, x0 + 2 * rx, y, y + H, v * pick(0.72, 0.62) * lean, h * 0.92 * lean)

    G["ampersand"] = _ampersand(p)
    G["at"] = _at(p, lean)
    k = 0.0
    if s.is_italic:
        slant_punctuation(G, s)
        k = math.tan(math.radians(-s.italic_angle * 0.90))
    for name, x, y in dots:
        p.bead(G[name], x + (y - p.xh / 2) * k, y, r)
    return G


def _ampersand(p: Atelier, bend: float = 300.0) -> GlyphCanvas:
    """One stroke: from an arm with a flat serif round the lower bowl, over the loop at the top, and down the heavy diagonal.

    bend: where the arm starts to turn. Below a thicker serif it has to lie lower.
    """
    g, v, h, pick, W, top, low = p.canvas(), p.v, p.h, p.pick, p.W, p.cap + p.ov, -p.ov
    x = W - pick(85.0, 73.0)
    foot = p.leg((x, 0.0), (x - 264.0, 400.0), v * pick(1.0, 0.92), "right")
    bowl, left, right = v * pick(1.0, 0.92), v * pick(0.86, 0.78), v * pick(0.62, 0.57)  # how heavy: the lower bowl, both sides of the loop
    x0, xb, yb = pick(20.0, 14.0), pick(200.0, 212.0), pick(176.0, 178.0)
    xl, xr, xt, yl, yr = pick(106.0, 92.0), pick(414.0, 430.0), pick(266.0, 270.0), 588.0, 602.0
    cx, cy, a = pick(222.0, 224.0), pick(386.0, 388.0), 35.0  # where the hairline crosses the diagonal
    n = (math.sin(math.radians(a)) * h * 0.52, -math.cos(math.radians(a)) * h * 0.52)
    arm, ya, T = (pick(520.0, 528.0), bend), 385.0, p.T
    foot0, up0 = p.hair((xb, low), arm, 0, 88, (0.56, 0.60), 1)
    y1, y2 = 380.0, 300.0
    contour(g, [
        (arm[0] + pick(52.0, 48.0), ya), (arm[0] + pick(52.0, 48.0), ya - T), (arm[0] + 2, ya - T), (*arm, (None, -92), (0.60, 0.56)), (xb, low, 180, OVAL), (x0, yb, 90, (0.92, 0.66)),
        (cx - n[0], cy - n[1], a, (0.60, 0.72)), (xr - right, yr, 90, OVAL), (xt, top - h, 180, OVAL), (xl + left, yl, -90), (foot.right(y1), y1, foot.down),
        *backwards(p.foot(foot, 0, 0, pick(34.0, 26.0))), (foot.left(y2), y2, foot.up), (xl, yl, 90, OVAL), (xt, top, 0, OVAL), (xr, yr, -90, (0.72, 0.60)), (cx + n[0], cy + n[1], a - 180.0, (0.66, 0.92)),
        (x0 + bowl, yb, -90, OVAL), (*foot0[:2], 0, foot0[3]), (*up0[:2], (88, None)), (up0[0] + 1, ya - T), (arm[0] - h - pick(60.0, 46.0), ya - T), (arm[0] - h - pick(60.0, 46.0), ya),
    ])
    return g


def _at(p: Atelier, lean: float) -> GlyphCanvas:
    g, v, h, pick, W, c = p.canvas(), p.v, p.h, p.pick, p.W, p.c
    t, a = h * pick(1.0, 0.98) * lean, v * pick(0.56, 0.48) * lean
    x0, x1, lo, hi, xa = pick(32.0, 26.0), W - pick(32.0, 26.0), -127.0, 706.0, pick(410.0, 412.0)
    xm, xc, ym, foot, w = pick(474.0, 476.0), c + 4, 300.0, pick(118.0, 116.0), a * 1.10
    end = (pick(470.0, 474.0), lo + pick(48.0, 50.0))
    contour(g, [
        (*end, (None, 205)), (xc + 6, lo, 180, 1.02), (x0, ym, 90, 1.02), (xc, hi, 0, 1.02), (x1, ym + 60, -90, (0.60, 0.50)), (xm, foot, 180, (0.50, 0.60)),
        (xa - a / 2, 222, (113, 90)), (xa - a / 2, 492), (xa + a / 2, 492), (xa + a / 2, 246, -90, 1.02), (xm, foot + t, 0, (0.62, 0.50)), (x1 - a, ym + 66, 90, 1.02),
        (xc, hi - t, 180, 1.02), (x0 + w, ym, -90, 1.02), (xc + 6, lo + t, 0), (end[0] - t * 0.42, end[1] + t * 0.92, (25, None)),
    ])
    p.ring(g, pick(136.0, 130.0), xa + a / 2 - 7, 134, 486, a * 1.14, t)
    return g


def germandbls(s: StyleConfig, lip: float | None = None) -> GlyphCanvas:
    """The sharp s: a long s on a flat serif, and two bowls of which the lower one ends in a pearl.

    lip: how far the serif reaches to the right. In Paris it has none there: it nearly touched the pearl.
    """
    p = Atelier(s)
    g, v, h, pick, low = p.canvas(), p.v, p.h, p.pick, -p.ov
    st, top, waist = Bar(pick(86.0, 72.0), pick(86.0, 72.0) + v), p.asc + 6, 458.0
    xu, xl, xc, xm = p.W - pick(98.0, 84.0), p.W - pick(48.0, 38.0), pick(312.0, 318.0), pick(384.0, 388.0)
    ru, rl = v * pick(0.98, 0.92), v * pick(1.02, 0.96)
    yu, yl, xs = (waist + top) / 2 + 6, (waist + low) / 2 - 2, pick(300.0, 306.0)
    rp = p.R * pick(0.80, 0.70)
    pearl = p.hang("bl", st.xr + pick(24.0, 16.0) + rp, low + rp + pick(34.0, 34.0), (xm, low), (xm, low + h), rp)
    contour(g, [
        *p.foot(st, 0, p.e - 4, pick(20.0, 10.0) if lip is None else lip), (st.xr, top - pick(210.0, 212.0), 90, 1.02), (xc, top - h, 0, OVAL), (xu - ru, yu, -90, OVAL),
        (xs + pick(34.0, 24.0), waist + h / 2, 180), (xs, waist + h / 2), (xs, waist - h / 2), (xs + pick(40.0, 28.0), waist - h / 2, 0, OVAL), (xl - rl, yl + 4, -90, OVAL),
        (xm, low + h, 180, OVAL), *backwards(pearl), (xm, low, 0, OVAL), (xl, yl, 90, OVAL),
        (xu - pick(66.0, 66.0), waist + 2, (150, 28), OVAL), (xu, yu, 90, OVAL), (xc, top, 180, 1.03), (st.xl, top - pick(224.0, 220.0), -90),
    ])
    g.shear(s.italic_angle, pivot_y=p.xh / 2)
    return g


def pi(s: StyleConfig, bar: float = 1.15) -> GlyphCanvas:
    """A hairline with a drop at its left, a slender leg, and a heavy one with a tail of silk. bar: how thick the hairline is, in those of the letters."""
    p = Atelier(s)
    g, v, h, pick, xh = p.canvas(), p.v * p.pick(0.94, 0.86), p.h * bar, p.pick, p.xh
    x0, x1 = pick(34.0, 26.0), p.W - pick(34.0, 26.0)
    a, b = Bar(pick(158.0, 146.0), pick(158.0, 146.0) + v * 0.62), Bar(pick(350.0, 336.0), pick(350.0, 336.0) + v)
    contour(g, [
        *p.spur(x0, xh, pick(136.0, 142.0), -1, -1, h, None, pick(60.0, 54.0)), (x1, xh), (x1, xh - h), (b.xr, xh - h), (b.xr, pick(118.0, 118.0), -90),
        *backwards(train(p, b.xl + pick(92.0, 102.0), b.xr + pick(38.0, 32.0), x1, pick(66.0, 68.0))), (b.xl, pick(132.0, 132.0), 90), (b.xl, xh - h), (a.xr, xh - h), (a.xr, 0), (a.xl, 0), (a.xl, xh - h),
    ])
    return g


def paris_marks(p: Atelier) -> Marks:
    return Marks(p, p.v * p.pick(0.76, 0.70), p.h * p.pick(1.04, 1.04), lambda g, x, y, r: p.bead(g, x, y, r), p.pick(50.0, 58.0), lambda g, *a: contour(g, comma_nodes(*a)), p.h * 0.40)


def dress(p: Atelier, glyphs: dict[str, GlyphCanvas], ext: dict[str, GlyphCanvas]) -> None:
    """Redraw the marks and symbols of the shared module that have a shape of their own here."""
    pick, c = p.pick, p.c
    paris_marks(p).put_on(glyphs, ext)
    k, lean = pick(0.94, 0.90), p.s.italic_angle * 0.7
    right = comma_nodes(p, c + 12, p.cap - 6, k)
    left = turned(right, c + 8, p.cap - pick(62.0, 66.0))
    for name, nodes in (("quoteright", right), ("quoteleft", left)):
        g = p.canvas()
        contour(g, nodes)
        ext[name] = g
        g = p.canvas()
        pair(g, nodes, pick(166.0, 186.0))
        ext[name.replace("quote", "quotedbl")] = g
    if p.s.is_italic:
        for name in ("quoteright", "quoteleft", "quotedblright", "quotedblleft"):
            ext[name].shear(lean, pivot_y=p.xh / 2)
    g = p.canvas()
    for dx in (-190, 0, 190):
        p.bead(g, c + dx, pick(50.0, 58.0), pick(50.0, 58.0))
    ext["ellipsis"] = g
    r = p.R * pick(0.86, 0.80)
    ext["infinity"], ext["section"] = infinity(p, p.v * pick(0.78, 0.68), p.h * 0.94), section(p, p.v * pick(0.84, 0.76), p.h, lambda outer, inner: p.hang("tr", pick(112.0, 118.0) - r, p.cap + p.ov - 294.0 - pick(104.0, 112.0), outer, inner, r))
    ext["approxequal"] = approx(p, glyphs["asciitilde"], pick(196.0, 206.0))
    if p.s.is_italic:
        for name in ("infinity", "section"):
            ext[name].shear(lean, pivot_y=p.s.op_mid)
        # đ: the d of the italic is not as tall as the upright one, and a hairline hangs from its head. So the bar lies lower, and it comes out of the stem on the right.
        g, t, y = glyphs["d"].copy(), sturdy(p.s).h_stem * pick(0.90, 0.78), p.xh + 90.0
        x0, x1 = level_crossings(g, y)[:2]
        g.rect(x0 - 112.0, y - t / 2, max(min(p.W - 8.0, x1 + 50.0), x1 + 20.0), y + t / 2)
        ext["dcroat"] = g
