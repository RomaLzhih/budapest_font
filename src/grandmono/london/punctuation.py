"""Punctuation, sharp s (germandbls), pi, and accented-mark styling for Grand Mono London (Oxford Gothic).

Diamonds for dots, faceted gothic wedges for quotes, six-ray diamond star asterisk,
pointed gothic question mark and percent rings, architectural brackets, and CEILING-safe
Marks (<= 876) so every accented capital stays inside macOS's 880 ascender line.
"""

from __future__ import annotations

import math

from grandmono.drawing import GlyphCanvas
from grandmono.edges import chevron
from grandmono.glyphs.marks import Marks, approx, crescents, infinity, pair, section, wave
from grandmono.glyphs.punctuation import build_punctuation as _shared, slant_punctuation
from grandmono.london.kit import Lancet
from grandmono.london.lowercase import gothic_s
from grandmono.metrics import StyleConfig
from grandmono.nodes import Bar, backwards, contour, mirrored, ribbon, turned


def _gothic_comma(g: GlyphCanvas, p: Lancet, x: float, y: float, k: float = 1.0) -> None:
    """Crisp diamond head running into a tapered gothic quill tail."""
    rx = p.pick(63.0, 73.0) * k
    ry = rx * 1.18
    tip = (x - rx * 1.12, y - ry - p.pick(122.0, 130.0) * k)
    t = p.h * 0.80 * k
    g.polygon([
        (x, y + ry), (x + rx, y), (x + rx * 0.62, y - ry * 0.72), tip,
        (tip[0] - t * 0.50, tip[1] + t * 0.78), (x - rx * 0.16, y - ry * 0.84), (x - rx, y),
    ])


def build_punctuation(s: StyleConfig) -> dict[str, GlyphCanvas]:
    G = _shared(s)
    p = Lancet(s)
    v, h, c, W, om, cap, pick, ov = p.v, p.h, p.c, p.W, s.op_mid, p.cap, p.pick, p.ov
    L, R = s.left, s.right
    lean = 1.06 if s.is_italic else 1.0
    rx, ry = p.stud
    y0, y1 = ry, pick(446.0, 442.0)

    dots: list[tuple[str, float, float]] = []

    def new(name: str) -> GlyphCanvas:
        G[name] = p.canvas()
        return G[name]

    # ---- diamond dots & commas ------------------------------------------
    new("period")
    new("colon")
    dots += [("period", c, y0), ("colon", c, y0), ("colon", c, y1)]
    _gothic_comma(new("comma"), p, c + 10, y0)
    g = new("semicolon")
    _gothic_comma(g, p, c + 10, y0)
    dots.append(("semicolon", c + 10, y1))

    # ! : tapered broad-nib gothic spear + diamond dot
    g = new("exclam")
    p.pillar(g, c - v * 0.48, c + v * 0.48, 224.0, cap, head_spur="left", foot_spur="flat")
    dots.append(("exclam", c, y0))

    # ? : pointed gothic arch hood + diamond dot
    g = new("question")
    xl_q, xr_q = pick(104.0, 92.0), W - pick(96.0, 84.0)
    yh = h * 1.12
    g.polygon([
        (xl_q, cap - 134), (c + 8, cap + ov), (xr_q, cap - 122), (xr_q, cap * 0.56),
        (c + v * 0.44, 344), (c + v * 0.44, 218), (c - v * 0.44, 218), (c - v * 0.44, 370),
        (xr_q - v, cap * 0.56 + 18), (xr_q - v, cap - 122 - yh * 0.30),
        (c + 4, cap + ov - yh), (xl_q + yh * 0.55, cap - 134 - yh * 0.78),
    ])
    dots.append(("question", c, y0))

    # ---- quotes : crisp tapered gothic wedges ---------------------------
    q, top, low = pick(42.0, 52.0), cap + 54.0, cap - 178.0
    G["quotedbl"], G["quotesingle"] = p.canvas(), p.canvas()
    bar_nodes = [(c - q, top - 16), (c + q * 0.1, top + 6), (c + q, top - 16), (c + q * 0.48, low), (c - q * 0.48, low)]
    pair(G["quotedbl"], bar_nodes, pick(174.0, 186.0))
    contour(G["quotesingle"], bar_nodes)

    # ---- star, grave, angles, caret, tilde ------------------------------
    g = new("asterisk")
    cy, a, w0, w1 = cap - 164.0, pick(172.0, 180.0), pick(22.0, 28.0), pick(38.0, 46.0)
    for k in range(6):
        t = math.radians(90 + 60 * k)
        d, n = (math.cos(t), math.sin(t)), (-math.sin(t), math.cos(t))
        at = lambda along, across: (c + d[0] * along + n[0] * across, cy + d[1] * along + n[1] * across)  # noqa: E731
        g.polygon([at(-14, w0), at(a * 0.72, w1), at(a, 0), at(a * 0.72, -w1), at(-14, -w0)])

    m = Marks(p, v * pick(0.98, 0.90), h, None, 0.0)
    contour(new("grave"), mirrored(m.acute_nodes(c, cap - 118.0, 172.0), c - 6))
    t = h * pick(1.02, 0.98)
    for name, tip, back in (("less", L + 84, R - 26), ("greater", R - 84, L + 26)):
        chevron(new(name), (tip, om), (back, om + 206), (back, om - 206), t, upright=True)
    chevron(new("asciicircum"), (c, cap - 14), (L + 40, cap - 236), (R - 40, cap - 236), t, upright=False)
    wave(new("asciitilde"), c, om, c - pick(56.0, 50.0), 106.0, 42.0 + h * 0.47, 66.0, h * 0.94, pick(44.0, 50.0), pick(16.0, 18.0), 69.0)

    # ---- # / \ | --------------------------------------------------------
    g, a, b = new("numbersign"), v * pick(0.62, 0.56), h * pick(0.92, 0.84)
    for dx in (-1, 1):
        g.diag_bar(c + dx * 90 - 34, 0, c + dx * 90 + 34, cap, a)
    for y in (cap * 0.655, cap * 0.335):
        g.rect(L - 12, y - b / 2, R + 12, y + b / 2)
    t = v * pick(0.70, 0.62)
    new("slash").diag_bar(L + 40, -112, R - 40, 800, t)
    new("backslash").diag_bar(L + 40, 800, R - 40, -112, t)
    new("bar").rect(c - t * 0.46, -172, c + t * 0.46, 812)

    # ---- brackets -------------------------------------------------------
    hi, lo, mid = 796.0, -152.0, 322.0
    x, w, a = c - pick(66.0, 72.0), v * pick(0.74, 0.66), h * pick(0.92, 0.86)
    k = pick(26.0, 22.0)
    shape = [
        (x, hi), (R - 34, hi), (R - 34, hi - a), (x + w + k, hi - a), (x + w, hi - a - k),
        (x + w, lo + a + k), (x + w + k, lo + a), (R - 34, lo + a), (R - 34, lo), (x, lo),
    ]
    contour(new("bracketleft"), shape)
    contour(new("bracketright"), backwards(turned(shape, c, mid)))

    G["parenleft"], G["parenright"] = crescents(p, c - pick(90.0, 94.0), c + pick(74.0, 70.0), lo, hi, v * pick(0.84, 0.76), pick(48.0, 56.0))

    x, t, beak = c + pick(4.0, 2.0), v * pick(0.80, 0.72), c - pick(190.0, 196.0)
    for name, side in (("braceleft", 1), ("braceright", -1)):
        g = new(name)
        for up in (1, -1):
            path = [
                (c + 158, mid + up * (hi - mid - h * 0.40), 180, h * 0.80), (x, mid + up * 330, -90 * up, t),
                (x, mid + up * 150, -90 * up, t), (beak, mid, 180 + 8 * up, pick(40.0, 48.0)),
            ]
            if side < 0:
                path = [(2 * c - n[0], n[1], 180 - n[2], n[3]) for n in path]
            ribbon(g, path, start=90, end=90)

    # ---- $ % & @ --------------------------------------------------------
    g = gothic_s(p, pick(68.0, 56.0), W - pick(68.0, 56.0), 42.0, cap - 42.0, v * pick(0.96, 0.90), h * 0.96)
    q = v * 0.30
    g.rect(c - q, cap - 86, c + q, cap + 68)
    g.rect(c - q, -68, c + q, 86)
    G["dollar"] = g

    g = new("percent")
    rx_p, H_p, xp = pick(116.0, 122.0), pick(304.0, 308.0), pick(34.0, 26.0)
    g.diag_bar(xp + 78, 0, W - xp - 78, cap, pick(48.0, 54.0))
    for x0, y in ((xp, cap + ov - H_p), (W - xp - 2 * rx_p, -ov)):
        p.lancet_ring(g, x0, x0 + 2 * rx_p, y, y + H_p, v * pick(0.68, 0.60) * lean, h * pick(0.76, 0.72) * lean, roof=74.0)

    G["ampersand"] = _ampersand(p)

    # @ : faceted gothic outer lancet wrap + inner gothic lancet a
    g = new("at")
    t_at = h * pick(0.78, 0.70) * lean
    a_at = v * pick(0.62, 0.54) * lean
    x0, x1, lo_a, hi_a, xa = pick(34.0, 26.0), W - pick(34.0, 26.0), -116.0, 704.0, pick(408.0, 412.0)
    r_at = 148.0
    # Outer architectural wrap (clean open gothic ring!)
    g.polygon([
        (pick(470.0, 474.0), lo_a + 36), (c + 12, lo_a), (x0, lo_a + r_at), (x0, hi_a - r_at),
        (c, hi_a), (x1, hi_a - r_at), (x1, 180), (xa + a_at * 0.5, 118), (xa - a_at * 0.5, 190),
        (xa - a_at * 0.5, 492), (xa + a_at * 0.5, 492), (xa + a_at * 0.5, 224),
        (x1 - a_at, 206), (x1 - a_at, hi_a - r_at - 10), (c, hi_a - t_at),
        (x0 + a_at, hi_a - r_at - 10), (x0 + a_at, lo_a + r_at + 10), (c + 12, lo_a + t_at),
        (pick(470.0, 474.0) - t_at * 0.4, lo_a + 36 + t_at * 0.9),
    ])
    p.lancet_ring(g, pick(138.0, 130.0), xa + a_at * 0.5, 140, 488, a_at * 1.06, t_at, roof=74.0)

    k_sl = 0.0
    if s.is_italic:
        slant_punctuation(G, s)
        k_sl = math.tan(math.radians(-s.italic_angle * 0.90))
    for name, x, y in dots:
        p.diamond(G[name], x + (y - p.xh / 2) * k_sl, y, rx, ry)
    return G


def germandbls(s: StyleConfig) -> GlyphCanvas:
    """Oxford Gothic sharp s: tall Westminster pillar arching over twin pointed half-lancets."""
    p = Lancet(s)
    g, v, h, pick, ov = p.canvas(), p.v, p.h, p.pick, p.ov
    xl = p.S - 6
    top, waist, low = p.asc + 4, 444.0, -ov
    xu, xr = p.W - pick(88.0, 74.0), p.W - pick(46.0, 36.0)
    yh = h * 1.12
    p.pillar(g, xl, xl + v, 0.0, top - 116, head_spur="flat", foot_spur="left")
    # Arch top hood + upper lancet bowl + lower lancet bowl in one clean gothic silhouette!
    g.polygon([
        (xl, top - 144), (xl, top - 108), (p.c + 8, top), (xu, top - 106), (xu, waist + 74),
        (xu - 68, waist + 4), (xr, waist - 78), (xr, 108), (p.c + 64, low), (xl + v + 44, 62),
        (xl + v + 44 + yh * 0.45, 62 + yh * 0.80), (p.c + 60, low + yh),
        (xr - v, 108 + yh * 0.30), (xr - v, waist - 78 - yh * 0.25),
        (p.c - 10, waist - h * 0.48), (p.c - 10, waist + h * 0.48),
        (xu - v, waist + 74 + yh * 0.20), (xu - v, top - 106 - yh * 0.30),
        (p.c + 4, top - yh), (xl + v, top - 108 - yh * 0.36), (xl + v, top - 144),
    ])
    g.shear(s.italic_angle, pivot_y=p.xh / 2)
    return g


def pi(s: StyleConfig) -> GlyphCanvas:
    """Oxford Gothic pi: diamond-spurred top bar + twin broad-nib legs."""
    p = Lancet(s)
    g, v, h, pick, xh, bar = p.canvas(), p.v * p.pick(0.90, 0.82), p.h, p.pick, p.xh, p.bar
    x0, x1 = pick(44.0, 34.0), p.W - pick(44.0, 34.0)
    a_x, b_x = pick(148.0, 134.0), pick(352.0, 336.0)
    p.arm(g, x0, x1, xh, -1, left=(22.0, 46.0, 28.0, 48.0))
    p.pillar(g, a_x, a_x + v, 0.0, xh - bar * 0.3, head_spur="flat", foot_spur="left")
    p.pillar(g, b_x, b_x + v, 0.0, xh - bar * 0.3, head_spur="flat", foot_spur="right")
    g.shear(s.italic_angle, pivot_y=xh / 2)
    return g


def london_marks(p: Lancet) -> Marks:
    return Marks(p, p.v * p.pick(0.86, 0.80), p.h * p.pick(0.98, 0.94), p.pen_dot, p.pick(52.0, 60.0), _gothic_comma)


def dress(p: Lancet, glyphs: dict[str, GlyphCanvas], ext: dict[str, GlyphCanvas]) -> None:
    """Apply CEILING-safe gothic diamond Marks and redraw London's shared punctuation symbols."""
    pick, c = p.pick, p.c
    london_marks(p).put_on(glyphs, ext)
    k, lean = pick(0.92, 0.88), p.s.italic_angle * 0.9

    # Curly quotes with gothic diamond head & tapered quill tail
    for name, flip in (("quoteright", False), ("quoteleft", True)):
        g = p.canvas()
        _gothic_comma(g, p, c + 10, p.cap - 10, k)
        if flip:
            g.scale(-1.0, -1.0, c + 8, p.cap - pick(76.0, 80.0))
        ext[name] = g

        gd = p.canvas()
        dx = pick(84.0, 92.0)
        for sx in (-dx, dx):
            _gothic_comma(gd, p, c + 10 + sx, p.cap - 10, k * 0.94)
        if flip:
            gd.scale(-1.0, -1.0, c + 8, p.cap - pick(76.0, 80.0))
        ext[name.replace("quote", "quotedbl")] = gd

    if p.s.is_italic:
        for name in ("quoteright", "quoteleft", "quotedblright", "quotedblleft"):
            ext[name].shear(lean, pivot_y=p.xh / 2)

    # Ellipsis: three crisp gothic diamonds
    g = p.canvas()
    rx_e, ry_e = pick(54.0, 62.0), pick(65.0, 75.0)
    for dx in (-188, 0, 188):
        p.diamond(g, c + dx, ry_e, rx_e, ry_e)
    ext["ellipsis"] = g

    ext["infinity"] = infinity(p, p.v * pick(0.70, 0.62), p.h * pick(0.86, 0.80))
    ext["section"] = section(p, p.v * pick(0.80, 0.72), p.h * pick(0.94, 0.90), lambda outer, inner: [outer, inner])
    ext["approxequal"] = approx(p, glyphs["asciitilde"], pick(196.0, 206.0))
    if p.s.is_italic:
        for name in ("infinity", "section"):
            ext[name].shear(lean, pivot_y=p.s.op_mid)


def _ampersand(p: Lancet) -> GlyphCanvas:
    """Faceted Oxford Gothic ampersand: pointed upper loop, bold diagonal, angular lower bowl that rises into the arm."""
    g, v, h, pick, W, cap, ov = p.canvas(), p.v, p.h, p.pick, p.W, p.cap, p.ov
    yh = h * 1.06
    xl, xr = pick(44.0, 34.0), W - pick(54.0, 44.0)
    ul, ur, u0, roof_u = pick(116.0, 104.0), pick(408.0, 420.0), cap * 0.48, 96.0
    p.lancet_ring(g, ul, ur, u0, cap + ov, v * 0.84, h * 0.94, roof=roof_u)

    # The left flank of the loop turns into the diagonal, which runs down to the bottom-right foot.
    foot = (xr - 34, 0.0)
    w, y1 = v * 1.06, u0 + roof_u
    d = Bar(ul, ul + w, (foot[0] - w / 2 - ul) / (foot[1] - y1), y1)
    y = u0 + roof_u * 0.30
    g.polygon([(ul, y1), (ul + v * 0.60, y1), (d.right(y), y), (d.right(0.0), 0.0), (d.left(0.0), 0.0)])

    # The bowl: a lancet whose right side is the arm; it ends in a diamond cut.
    low, high, roof, cx = -ov, cap * 0.56, 108.0, (xl + pick(448.0, 458.0)) / 2
    t, inner = h * 0.98 * 1.15, xl + v * 0.92
    roof_i = roof - t * 0.44
    end, start = (xr - 12, cap * 0.50), (pick(350.0, 344.0) if p.s.is_italic else pick(336.0, 338.0), -ov + yh)
    arm = Bar.from_ends(end, start, h * 1.16)
    rise, rise_i = roof / (cx - 16 - xl), roof_i / (cx - 10 - inner)
    low_out = (arm.right(0.0) - (cx + 16)) / (1.0 - arm.slope * rise)  # where the floor of the bowl meets the arm: how far right
    low_in = (arm.left(low + t) - (cx + 10)) / (1.0 - arm.slope * rise_i)
    g.polygon([
        (cx - 16, high), (xl, high - roof), (xl, low + roof), (cx - 16, low), (cx + 16, low),
        (arm.right(low + low_out * rise), low + low_out * rise), (arm.right(end[1]), end[1]), (end[0] + 4, end[1] + 40), (arm.left(end[1]), end[1]),
        (arm.left(low + t + low_in * rise_i), low + t + low_in * rise_i), (cx + 10, low + t), (cx - 10, low + t),
        (inner, low + t + roof_i), (inner, high - t - roof_i), (cx - 16, high - t),
    ])
    return g
