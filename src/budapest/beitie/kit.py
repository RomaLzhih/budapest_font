"""Drawing kit of the Beitie upright.

Vocabulary of the design:
  wedge   - a serif cut as one flat facet: flat outer edge, sloping inner edge, thin tip
  blade   - the same shape stretched into a long arm (i, l, 1, I, r, f ...)
  cut     - any stroke end can be sliced by a straight line, like a chisel stop
  lozenge - every dot is a diamond

Cuts are exact: a curve that crosses the cutting line is split there and stays
a curve, so a cut never leaves a run of short straight facets in the outline.
"""

from __future__ import annotations

import math
from typing import Callable, Sequence

from budapest.drawing import Contour, GlyphCanvas, Point, _contour_signed_area, arc_to_cubics
from budapest.metrics import StyleConfig

Plane = tuple[float, float, float]  # (a, b, c): the half-plane a*x + b*y <= c

# ----------------------------------------------------------------------
# half-planes
# ----------------------------------------------------------------------


def LEFT(x: float) -> Plane:
    return (1.0, 0.0, x)


def RIGHT(x: float) -> Plane:
    return (-1.0, 0.0, -x)


def BELOW(y: float) -> Plane:
    return (0.0, 1.0, y)


def ABOVE(y: float) -> Plane:
    return (0.0, -1.0, -y)


def SIDE(p: Point, q: Point) -> Plane:
    """Keep what lies to the LEFT of the directed line p -> q."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    return (dy, -dx, dy * p[0] - dx * p[1])


# ----------------------------------------------------------------------
# exact clipping
# ----------------------------------------------------------------------

_HUG = 1.5  # units: about twice the curve-fitting tolerance of the stroke generator
_ON_LINE = 1e-7  # a point this close to the cutting line counts as on it, and on it means kept
_SAMPLES = 32  # a cubic is tested at this many steps for crossings


def _lerp(p: Point, q: Point, t: float) -> Point:
    return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)


def _split_cubic(pts: Sequence[Point], t: float) -> tuple[tuple[Point, ...], tuple[Point, ...]]:
    """de Casteljau: the two halves of a cubic at parameter t."""
    p0, p1, p2, p3 = pts
    a, b, c = _lerp(p0, p1, t), _lerp(p1, p2, t), _lerp(p2, p3, t)
    d, e = _lerp(a, b, t), _lerp(b, c, t)
    m = _lerp(d, e, t)
    return (p0, a, d, m), (m, e, c, p3)


def _sub_piece(pts: Sequence[Point], t0: float, t1: float) -> tuple[Point, ...]:
    """The part of a line (2 points) or cubic (4 points) between parameters t0 and t1."""
    if len(pts) == 2:
        return (_lerp(pts[0], pts[1], t0), _lerp(pts[0], pts[1], t1))
    piece: Sequence[Point] = pts
    if t1 < 1.0:
        piece = _split_cubic(piece, t1)[0]
    if t0 > 0.0:
        piece = _split_cubic(piece, t0 / t1)[1]
    return tuple(piece)


def _point_at(pts: Sequence[Point], t: float) -> Point:
    if len(pts) == 2:
        return _lerp(pts[0], pts[1], t)
    return _split_cubic(pts, t)[0][3]


def _segments(contour: Contour) -> list[tuple[Point, ...]]:
    """A closed M/L/C/Z contour as a list of lines (2 points) and cubics (4 points)."""
    segs: list[tuple[Point, ...]] = []
    start = cur = (0.0, 0.0)
    for cmd in contour:
        op = cmd[0]
        if op == "M":
            start = cur = cmd[1]
        elif op == "L":
            if math.dist(cur, cmd[1]) > 1e-9:
                segs.append((cur, cmd[1]))
            cur = cmd[1]
        elif op == "C":
            segs.append((cur, cmd[1], cmd[2], cmd[3]))
            cur = cmd[3]
        elif op == "Z":
            if math.dist(cur, start) > 1e-9:
                segs.append((cur, start))
            cur = start
    return segs


def clip_contour(
    contour: Contour, a: float, b: float, c: float, near: tuple[Point, float] | None = None
) -> Contour | None:
    """Clip a closed contour to the half-plane a*x + b*y <= c, exactly.

    Curves are split where they cross the line and stay curves; every stretch
    that falls outside is replaced by one straight line along the cut. Returns
    None if nothing is left, and the input object itself if nothing is cut.

    With near=(centre, radius) the cut is local: only what lies outside the
    half-plane AND within `radius` of `centre` is removed (used to trim a
    stroke end without touching the far parts of the same stroke).
    """
    scale = a * a + b * b

    def side(pt: Point) -> float:
        return a * pt[0] + b * pt[1] - c

    def outside(pt: Point) -> bool:
        if side(pt) <= _ON_LINE:
            return False
        return near is None or math.dist(pt, near[0]) < near[1]

    def on_line(pt: Point) -> Point:
        f = side(pt)
        if abs(f) > 1e-3:  # a split on the rim of the local disc, not on the cutting line
            return pt
        f /= scale
        return (pt[0] - f * a, pt[1] - f * b)

    pieces: list[tuple[bool, tuple[Point, ...]]] = []
    for seg in _segments(contour):
        if len(seg) == 2 and near is None:
            f0, f1 = side(seg[0]), side(seg[1])
            crossings = [f0 / (f0 - f1)] if (f0 > _ON_LINE) != (f1 > _ON_LINE) else []
        else:
            crossings = []
            prev_t, prev_out = 0.0, outside(seg[0])
            for i in range(1, _SAMPLES + 1):
                t = i / _SAMPLES
                now_out = outside(_point_at(seg, t))
                if now_out != prev_out:
                    lo, hi = prev_t, t
                    while hi - lo > 1e-9:
                        mid = (lo + hi) * 0.5
                        if outside(_point_at(seg, mid)) == prev_out:
                            lo = mid
                        else:
                            hi = mid
                    crossings.append((lo + hi) * 0.5)
                prev_t, prev_out = t, now_out
        stops = [0.0] + [t for t in crossings if 1e-7 < t < 1.0 - 1e-7] + [1.0]
        for t0, t1 in zip(stops, stops[1:]):
            piece = _sub_piece(seg, t0, t1)
            if t0 > 0.0:  # put the split points exactly on the cutting line
                piece = (on_line(piece[0]),) + piece[1:]
            if t1 < 1.0:
                piece = piece[:-1] + (on_line(piece[-1]),)
            pieces.append((outside(_point_at(seg, (t0 + t1) * 0.5)), piece))

    if not any(out for out, _ in pieces):
        return contour
    if all(out for out, _ in pieces):
        return None

    # A kept stretch shorter than 2 units between two removed ones is the tail of what was removed.
    count = len(pieces)
    i = 0
    while i < count:
        if pieces[i][0] or not pieces[i - 1][0]:
            i += 1
            continue
        j = i
        length = 0.0
        while j < i + count and not pieces[j % count][0]:
            length += math.dist(pieces[j % count][1][0], pieces[j % count][1][-1])
            j += 1
        if length < 2.0 and j < i + count:
            for k in range(i, j):
                pieces[k % count] = (True, pieces[k % count][1])
        i = j
    if all(out for out, _ in pieces):
        return None

    # Start at a kept piece that follows a removed one, so every removed stretch lies between two kept runs.
    first = next(i for i, (out, _) in enumerate(pieces) if not out and pieces[i - 1][0])
    result: Contour = []
    last: Point | None = None
    for out, piece in pieces[first:] + pieces[:first]:
        if out:
            continue
        if last is None:
            result.append(("M", piece[0]))
        elif math.dist(last, piece[0]) > 1e-7:
            result.append(("L", piece[0]))  # the cut itself
        # A curve that runs along the cut is the cut: keep it straight. A local trim also takes the
        # last few units of a stroke side that hug the end face (within the curve-fitting tolerance).
        hug = 0.5 if near is None or math.dist(piece[0], piece[-1]) > 8.0 else _HUG
        if len(piece) == 4 and all(abs(side(pt)) < hug * math.sqrt(scale) for pt in piece):
            piece = (piece[0], piece[3])
        result.append(("L", piece[1]) if len(piece) == 2 else ("C", piece[1], piece[2], piece[3]))
        last = piece[-1]
    result.append(("Z",))
    result = _drop_backtracks(result)
    if abs(_contour_signed_area(result)) < 1e-4:
        return None
    return result


def _drop_backtracks(contour: Contour) -> Contour:
    """Remove a corner where two straight segments double back along the same line.

    A cut that ends on an existing straight edge (a stroke's flat end) leaves
    such a corner: out along the line and straight back. It has no area, only
    an extra point.
    """
    changed = True
    while changed and len(contour) > 4:
        changed = False
        pts = [cmd[-1] for cmd in contour[:-1]]  # end point of every command; the last command is "Z"
        n = len(pts)
        for i in range(n):
            # the corner at pts[i] is between two straight segments if command i and command i+1 are lines
            # (command 0 is the "M": the segment arriving there is the implicit closing line)
            nxt = (i + 1) % n
            arrives_straight = contour[i][0] == "L" or i == 0
            leaves_straight = contour[nxt][0] == "L" or nxt == 0
            if not (arrives_straight and leaves_straight):
                continue
            a_, b_, c_ = pts[i - 1], pts[i], pts[nxt]
            ux, uy = b_[0] - a_[0], b_[1] - a_[1]
            vx, vy = c_[0] - b_[0], c_[1] - b_[1]
            lu, lv = math.hypot(ux, uy), math.hypot(vx, vy)
            if lu < 1e-9 or lv < 1e-9:
                continue
            # doubling back: the far end of the shorter leg lies on the longer leg (within 0.01 units)
            if abs(ux * vy - uy * vx) <= 0.01 * max(lu, lv) and ux * vx + uy * vy < 0:
                if i == 0:  # the start point itself is the spike: start at the next point instead
                    contour = [("M", pts[1])] + contour[2:]
                else:
                    contour = contour[:i] + contour[i + 1:]
                changed = True
                break
    return contour


def _emit(g: GlyphCanvas, tmp: GlyphCanvas, cuts: Sequence[Plane]) -> None:
    """Move tmp's contours into g, clipped by every cut. A hole stays a hole."""
    for contour in tmp.contours:
        clipped: Contour | None = contour
        for plane in cuts:
            clipped = clip_contour(clipped, *plane)
            if clipped is None:
                break
        if clipped is not None:
            g.contours.append(clipped)


# ----------------------------------------------------------------------
# strokes that can be cut
# ----------------------------------------------------------------------


def _flared(x: float, flare: float) -> float:
    """Scale the part of a taper factor that widens the stroke (x > 1); a narrowing taper is kept."""
    return 1.0 + (x - 1.0) * flare if x > 1.0 else x


def _trim_flat_ends(tmp: GlyphCanvas, segs, sv, sh, ts, te, caps) -> None:
    """Cut off whatever sticks out past a flat (butt) stroke end, close to that end.

    Where the path bends tightly right at its end, the inner side of the stroke
    outline overshoots the end face and leaves a small spur at its corner (most
    visible in the bold). The end face is a straight line through the path's end
    point, square to its direction; everything behind it, within reach of the
    end point, goes.
    """
    ends = []
    p0, p1, p2, p3 = segs[0]
    lead = p1 if math.dist(p0, p1) > 1e-6 else p2
    ends.append((p0, (lead[0] - p0[0], lead[1] - p0[1]), ts, caps[0]))
    q0, q1, q2, q3 = segs[-1]
    tail = q2 if math.dist(q2, q3) > 1e-6 else q1
    ends.append((q3, (tail[0] - q3[0], tail[1] - q3[1]), te, caps[1]))
    for tip, inward, taper, cap in ends:
        length = math.hypot(*inward)
        if cap != "butt" or length < 1e-6:
            continue
        nx, ny = -inward[0] / length, -inward[1] / length  # points out of the stroke, past its end
        plane = (nx, ny, nx * tip[0] + ny * tip[1])
        reach = max(sv, sh) * max(taper, 1.0) * 0.5 * 1.6 + 6.0
        kept = []
        for contour in tmp.contours:
            clipped = clip_contour(contour, *plane, near=(tip, reach))
            if clipped is not None:
                kept.append(clipped)
        tmp.contours = kept


def stroke(g, segs, sv, sh, cuts=(), ts=1.0, te=1.0, span=0.22, caps=("butt", "butt"), flare=1.0) -> None:
    """Stroke a chain of cubics (see GlyphCanvas.stroke_cubic_chain), then apply the cuts."""
    ts, te = _flared(ts, flare), _flared(te, flare)
    tmp = GlyphCanvas(g.width)
    tmp.stroke_cubic_chain(segs, sv, sh, start_cap=caps[0], end_cap=caps[1],
                           samples_per_seg=32, taper_start=ts, taper_end=te, taper_span=span, fit_tol=0.45)
    _trim_flat_ends(tmp, segs, sv, sh, ts, te, caps)
    _emit(g, tmp, cuts)


def arc(g, cx, cy, rx, ry, a0, a1, sv, sh, cuts=(), ts=1.0, te=1.0, span=0.16, flare=1.0) -> None:
    """Stroke an elliptical arc from angle a0 to a1 (degrees), then apply the cuts."""
    ts, te = _flared(ts, flare), _flared(te, flare)
    tmp = GlyphCanvas(g.width)
    if ts == 1.0 and te == 1.0:
        tmp.stroke_arc(cx, cy, rx, ry, a0, a1, sv, sh)
    else:
        segs = arc_to_cubics(cx, cy, rx, ry, a0, a1)
        tmp.stroke_cubic_chain(segs, sv, sh, samples_per_seg=32,
                               taper_start=ts, taper_end=te, taper_span=span, fit_tol=0.45)
        _trim_flat_ends(tmp, segs, sv, sh, ts, te, ("butt", "butt"))
    _emit(g, tmp, cuts)


def shape(g, maker: Callable[[GlyphCanvas], None], cuts=()) -> None:
    """Draw with `maker` on a scratch canvas, then apply the cuts."""
    tmp = GlyphCanvas(g.width)
    maker(tmp)
    _emit(g, tmp, cuts)


def ctrl_for(y0: float, y3: float, target: float, mode: str) -> float:
    """y shared by both inner control points so the cubic's max/min equals target."""
    def ext(yc):
        vals = []
        for i in range(81):
            t = i / 80.0
            u = 1.0 - t
            vals.append(u * u * u * y0 + 3.0 * u * t * yc + t * t * t * y3)
        return max(vals) if mode == "max" else min(vals)

    lo, hi = -4000.0, 4000.0
    for _ in range(60):
        mid = (lo + hi) * 0.5
        if ext(mid) < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) * 0.5


# ----------------------------------------------------------------------
# serif vocabulary
# ----------------------------------------------------------------------


def wedge(g, xl, xr, y, eL, eR, H, T, d=1, il=None, ir=None) -> None:
    """Wedge serif on a stem [xl, xr]; flat edge on y; d=+1 rises (foot), d=-1 hangs (head).

    il / ir: x of the stem's left / right edge at the height where the wedge dies into it
    (only needed for diagonal strokes, where the edges have moved sideways by then).
    """
    il = xl if il is None else il
    ir = xr if ir is None else ir
    pts = [(xl - eL, y), (xr + eR, y)]
    if eR > 0:
        pts.append((xr + eR, y + d * T))
    pts.append((ir, y + d * H))
    pts.append((il, y + d * H))
    if eL > 0:
        pts.append((xl - eL, y + d * T))
    g.polygon(pts)


def lerp_x(p0, p1, y):
    """x of the straight line p0 -> p1 at height y."""
    t = (y - p0[1]) / (p1[1] - p0[1])
    return p0[0] + (p1[0] - p0[0]) * t


def meet(a0, a1, b0, b1):
    """Intersection point of the infinite lines a0-a1 and b0-b1."""
    rx, ry = a1[0] - a0[0], a1[1] - a0[1]
    sx, sy = b1[0] - b0[0], b1[1] - b0[1]
    den = rx * sy - ry * sx
    t = ((b0[0] - a0[0]) * sy - (b0[1] - a0[1]) * sx) / den
    return (a0[0] + rx * t, a0[1] + ry * t)


class Bar:
    """A straight diagonal stroke with horizontal cuts at both ends (centre points + horizontal width)."""

    def __init__(self, top, bot, w_top, w_bot=None):
        self.top, self.bot = top, bot
        self.wt = w_top
        self.wb = w_top if w_bot is None else w_bot
        self.L0 = (top[0] - self.wt * 0.5, top[1])
        self.R0 = (top[0] + self.wt * 0.5, top[1])
        self.L1 = (bot[0] - self.wb * 0.5, bot[1])
        self.R1 = (bot[0] + self.wb * 0.5, bot[1])

    def draw(self, g):
        g.polygon([self.L0, self.R0, self.R1, self.L1])

    def xl(self, y):
        return lerp_x(self.L0, self.L1, y)

    def xr(self, y):
        return lerp_x(self.R0, self.R1, y)

    def xc(self, y):
        return lerp_x(self.top, self.bot, y)

    def head(self, g, eL, eR, H, T):
        y = self.top[1]
        wedge(g, self.L0[0], self.R0[0], y, eL, eR, H, T, d=-1, il=self.xl(y - H), ir=self.xr(y - H))

    def foot(self, g, eL, eR, H, T):
        y = self.bot[1]
        wedge(g, self.L1[0], self.R1[0], y, eL, eR, H, T, d=1, il=self.xl(y + H), ir=self.xr(y + H))


def beak(g, x_tip, y_edge, bar_h, dirx, diry, width, drop) -> None:
    """Triangular flare at the end of a horizontal arm (E, F, L, T, Z, z, 2, 5, 7)."""
    g.polygon([
        (x_tip, y_edge),
        (x_tip + dirx * width, y_edge + diry * bar_h),
        (x_tip, y_edge + diry * drop),
    ])


def chevron(g, tip, end_a, end_b, t, cut_axis) -> None:
    """Sharp-mitred chevron: arms run from `tip` to end_a / end_b, thickness t.

    `tip` is the centre-line corner, so the outline's point lies beyond it: a
    true mitre, used for the redrawn < > ^. (GlyphCanvas.strokes with the mitre
    joint is a different tool: it keeps a shared symbol inside its old bounds.)

    cut_axis = 'x' cuts the free ends vertically, 'y' horizontally.
    """
    def edges(p, q):
        dx, dy = q[0] - p[0], q[1] - p[1]
        ln = math.hypot(dx, dy)
        nx, ny = -dy / ln * t * 0.5, dx / ln * t * 0.5
        return ((p[0] + nx, p[1] + ny), (q[0] + nx, q[1] + ny)), ((p[0] - nx, p[1] - ny), (q[0] - nx, q[1] - ny))

    a_l, a_r = edges(tip, end_a)
    b_l, b_r = edges(tip, end_b)

    # which side is outer depends on orientation; work it out from distance to the other arm's end
    def far(e, other):
        return math.hypot(e[0][0] - other[0], e[0][1] - other[1])

    a_out, a_in = (a_l, a_r) if far(a_l, end_b) > far(a_r, end_b) else (a_r, a_l)
    b_out, b_in = (b_l, b_r) if far(b_l, end_a) > far(b_r, end_a) else (b_r, b_l)
    outer_tip = meet(a_out[0], a_out[1], b_out[0], b_out[1])
    inner_tip = meet(a_in[0], a_in[1], b_in[0], b_in[1])

    def cut(edge, end):
        if cut_axis == "x":
            return meet(edge[0], edge[1], (end[0], 0.0), (end[0], 1.0))
        return meet(edge[0], edge[1], (0.0, end[1]), (1.0, end[1]))

    g.polygon([outer_tip, cut(a_out, end_a), cut(a_in, end_a), inner_tip, cut(b_in, end_b), cut(b_out, end_b)])


# ----------------------------------------------------------------------
# proportions
# ----------------------------------------------------------------------


class Proportions:
    """Derived proportions of one upright style: envelopes, serif sizes, dot size."""

    def __init__(self, s: StyleConfig):
        b = s.is_bold
        self.s = s
        self.W = s.advance
        self.cx = s.cx
        self.v = s.v_stem
        self.h = s.h_stem
        self.hv = self.v * 0.5
        self.xh = float(s.x_height)
        self.cap = float(s.cap_height)
        self.asc = float(s.asc_height)
        self.desc = float(s.desc_depth)
        self.ov = float(s.overshoot)
        self.k = s.superellipse_k
        # lowercase envelope: stems / rounds
        self.SL = 98.0 if not b else 80.0
        self.SR = self.W - self.SL
        self.OL = 76.0 if not b else 60.0
        self.OR = self.W - self.OL
        # uppercase envelope
        self.CL = 82.0 if not b else 66.0
        self.CR = self.W - self.CL
        self.COL = 60.0 if not b else 46.0
        self.COR = self.W - self.COL
        # wedge serif: reach, height, thickness of the tip, reach of a head flag
        self.e = 56.0 if not b else 44.0
        self.H = 64.0 if not b else 74.0
        self.T = 16.0 if not b else 20.0
        self.fr = 58.0 if not b else 46.0
        # blade arms
        self.bt = self.v * 0.64
        self.bt2 = self.v * 0.38
        # thin horizontal bars
        self.hb = self.h * 0.98
        # lozenge dot: half width, half height
        self.dot = (66.0, 74.0) if not b else (80.0, 88.0)
        # how much of a swelling taper survives: the bold has no room for full flares
        self.flare = 0.45 if b else 1.0

    def stroke(self, g, segs, sv, sh, **kw) -> None:
        """kit.stroke with this style's flare."""
        stroke(g, segs, sv, sh, flare=self.flare, **kw)

    def arc(self, g, cx, cy, rx, ry, a0, a1, sv, sh, **kw) -> None:
        """kit.arc with this style's flare."""
        arc(g, cx, cy, rx, ry, a0, a1, sv, sh, flare=self.flare, **kw)
