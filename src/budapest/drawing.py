"""High-precision vector drawing & calligraphic stroke engine for Budapest Mono.

Generates ultra-smooth, HiDPI-ready cubic Bezier contours with:
- Exact analytical inner/outer elliptical arcs (minimal ~32pt curves, zero facets)
- Curvature-aware bowtie/cusp removal on tight inner stroke bends
- Philip Schneider least-squares cubic Bezier fitting (G1 smooth, minimal nodes)
- Float-precision export so TrueType compilation at 2048 UPM + Cu2Qu(max_err=0.5)
  achieves razor-sharp curves on 4K/5K/Retina displays
- Guaranteed TrueType winding order (CW outer fill, CCW inner hole)
"""

from __future__ import annotations

import math
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Iterator, Sequence

Point = tuple[float, float]
Cmd = tuple
Contour = list[Cmd]


# ---------------------------------------------------------------------------
# Pen style
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class PenStyle:
    """How the shared primitives finish a stroke.

    The glyph modules that both family members share (accents, symbols,
    ligatures) draw through these primitives, so switching the style lets the
    Beitie member re-cut their dots, stroke ends and corners without a second
    copy of that code. The default reproduces the original Budapest Mono.
    """

    dot: str = "oval"  # "oval" | "lozenge": what GlyphCanvas.dot_oval draws
    soft_cap: str = "soft"  # "soft" | "butt": what the cap style "soft" resolves to
    joint: str = "soft"  # "soft" | "mitre": how GlyphCanvas.strokes joins segments


SOFT = PenStyle()
CARVED = PenStyle(dot="lozenge", soft_cap="butt", joint="mitre")  # Beitie upright
CARVED_ITALIC = PenStyle(dot="lozenge")  # Beitie italic: written strokes, cut dots

_active_pen_style: PenStyle = SOFT


def current_pen_style() -> PenStyle:
    return _active_pen_style


@contextmanager
def pen_style(style: PenStyle) -> Iterator[None]:
    """Draw with `style` inside the block; the previous style comes back on exit."""
    global _active_pen_style
    previous = _active_pen_style
    _active_pen_style = style
    try:
        yield
    finally:
        _active_pen_style = previous


def _add(a: Point, b: Point) -> Point:
    return (a[0] + b[0], a[1] + b[1])


def _sub(a: Point, b: Point) -> Point:
    return (a[0] - b[0], a[1] - b[1])


def _mul(a: Point, s: float) -> Point:
    return (a[0] * s, a[1] * s)


def _dot(a: Point, b: Point) -> float:
    return a[0] * b[0] + a[1] * b[1]


def _len(a: Point) -> float:
    return math.hypot(a[0], a[1])


def _dist2(a: Point, b: Point) -> float:
    dx, dy = a[0] - b[0], a[1] - b[1]
    return dx * dx + dy * dy


def _norm(a: Point) -> Point:
    d = _len(a)
    if d < 1e-9:
        return (1.0, 0.0)
    return (a[0] / d, a[1] / d)


def _eval_cubic(p0: Point, p1: Point, p2: Point, p3: Point, t: float) -> Point:
    u = 1.0 - t
    u2 = u * u
    t2 = t * t
    return (
        u2 * u * p0[0] + 3 * u2 * t * p1[0] + 3 * u * t2 * p2[0] + t2 * t * p3[0],
        u2 * u * p0[1] + 3 * u2 * t * p1[1] + 3 * u * t2 * p2[1] + t2 * t * p3[1],
    )


def _eval_cubic_deriv(p0: Point, p1: Point, p2: Point, p3: Point, t: float) -> Point:
    u = 1.0 - t
    dx = 3 * u * u * (p1[0] - p0[0]) + 6 * u * t * (p2[0] - p1[0]) + 3 * t * t * (p3[0] - p2[0])
    dy = 3 * u * u * (p1[1] - p0[1]) + 6 * u * t * (p2[1] - p1[1]) + 3 * t * t * (p3[1] - p2[1])
    if math.hypot(dx, dy) < 1e-6:
        if t < 0.5:
            dx, dy = p2[0] - p0[0], p2[1] - p0[1]
            if math.hypot(dx, dy) < 1e-6:
                dx, dy = p3[0] - p0[0], p3[1] - p0[1]
        else:
            dx, dy = p3[0] - p1[0], p3[1] - p1[1]
            if math.hypot(dx, dy) < 1e-6:
                dx, dy = p3[0] - p0[0], p3[1] - p0[1]
    return (dx, dy)


def _contour_signed_area(contour: Contour) -> float:
    """Compute signed area of a closed contour in y-up coordinates.

    Positive => CCW (TrueType hole).
    Negative => CW  (TrueType filled outer contour).
    """
    pts: list[Point] = []
    cur: Point = (0.0, 0.0)
    start: Point = (0.0, 0.0)
    for cmd in contour:
        op = cmd[0]
        if op == "M":
            cur = cmd[1]
            start = cur
            pts.append(cur)
        elif op == "L":
            cur = cmd[1]
            pts.append(cur)
        elif op == "C":
            p1, p2, p3 = cmd[1], cmd[2], cmd[3]
            for i in range(1, 9):
                pts.append(_eval_cubic(cur, p1, p2, p3, i / 8.0))
            cur = p3
        elif op == "Z":
            if cur != start:
                pts.append(start)
    if len(pts) < 3:
        return 0.0
    area = 0.0
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        area += x0 * y1 - x1 * y0
    return 0.5 * area


def reverse_contour(contour: Contour) -> Contour:
    """Reverse the winding direction of a closed cubic contour."""
    segs: list[tuple] = []
    cur: Point = (0.0, 0.0)
    start: Point = (0.0, 0.0)
    for cmd in contour:
        op = cmd[0]
        if op == "M":
            cur = cmd[1]
            start = cur
        elif op == "L":
            if _len(_sub(cmd[1], cur)) > 1e-6:
                segs.append(("L", cur, cmd[1]))
            cur = cmd[1]
        elif op == "C":
            segs.append(("C", cur, cmd[1], cmd[2], cmd[3]))
            cur = cmd[3]
        elif op == "Z":
            if _len(_sub(start, cur)) > 1e-6:
                segs.append(("L", cur, start))
            cur = start
    if not segs:
        return contour
    rev: Contour = [("M", segs[-1][-1])]
    for seg in reversed(segs):
        if seg[0] == "L":
            rev.append(("L", seg[1]))
        elif seg[0] == "C":
            rev.append(("C", seg[3], seg[2], seg[1]))
    rev.append(("Z",))
    return rev


# ----------------------------------------------------------------------
# Curvature cusp / bowtie cleanup & Philip Schneider cubic Bezier fitter
# ----------------------------------------------------------------------

def _seg_intersect(a0: Point, a1: Point, b0: Point, b1: Point) -> Point | None:
    """Return intersection point of open segments (a0,a1) and (b0,b1), or None."""
    r = _sub(a1, a0)
    s = _sub(b1, b0)
    denom = r[0] * s[1] - r[1] * s[0]
    if abs(denom) < 1e-9:
        return None
    qp = _sub(b0, a0)
    t = (qp[0] * s[1] - qp[1] * s[0]) / denom
    u = (qp[0] * r[1] - qp[1] * r[0]) / denom
    if 0.0 < t < 1.0 and 0.0 < u < 1.0:
        return (a0[0] + t * r[0], a0[1] + t * r[1])
    return None


def _clean_offset_polyline(
    side_pts: list[Point],
    center_tans: list[Point],
) -> list[Point]:
    """Remove local self-intersections (bowties/cusps) on tight inner offset curves."""
    n = len(side_pts)
    if n < 4:
        return side_pts

    # 1. Remove local self-intersecting bowtie loops (check window of up to 16 segments)
    pts = list(side_pts)
    changed = True
    passes = 0
    while changed and passes < 6:
        changed = False
        passes += 1
        m = len(pts)
        i = 0
        while i < m - 3:
            found = False
            max_j = min(m - 1, i + 22)
            for j in range(max_j - 1, i + 1, -1):
                hit = _seg_intersect(pts[i], pts[i + 1], pts[j], pts[j + 1])
                if hit is not None:
                    # Splice out the self-intersecting inner loop [i+1 .. j]
                    pts = pts[: i + 1] + [hit] + pts[j + 1 :]
                    m = len(pts)
                    changed = True
                    found = True
                    break
            if not found:
                i += 1

    # 2. Remove tiny micro-reversals / near-duplicate points
    dedup: list[Point] = [pts[0]]
    for p in pts[1:]:
        if _dist2(p, dedup[-1]) > 0.25:
            dedup.append(p)
    if len(dedup) >= 2 and _dist2(dedup[-1], pts[-1]) > 1e-4:
        dedup[-1] = pts[-1]
    return dedup


def _chord_length_params(pts: Sequence[Point]) -> list[float]:
    u = [0.0]
    for i in range(1, len(pts)):
        u.append(u[-1] + _len(_sub(pts[i], pts[i - 1])))
    total = u[-1]
    if total < 1e-9:
        return [i / max(1, len(pts) - 1) for i in range(len(pts))]
    return [v / total for v in u]


def _generate_cubic(
    pts: Sequence[Point],
    u: Sequence[float],
    t_hat1: Point,
    t_hat2: Point,
) -> tuple[Point, Point, Point, Point]:
    """Least-squares fit one cubic Bezier to pts with fixed unit endpoint tangents."""
    p0, p3 = pts[0], pts[-1]
    c00 = c01 = c11 = 0.0
    x0 = x1 = 0.0
    for pt, ui in zip(pts, u):
        om = 1.0 - ui
        b0 = om * om * om
        b1 = 3.0 * om * om * ui
        b2 = 3.0 * om * ui * ui
        b3 = ui * ui * ui
        a1 = _mul(t_hat1, b1)
        a2 = _mul(t_hat2, b2)
        c00 += _dot(a1, a1)
        c01 += _dot(a1, a2)
        c11 += _dot(a2, a2)
        tmp = (
            pt[0] - (p0[0] * (b0 + b1) + p3[0] * (b2 + b3)),
            pt[1] - (p0[1] * (b0 + b1) + p3[1] * (b2 + b3)),
        )
        x0 += _dot(a1, tmp)
        x1 += _dot(a2, tmp)

    det_c0_c1 = c00 * c11 - c01 * c01
    det_c0_x = c00 * x1 - c01 * x0
    det_x_c1 = x0 * c11 - x1 * c01
    alpha_l = 0.0 if abs(det_c0_c1) < 1e-9 else det_x_c1 / det_c0_c1
    alpha_r = 0.0 if abs(det_c0_c1) < 1e-9 else det_c0_x / det_c0_c1

    seg_len = _len(_sub(p3, p0))
    eps = 1e-6 * seg_len
    if alpha_l < eps or alpha_r < eps or alpha_l > seg_len * 1.5 or alpha_r > seg_len * 1.5:
        dist = seg_len / 3.0
        return (p0, _add(p0, _mul(t_hat1, dist)), _add(p3, _mul(t_hat2, dist)), p3)
    return (p0, _add(p0, _mul(t_hat1, alpha_l)), _add(p3, _mul(t_hat2, alpha_r)), p3)


def _compute_max_error(
    pts: Sequence[Point],
    bez: tuple[Point, Point, Point, Point],
    u: Sequence[float],
) -> tuple[float, int]:
    max_d = 0.0
    split = len(pts) // 2
    p0, p1, p2, p3 = bez
    for i in range(1, len(pts) - 1):
        ev = _eval_cubic(p0, p1, p2, p3, u[i])
        d2 = _dist2(ev, pts[i])
        if d2 >= max_d:
            max_d = d2
            split = i
    return max_d, split


def _reparameterize(
    pts: Sequence[Point],
    u: Sequence[float],
    bez: tuple[Point, Point, Point, Point],
) -> list[float]:
    p0, p1, p2, p3 = bez
    u_new: list[float] = []
    for pt, ui in zip(pts, u):
        q = _eval_cubic(p0, p1, p2, p3, ui)
        # First & second derivatives for 1 Newton-Raphson step
        om = 1.0 - ui
        q1 = (
            3 * om * om * (p1[0] - p0[0]) + 6 * om * ui * (p2[0] - p1[0]) + 3 * ui * ui * (p3[0] - p2[0]),
            3 * om * om * (p1[1] - p0[1]) + 6 * om * ui * (p2[1] - p1[1]) + 3 * ui * ui * (p3[1] - p2[1]),
        )
        q2 = (
            6 * om * (p2[0] - 2 * p1[0] + p0[0]) + 6 * ui * (p3[0] - 2 * p2[0] + p1[0]),
            6 * om * (p2[1] - 2 * p1[1] + p0[1]) + 6 * ui * (p3[1] - 2 * p2[1] + p1[1]),
        )
        diff = _sub(q, pt)
        num = _dot(diff, q1)
        den = _dot(q1, q1) + _dot(diff, q2)
        if abs(den) > 1e-9:
            un = ui - num / den
            u_new.append(max(0.0, min(1.0, un)))
        else:
            u_new.append(ui)
    u_new[0] = 0.0
    u_new[-1] = 1.0
    return u_new


def _fit_cubic_recursive(
    pts: Sequence[Point],
    t_hat1: Point,
    t_hat2: Point,
    error_sq: float,
    depth: int = 0,
) -> list[tuple[Point, Point, Point]]:
    """Schneider recursive cubic fitter returning list of (cp1, cp2, end_pt)."""
    n = len(pts)
    if n < 2:
        return []
    if n == 2:
        dist = _len(_sub(pts[1], pts[0])) / 3.0
        return [(_add(pts[0], _mul(t_hat1, dist)), _add(pts[1], _mul(t_hat2, dist)), pts[1])]

    u = _chord_length_params(pts)
    bez = _generate_cubic(pts, u, t_hat1, t_hat2)
    max_err, split = _compute_max_error(pts, bez, u)
    if max_err < error_sq:
        return [(bez[1], bez[2], bez[3])]

    # Try Newton-Raphson reparameterization if close
    if max_err < error_sq * 16.0:
        for _ in range(4):
            u = _reparameterize(pts, u, bez)
            bez = _generate_cubic(pts, u, t_hat1, t_hat2)
            max_err, split = _compute_max_error(pts, bez, u)
            if max_err < error_sq:
                return [(bez[1], bez[2], bez[3])]

    if depth >= 7 or split <= 0 or split >= n - 1:
        return [(bez[1], bez[2], bez[3])]

    # Compute smooth center tangent at split point
    v1 = _sub(pts[split - 1], pts[split])
    v2 = _sub(pts[split], pts[split + 1])
    t_center = _norm(_add(v1, v2))
    # t_hat2 points backward into left half; -t_center points forward into right half
    left_segs = _fit_cubic_recursive(pts[: split + 1], t_hat1, t_center, error_sq, depth + 1)
    right_segs = _fit_cubic_recursive(pts[split:], (-t_center[0], -t_center[1]), t_hat2, error_sq, depth + 1)
    return left_segs + right_segs


def fit_smooth_cubics(
    pts: Sequence[Point],
    tol: float = 0.75,
    start_tan: Point | None = None,
    end_tan: Point | None = None,
) -> list[tuple[Point, Point, Point]]:
    """Fit a minimal G1-smooth sequence of cubic Beziers to a polyline.

    Detects genuine sharp corners (angle > 50 deg, e.g. where a tight inner
    bowtie was snipped) and splits cleanly at corners while keeping every
    smooth arc as 1-3 long, silky-smooth cubic curves!
    """
    n = len(pts)
    if n < 2:
        return []
    if n == 2:
        d = _sub(pts[1], pts[0])
        return [(_add(pts[0], _mul(d, 1 / 3)), _add(pts[0], _mul(d, 2 / 3)), pts[1])]

    # Detect sharp corner indices (from snipped inner cusps)
    corners = [0]
    cos_thresh = math.cos(math.radians(48.0))
    for i in range(1, n - 1):
        v_in = _norm(_sub(pts[i], pts[i - 1]))
        v_out = _norm(_sub(pts[i + 1], pts[i]))
        if _dot(v_in, v_out) < cos_thresh:
            corners.append(i)
    corners.append(n - 1)

    out: list[tuple[Point, Point, Point]] = []
    err_sq = tol * tol
    for ci in range(len(corners) - 1):
        a, b = corners[ci], corners[ci + 1]
        sub = pts[a : b + 1]
        if len(sub) < 2:
            continue
        t1 = start_tan if (ci == 0 and start_tan is not None) else _norm(_sub(sub[1], sub[0]))
        t2_fwd = end_tan if (ci == len(corners) - 2 and end_tan is not None) else _norm(_sub(sub[-1], sub[-2]))
        t2 = (-t2_fwd[0], -t2_fwd[1])
        out.extend(_fit_cubic_recursive(sub, t1, t2, err_sq))
    return out


def _cap_arc(
    p_left: Point,
    p_right: Point,
    tangent_out: Point,
    style: str = "round",
) -> list[Cmd]:
    """Generate cap commands from p_left to p_right facing outward along tangent_out."""
    if style == "soft" and _active_pen_style.soft_cap == "butt":
        style = "butt"
    if style == "butt" or style == "flat":
        return [("L", p_right)]
    mid = ((p_left[0] + p_right[0]) * 0.5, (p_left[1] + p_right[1]) * 0.5)
    half_vec = _sub(p_left, mid)
    r = _len(half_vec)
    if r < 1e-4:
        return [("L", p_right)]
    t = _norm(tangent_out)
    if style == "square":
        ext = _mul(t, r)
        return [("L", _add(p_left, ext)), ("L", _add(p_right, ext)), ("L", p_right)]
    if style == "soft":
        apex = _add(mid, _mul(t, r * 0.62))
        k = 0.55
        cp1a = _add(p_left, _mul(t, r * 0.35))
        cp2a = _add(apex, _mul(half_vec, k))
        cp1b = _sub(apex, _mul(half_vec, k))
        cp2b = _add(p_right, _mul(t, r * 0.35))
        return [("C", cp1a, cp2a, apex), ("C", cp1b, cp2b, p_right)]
    apex = _add(mid, _mul(t, r))
    k = 0.55228475
    cp1a = _add(p_left, _mul(t, r * k))
    cp2a = _add(apex, _mul(half_vec, k))
    cp1b = _sub(apex, _mul(half_vec, k))
    cp2b = _add(p_right, _mul(t, r * k))
    return [("C", cp1a, cp2a, apex), ("C", cp1b, cp2b, p_right)]


def _half_width_for_tangent(
    tx: float,
    ty: float,
    v_stem: float,
    h_stem: float,
    nib_angle_deg: float | None = None,
    thin_stem: float | None = None,
) -> float:
    ang = math.atan2(ty, tx)
    if nib_angle_deg is None:
        c = math.cos(ang)
        s = math.sin(ang)
        return 0.5 * math.hypot(s * v_stem, c * h_stem)
    nib = math.radians(nib_angle_deg)
    diff = ang - nib
    thick = v_stem
    thin = thin_stem if thin_stem is not None else v_stem * 0.62
    return 0.5 * math.hypot(math.sin(diff) * thick, math.cos(diff) * thin)


# ---------------------------------------------------------------------------
# Mitred strokes (GlyphCanvas.strokes with the "mitre" joint)
# ---------------------------------------------------------------------------


def _line_intersect(p: Point, d: Point, q: Point, e: Point) -> Point | None:
    """Intersection of the infinite lines p + t*d and q + u*e, or None if they are parallel."""
    denom = d[0] * e[1] - d[1] * e[0]
    if abs(denom) < 1e-12:
        return None
    t = ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / denom
    return (p[0] + t * d[0], p[1] + t * d[1])


def _chain_segments(
    segments: Sequence[tuple[Point, Point]], tol: float = 1e-6
) -> list[tuple[list[Point], bool]]:
    """Join segments that share end points, whatever direction each was given in.

    Returns (points, closed) for every run. A point may join two segments at
    most; a three-way junction has no single mitre and raises ValueError.
    """
    nodes: list[Point] = []

    def node_of(pt: Point) -> int:
        for i, q in enumerate(nodes):
            if abs(pt[0] - q[0]) <= tol and abs(pt[1] - q[1]) <= tol:
                return i
        nodes.append((float(pt[0]), float(pt[1])))
        return len(nodes) - 1

    links: dict[int, list[int]] = {}
    for p0, p1 in segments:
        a, b = node_of(p0), node_of(p1)
        if a == b:
            continue  # zero-length segment: nothing to draw
        links.setdefault(a, []).append(b)
        links.setdefault(b, []).append(a)
    for i, joined in links.items():
        if len(joined) > 2:
            raise ValueError(f"strokes(): more than two segments meet at {nodes[i]}")

    seen: set[int] = set()

    def walk(start: int) -> list[Point]:
        path = [start]
        seen.add(start)
        cur = start
        while True:
            ahead = [n for n in links[cur] if n not in seen]
            if not ahead:
                return [nodes[i] for i in path]
            cur = ahead[0]
            path.append(cur)
            seen.add(cur)

    chains: list[tuple[list[Point], bool]] = []
    for i in sorted(links):  # open runs start at a free end
        if len(links[i]) == 1 and i not in seen:
            chains.append((walk(i), False))
    for i in sorted(links):  # whatever is left is a closed loop
        if i not in seen:
            chains.append((walk(i), True))
    return chains


def _drop_straight_vertices(pts: list[Point], closed: bool) -> list[Point]:
    """Remove vertices where the run goes straight on; reject a run that folds back on itself."""
    n = len(pts)
    kept: list[Point] = []
    for i, pt in enumerate(pts):
        if not closed and i in (0, n - 1):
            kept.append(pt)
            continue
        a = _norm(_sub(pt, pts[i - 1]))
        b = _norm(_sub(pts[(i + 1) % n], pt))
        if abs(a[0] * b[1] - a[1] * b[0]) > 1e-9:
            kept.append(pt)
        elif _dot(a, b) < 0:
            raise ValueError(f"strokes(): the run folds back on itself at {pt}")
    return kept


def _tangent_dir(p: Point, c: Point, r: float, n_out: Point, fallback: Point) -> Point:
    """Unit direction of the line through p that touches the circle (c, r) on its n_out side."""
    pc = _sub(c, p)
    d = _len(pc)
    if d <= r * (1.0 + 1e-9):
        return fallback
    ux, uy = pc[0] / d, pc[1] / d
    cos_a, sin_a = math.sqrt(d * d - r * r) / d, r / d
    best: tuple[float, Point] | None = None
    for s in (1.0, -1.0):
        direction = (ux * cos_a - s * uy * sin_a, uy * cos_a + s * ux * sin_a)
        touch = _add(p, _mul(direction, d * cos_a))
        score = _dot(_sub(touch, c), n_out)
        if best is None or score > best[0]:
            best = (score, direction)
    assert best is not None
    return best[1]


def _mitre_polygons(pts: list[Point], closed: bool, width: float) -> list[tuple[list[Point], bool]]:
    """Outline one run of joined strokes as polygons: [(points, is_hole), ...].

    r = width / 2. At a corner T the outer corner point is P = T + r*b, where b
    is the unit bisector pointing away from the inside of the angle: the sharp
    corner reaches exactly as far as the soft cap it replaces, so the glyph
    keeps its bounding box. The stroke keeps its full width and leans inward
    near a corner instead of growing outward.

    Open run: the outer edge of an end segment passes through the neighbouring
    corner point and touches the circle of radius r around the free end, so the
    stroke is centred on its end point again. Free ends are cut by an axis line
    through the end point: vertical if the segment is flatter than 45 degrees
    (or exactly 45), horizontal otherwise.

    Closed run: the outer contour is the polygon of the corner points and the
    hole is that polygon moved inward by `width`.

    All corners of a run must turn the same way; anything else raises ValueError.
    """
    r = width * 0.5
    pts = _drop_straight_vertices(pts, closed)
    n = len(pts)
    if closed and n < 3:
        raise ValueError("strokes(): a closed run needs at least three corners")
    if n < 2:
        return []

    sign = 0.0
    corner: dict[int, Point] = {}
    for i in range(n) if closed else range(1, n - 1):
        u = _norm(_sub(pts[i - 1], pts[i]))
        w = _norm(_sub(pts[(i + 1) % n], pts[i]))
        turn = u[1] * w[0] - u[0] * w[1]  # cross(incoming direction, outgoing direction)
        if sign == 0.0:
            sign = 1.0 if turn > 0 else -1.0
        elif turn * sign <= 0:
            raise ValueError("strokes(): the corners of one run must all turn the same way")
        corner[i] = _add(pts[i], _mul(_norm((-(u[0] + w[0]), -(u[1] + w[1]))), r))
    if sign == 0.0:
        sign = 1.0

    def outward(direction: Point) -> Point:
        """Unit normal of a line on the outer side of the run, given its direction of travel."""
        return (sign * direction[1], -sign * direction[0])

    if closed:
        outer = [corner[i] for i in range(n)]
        lines = []
        for i in range(n):
            d = _norm(_sub(outer[(i + 1) % n], outer[i]))
            lines.append((_sub(outer[i], _mul(outward(d), width)), d))
        hole = []
        for i in range(n):
            q = _line_intersect(*lines[i - 1], *lines[i])
            hole.append(q if q is not None else lines[i][0])
        result = [(outer, False)]
        if _polygon_area(hole) * _polygon_area(outer) > 1e-6:  # the counter survived the stroke width
            result.append((hole, True))
        return result

    # Open run: the outer line of every segment as (point, direction of travel).
    outer_lines: list[tuple[Point, Point]] = []
    for i in range(n - 1):
        travel = _norm(_sub(pts[i + 1], pts[i]))
        if n == 2:
            outer_lines.append((_add(pts[0], _mul(outward(travel), r)), travel))
        elif i == 0:
            back = _tangent_dir(corner[1], pts[0], r, outward(travel), (-travel[0], -travel[1]))
            outer_lines.append((corner[1], (-back[0], -back[1])))
        elif i == n - 2:
            outer_lines.append((corner[i], _tangent_dir(corner[i], pts[n - 1], r, outward(travel), travel)))
        else:
            outer_lines.append((corner[i], _norm(_sub(corner[i + 1], corner[i]))))
    inner_lines = [(_sub(q, _mul(outward(d), width)), d) for q, d in outer_lines]

    def cut(line: tuple[Point, Point], end: Point, other: Point) -> Point:
        """Where `line` meets the axis line through the free end `end` of the segment end-other."""
        flat = abs(other[0] - end[0]) >= abs(other[1] - end[1])
        q = _line_intersect(*line, end, (0.0, 1.0) if flat else (1.0, 0.0))
        if q is not None:
            return q
        q0, d = line  # the line runs along the cut: fall back to the foot of the perpendicular
        return _add(q0, _mul(d, _dot(_sub(end, q0), d)))

    polygon = [cut(outer_lines[0], pts[0], pts[1])]
    polygon += [corner[i] for i in range(1, n - 1)]
    polygon.append(cut(outer_lines[-1], pts[-1], pts[-2]))
    polygon.append(cut(inner_lines[-1], pts[-1], pts[-2]))
    for i in range(n - 2, 0, -1):
        q = _line_intersect(*inner_lines[i - 1], *inner_lines[i])
        polygon.append(q if q is not None else inner_lines[i][0])
    polygon.append(cut(inner_lines[0], pts[0], pts[1]))
    return [(polygon, False)]


def _polygon_area(pts: Sequence[Point]) -> float:
    """Signed area of a closed polygon (positive = counter-clockwise, y up)."""
    return 0.5 * sum(
        pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1]
        for i in range(len(pts))
    )


class GlyphCanvas:
    """Accumulates high-precision floating-point cubic Bezier contours for a glyph."""

    def __init__(self, width: int = 600):
        self.width = width
        self.contours: list[Contour] = []

    def add_contour(self, contour: Contour, hole: bool = False) -> None:
        area = _contour_signed_area(contour)
        if abs(area) < 1e-4:
            return
        want_positive = hole
        if (area > 0) != want_positive:
            contour = reverse_contour(contour)
        self.contours.append(contour)

    def copy(self) -> "GlyphCanvas":
        g = GlyphCanvas(self.width)
        for c in self.contours:
            g.contours.append(list(c))
        return g

    def merge(self, other: "GlyphCanvas", dx: float = 0.0, dy: float = 0.0) -> None:
        for c in other.contours:
            if dx == 0.0 and dy == 0.0:
                self.contours.append(list(c))
            else:
                self.contours.append(_translate_contour(c, dx, dy))

    def translate(self, dx: float, dy: float) -> None:
        self.contours = [_translate_contour(c, dx, dy) for c in self.contours]

    def scale(self, sx: float, sy: float, cx: float = 0.0, cy: float = 0.0) -> None:
        def _tf(p: Point) -> Point:
            return (cx + (p[0] - cx) * sx, cy + (p[1] - cy) * sy)

        self.contours = [_transform_contour(c, _tf) for c in self.contours]

    def shear(self, italic_angle_deg: float, pivot_y: float = 0.0) -> None:
        tan_a = math.tan(math.radians(-italic_angle_deg))
        if abs(tan_a) < 1e-9:
            return

        def _tf(p: Point) -> Point:
            return (p[0] + (p[1] - pivot_y) * tan_a, p[1])

        self.contours = [_transform_contour(c, _tf) for c in self.contours]

    def rotate(self, angle_deg: float, cx: float = 0.0, cy: float = 0.0) -> None:
        rad = math.radians(angle_deg)
        ca, sa = math.cos(rad), math.sin(rad)

        def _tf(p: Point) -> Point:
            dx, dy = p[0] - cx, p[1] - cy
            return (cx + dx * ca - dy * sa, cy + dx * sa + dy * ca)

        self.contours = [_transform_contour(c, _tf) for c in self.contours]

    def bounds(self) -> tuple[float, float, float, float] | None:
        xs: list[float] = []
        ys: list[float] = []
        for c in self.contours:
            for cmd in c:
                if cmd[0] in ("M", "L"):
                    xs.append(cmd[1][0])
                    ys.append(cmd[1][1])
                elif cmd[0] == "C":
                    for pt in cmd[1:]:
                        xs.append(pt[0])
                        ys.append(pt[1])
        if not xs:
            return None
        return (min(xs), min(ys), max(xs), max(ys))

    def center_x_in_cell(self, target_cx: float | None = None) -> None:
        b = self.bounds()
        if not b:
            return
        cur_cx = (b[0] + b[2]) * 0.5
        tgt = (self.width * 0.5) if target_cx is None else target_cx
        self.translate(tgt - cur_cx, 0.0)

    # ------------------------------------------------------------------
    # Geometric primitives
    # ------------------------------------------------------------------

    def rect(self, x0: float, y0: float, x1: float, y1: float, hole: bool = False) -> None:
        if x1 < x0:
            x0, x1 = x1, x0
        if y1 < y0:
            y0, y1 = y1, y0
        if x1 - x0 < 0.5 or y1 - y0 < 0.5:
            return
        c: Contour = [
            ("M", (x0, y0)),
            ("L", (x0, y1)),
            ("L", (x1, y1)),
            ("L", (x1, y0)),
            ("Z",),
        ]
        self.add_contour(c, hole=hole)

    def polygon(self, pts: Sequence[Point], hole: bool = False) -> None:
        if len(pts) < 3:
            return
        c: Contour = [("M", pts[0])]
        for p in pts[1:]:
            c.append(("L", p))
        c.append(("Z",))
        self.add_contour(c, hole=hole)

    def diamond(self, cx: float, cy: float, rx: float, ry: float, hole: bool = False) -> None:
        self.polygon(
            [(cx, cy + ry), (cx + rx, cy), (cx, cy - ry), (cx - rx, cy)],
            hole=hole,
        )

    def oval(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        k: float = 0.562,
        hole: bool = False,
    ) -> None:
        if rx < 0.5 or ry < 0.5:
            return
        kx = rx * k
        ky = ry * k
        c: Contour = [
            ("M", (cx, cy + ry)),
            ("C", (cx + kx, cy + ry), (cx + rx, cy + ky), (cx + rx, cy)),
            ("C", (cx + rx, cy - ky), (cx + kx, cy - ry), (cx, cy - ry)),
            ("C", (cx - kx, cy - ry), (cx - rx, cy - ky), (cx - rx, cy)),
            ("C", (cx - rx, cy + ky), (cx - kx, cy + ry), (cx, cy + ry)),
            ("Z",),
        ]
        self.add_contour(c, hole=hole)

    def ring(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        v_stem: float,
        h_stem: float | None = None,
        k: float = 0.562,
        inner_k: float | None = None,
    ) -> None:
        hs = v_stem if h_stem is None else h_stem
        ik = k if inner_k is None else inner_k
        self.oval(cx, cy, rx, ry, k=k, hole=False)
        irx = rx - v_stem
        iry = ry - hs
        if irx > 1.0 and iry > 1.0:
            self.oval(cx, cy, irx, iry, k=ik, hole=True)

    def round_rect(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        rx: float,
        ry: float | None = None,
        k: float = 0.56,
        hole: bool = False,
    ) -> None:
        if x1 < x0:
            x0, x1 = x1, x0
        if y1 < y0:
            y0, y1 = y1, y0
        ry_ = rx if ry is None else ry
        rx = min(rx, (x1 - x0) * 0.5)
        ry_ = min(ry_, (y1 - y0) * 0.5)
        kx = rx * k
        ky = ry_ * k
        c: Contour = [
            ("M", (x0 + rx, y1)),
            ("L", (x1 - rx, y1)),
            ("C", (x1 - rx + kx, y1), (x1, y1 - ry_ + ky), (x1, y1 - ry_)),
            ("L", (x1, y0 + ry_)),
            ("C", (x1, y0 + ry_ - ky), (x1 - rx + kx, y0), (x1 - rx, y0)),
            ("L", (x0 + rx, y0)),
            ("C", (x0 + rx - kx, y0), (x0, y0 + ry_ - ky), (x0, y0 + ry_)),
            ("L", (x0, y1 - ry_)),
            ("C", (x0, y1 - ry_ + ky), (x0 + rx - kx, y1), (x0 + rx, y1)),
            ("Z",),
        ]
        self.add_contour(c, hole=hole)

    def capsule(self, p0: Point, p1: Point, width: float, cap: str = "round") -> None:
        d = _sub(p1, p0)
        length = _len(d)
        if length < 1e-4:
            self.oval(p0[0], p0[1], width * 0.5, width * 0.5)
            return
        t = (d[0] / length, d[1] / length)
        n = (-t[1], t[0])
        hw = width * 0.5
        l0 = _add(p0, _mul(n, hw))
        r0 = _sub(p0, _mul(n, hw))
        l1 = _add(p1, _mul(n, hw))
        r1 = _sub(p1, _mul(n, hw))
        c: Contour = [("M", l0), ("L", l1)]
        c.extend(_cap_arc(l1, r1, t, style=cap))
        c.append(("L", r0))
        c.extend(_cap_arc(r0, l0, (-t[0], -t[1]), style=cap))
        c.append(("Z",))
        self.add_contour(c, hole=False)

    def strokes(self, segments: Sequence[tuple[Point, Point]], width: float) -> None:
        """Draw straight strokes of one width that may share end points.

        With the soft pen every segment is its own soft-capped capsule, and
        where two of them meet the caps overlap into a rounded corner. With the
        mitre pen the segments that share end points are joined into one
        polygon with sharp corners and flat, axis-cut ends (see _mitre_polygons).
        """
        if _active_pen_style.joint != "mitre":
            for p0, p1 in segments:
                self.capsule(p0, p1, width, cap="soft")
            return
        for pts, closed in _chain_segments(segments):
            for polygon, hole in _mitre_polygons(pts, closed, width):
                self.polygon(polygon, hole=hole)

    def diag_bar(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        h_width: float,
    ) -> None:
        hw = h_width * 0.5
        self.polygon(
            [
                (x0 - hw, y0),
                (x0 + hw, y0),
                (x1 + hw, y1),
                (x1 - hw, y1),
            ]
        )

    # ------------------------------------------------------------------
    # Viennese Engraved Semi-Serif ornament primitives
    # ------------------------------------------------------------------

    def wedge_top_left(
        self,
        x_stem_left: float,
        y_top: float,
        reach: float = 64.0,
        drop: float = 76.0,
    ) -> None:
        self.polygon(
            [
                (x_stem_left - reach, y_top - drop * 0.30),
                (x_stem_left + 12.0, y_top),
                (x_stem_left + 12.0, y_top - drop),
                (x_stem_left - reach * 0.94, y_top - drop * 0.92),
            ]
        )

    def flared_serif(
        self,
        x_center: float,
        y: float,
        stem_w: float,
        left_ext: float,
        right_ext: float,
        top: bool = False,
        tip_h: float = 48.0,
        flare_h: float = 70.0,
    ) -> None:
        hw = stem_w * 0.5
        lx = x_center - max(hw, left_ext)
        rx = x_center + max(hw, right_ext)
        if top:
            self.polygon(
                [
                    (lx, y),
                    (rx, y),
                    (rx, y - tip_h),
                    (x_center + hw, y - flare_h),
                    (x_center - hw, y - flare_h),
                    (lx, y - tip_h),
                ]
            )
        else:
            self.polygon(
                [
                    (lx, y),
                    (rx, y),
                    (rx, y + tip_h),
                    (x_center + hw, y + flare_h),
                    (x_center - hw, y + flare_h),
                    (lx, y + tip_h),
                ]
            )

    def arm_flare(
        self,
        x_tip: float,
        y_edge: float,
        h_stem: float,
        direction: str = "down",
        side: str = "right",
        width: float = 52.0,
        drop: float = 104.0,
    ) -> None:
        sx = -1.0 if side == "right" else 1.0
        dy = -1.0 if direction == "down" else 1.0
        self.polygon(
            [
                (x_tip, y_edge),
                (x_tip + sx * width * 0.50, y_edge),
                (x_tip + sx * width, y_edge + dy * h_stem),
                (x_tip, y_edge + dy * drop),
            ]
        )

    def dot_oval(self, cx: float, cy: float, r: float = 48.0) -> None:
        if _active_pen_style.dot == "lozenge":
            self.diamond(cx, cy, r * 1.16, r * 1.30)
            return
        self.oval(cx, cy, r * 0.94, r * 1.04, k=0.565)

    # ------------------------------------------------------------------
    # Ultra-smooth analytical arcs & Schneider-fitted stroked splines
    # ------------------------------------------------------------------

    def stroke_arc(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        start_deg: float,
        end_deg: float,
        v_stem: float,
        h_stem: float | None = None,
        nib_angle_deg: float | None = None,
        thin_stem: float | None = None,
        start_cap: str = "butt",
        end_cap: str = "butt",
        taper_start: float = 1.0,
        taper_end: float = 1.0,
    ) -> None:
        """Draw an exact analytical elliptical arc with minimal silky-smooth cubics!

        For standard geometric arcs (no calligraphic nib or tapering), emits two
        pure analytical elliptical arcs (outer & inner) — only ~4-8 cubic curves
        total instead of 100+ sampled micro-segments!
        """
        hs = v_stem if h_stem is None else h_stem
        if nib_angle_deg is None and taper_start == 1.0 and taper_end == 1.0:
            orx = rx + v_stem * 0.5
            ory = ry + hs * 0.5
            irx = max(1.0, rx - v_stem * 0.5)
            iry = max(1.0, ry - hs * 0.5)
            outer_segs = arc_to_cubics(cx, cy, orx, ory, start_deg, end_deg)
            inner_segs = arc_to_cubics(cx, cy, irx, iry, end_deg, start_deg)
            if not outer_segs or not inner_segs:
                return
            # Compute outward tangents at start and end for optional soft/round caps
            sgn = 1.0 if end_deg >= start_deg else -1.0
            a0 = math.radians(start_deg)
            a1 = math.radians(end_deg)
            tan_start_out = _norm((sgn * rx * math.sin(a0), -sgn * ry * math.cos(a0)))
            tan_end_out = _norm((-sgn * rx * math.sin(a1), sgn * ry * math.cos(a1)))

            c: Contour = [("M", outer_segs[0][0])]
            for _, cp1, cp2, ep in outer_segs:
                c.append(("C", cp1, cp2, ep))
            c.extend(_cap_arc(outer_segs[-1][3], inner_segs[0][0], tan_end_out, style=end_cap))
            for _, cp1, cp2, ep in inner_segs:
                c.append(("C", cp1, cp2, ep))
            c.extend(_cap_arc(inner_segs[-1][3], outer_segs[0][0], tan_start_out, style=start_cap))
            c.append(("Z",))
            self.add_contour(c, hole=False)
            return

        segs = arc_to_cubics(cx, cy, rx, ry, start_deg, end_deg)
        self.stroke_cubic_chain(
            segs,
            v_stem=v_stem,
            h_stem=h_stem,
            nib_angle_deg=nib_angle_deg,
            thin_stem=thin_stem,
            start_cap=start_cap,
            end_cap=end_cap,
            taper_start=taper_start,
            taper_end=taper_end,
        )

    def stroke_cubic_chain(
        self,
        segments: Sequence[tuple[Point, Point, Point, Point]],
        v_stem: float,
        h_stem: float | None = None,
        nib_angle_deg: float | None = None,
        thin_stem: float | None = None,
        start_cap: str = "butt",
        end_cap: str = "butt",
        samples_per_seg: int = 32,
        taper_start: float = 1.0,
        taper_end: float = 1.0,
        taper_span: float = 0.22,
        closed: bool = False,
        fit_tol: float = 0.45,
    ) -> None:
        """Expand a chain of cubic Bezier segments into minimal, G1-smooth contours.

        1. Densely samples offset boundaries in high-precision float space.
        2. Removes tight-curvature inner bowties / self-intersections cleanly.
        3. Fits minimal smooth cubic Beziers via Schneider's algorithm (typically
           3-8 long silky cubics per side instead of 60+ jagged micro-segments!).
        """
        hs = v_stem if h_stem is None else h_stem
        if not segments:
            return

        pts: list[Point] = []
        tans: list[Point] = []
        for si, (p0, p1, p2, p3) in enumerate(segments):
            k_start = 0 if si == 0 else 1
            for k in range(k_start, samples_per_seg + 1):
                t = k / samples_per_seg
                pts.append(_eval_cubic(p0, p1, p2, p3, t))
                tans.append(_norm(_eval_cubic_deriv(p0, p1, p2, p3, t)))

        arc_s = [0.0]
        for i in range(1, len(pts)):
            arc_s.append(arc_s[-1] + _len(_sub(pts[i], pts[i - 1])))
        total_len = max(arc_s[-1], 1e-5)

        left_raw: list[Point] = []
        right_raw: list[Point] = []
        for i, (pt, tan) in enumerate(zip(pts, tans)):
            u = arc_s[i] / total_len
            scale = 1.0
            if not closed:
                if taper_start != 1.0 and u < taper_span:
                    f = u / taper_span
                    f = f * f * (3.0 - 2.0 * f)
                    scale *= taper_start + (1.0 - taper_start) * f
                if taper_end != 1.0 and u > 1.0 - taper_span:
                    f = (1.0 - u) / taper_span
                    f = f * f * (3.0 - 2.0 * f)
                    scale *= taper_end + (1.0 - taper_end) * f
            hw = _half_width_for_tangent(
                tan[0], tan[1], v_stem, hs, nib_angle_deg=nib_angle_deg, thin_stem=thin_stem
            ) * scale
            nx, ny = -tan[1], tan[0]
            left_raw.append((pt[0] + nx * hw, pt[1] + ny * hw))
            right_raw.append((pt[0] - nx * hw, pt[1] - ny * hw))

        # Remove inner-curve bowties / cusps cleanly before cubic fitting!
        left_pts = _clean_offset_polyline(left_raw, tans)
        right_pts_fwd = _clean_offset_polyline(right_raw, tans)
        if len(left_pts) < 2 or len(right_pts_fwd) < 2:
            return

        if closed:
            left_cubs = fit_smooth_cubics(left_pts, tol=fit_tol)
            right_cubs = fit_smooth_cubics(right_pts_fwd, tol=fit_tol)
            c1: Contour = [("M", left_pts[0])]
            for cp1, cp2, ep in left_cubs:
                c1.append(("C", cp1, cp2, ep))
            c1.append(("Z",))
            c2: Contour = [("M", right_pts_fwd[0])]
            for cp1, cp2, ep in right_cubs:
                c2.append(("C", cp1, cp2, ep))
            c2.append(("Z",))
            if abs(_contour_signed_area(c1)) >= abs(_contour_signed_area(c2)):
                self.add_contour(c1, hole=False)
                self.add_contour(c2, hole=True)
            else:
                self.add_contour(c2, hole=False)
                self.add_contour(c1, hole=True)
            return

        right_pts = list(reversed(right_pts_fwd))
        left_cubs = fit_smooth_cubics(left_pts, tol=fit_tol, start_tan=tans[0], end_tan=tans[-1])
        right_cubs = fit_smooth_cubics(
            right_pts,
            tol=fit_tol,
            start_tan=(-tans[-1][0], -tans[-1][1]),
            end_tan=(-tans[0][0], -tans[0][1]),
        )

        c: Contour = [("M", left_pts[0])]
        for cp1, cp2, ep in left_cubs:
            c.append(("C", cp1, cp2, ep))
        c.extend(_cap_arc(left_pts[-1], right_pts[0], tans[-1], style=end_cap))
        for cp1, cp2, ep in right_cubs:
            c.append(("C", cp1, cp2, ep))
        c.extend(_cap_arc(right_pts[-1], left_pts[0], (-tans[0][0], -tans[0][1]), style=start_cap))
        c.append(("Z",))
        self.add_contour(c, hole=False)

    def stroke_catmull(
        self,
        pts: Sequence[Point],
        v_stem: float,
        h_stem: float | None = None,
        nib_angle_deg: float | None = None,
        thin_stem: float | None = None,
        start_cap: str = "round",
        end_cap: str = "round",
        tension: float = 0.5,
        taper_start: float = 1.0,
        taper_end: float = 1.0,
        taper_span: float = 0.22,
        samples_per_seg: int = 32,
    ) -> None:
        segs = catmull_to_cubics(pts, tension=tension)
        self.stroke_cubic_chain(
            segs,
            v_stem=v_stem,
            h_stem=h_stem,
            nib_angle_deg=nib_angle_deg,
            thin_stem=thin_stem,
            start_cap=start_cap,
            end_cap=end_cap,
            taper_start=taper_start,
            taper_end=taper_end,
            taper_span=taper_span,
            samples_per_seg=samples_per_seg,
        )

    def draw_to_pen(self, pen, coord_scale: float = 1.0) -> None:
        """Replay all contours onto a fontTools Pen, keeping float precision until quadratic conversion!"""
        s = coord_scale
        for contour in self.contours:
            for cmd in contour:
                op = cmd[0]
                if op == "M":
                    pen.moveTo((cmd[1][0] * s, cmd[1][1] * s))
                elif op == "L":
                    pen.lineTo((cmd[1][0] * s, cmd[1][1] * s))
                elif op == "C":
                    pen.curveTo(
                        (cmd[1][0] * s, cmd[1][1] * s),
                        (cmd[2][0] * s, cmd[2][1] * s),
                        (cmd[3][0] * s, cmd[3][1] * s),
                    )
                elif op == "Z":
                    pen.closePath()


# ----------------------------------------------------------------------
# Geometry helpers
# ----------------------------------------------------------------------


def arc_to_cubics(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    start_deg: float,
    end_deg: float,
) -> list[tuple[Point, Point, Point, Point]]:
    total = end_deg - start_deg
    if abs(total) < 1e-4:
        return []
    n = max(1, int(math.ceil(abs(total) / 90.0)))
    step = total / n
    segs: list[tuple[Point, Point, Point, Point]] = []
    for i in range(n):
        a0 = math.radians(start_deg + i * step)
        a1 = math.radians(start_deg + (i + 1) * step)
        da = a1 - a0
        alpha = (4.0 / 3.0) * math.tan(da / 4.0)
        c0, s0 = math.cos(a0), math.sin(a0)
        c1, s1 = math.cos(a1), math.sin(a1)
        p0 = (cx + rx * c0, cy + ry * s0)
        p3 = (cx + rx * c1, cy + ry * s1)
        p1 = (p0[0] - alpha * rx * s0, p0[1] + alpha * ry * c0)
        p2 = (p3[0] + alpha * rx * s1, p3[1] - alpha * ry * c1)
        segs.append((p0, p1, p2, p3))
    return segs


def catmull_to_cubics(
    pts: Sequence[Point],
    tension: float = 0.5,
) -> list[tuple[Point, Point, Point, Point]]:
    n = len(pts)
    if n < 2:
        return []
    if n == 2:
        p0, p1 = pts[0], pts[1]
        c1 = (p0[0] + (p1[0] - p0[0]) / 3.0, p0[1] + (p1[1] - p0[1]) / 3.0)
        c2 = (p0[0] + 2.0 * (p1[0] - p0[0]) / 3.0, p0[1] + 2.0 * (p1[1] - p0[1]) / 3.0)
        return [(p0, c1, c2, p1)]
    segs: list[tuple[Point, Point, Point, Point]] = []
    t_scale = tension / 3.0
    for i in range(n - 1):
        p0 = pts[i - 1] if i > 0 else (2 * pts[0][0] - pts[1][0], 2 * pts[0][1] - pts[1][1])
        p1 = pts[i]
        p2 = pts[i + 1]
        p3 = pts[i + 2] if i + 2 < n else (2 * pts[-1][0] - pts[-2][0], 2 * pts[-1][1] - pts[-2][1])
        c1 = (p1[0] + (p2[0] - p0[0]) * t_scale, p1[1] + (p2[1] - p0[1]) * t_scale)
        c2 = (p2[0] - (p3[0] - p1[0]) * t_scale, p2[1] - (p3[1] - p1[1]) * t_scale)
        segs.append((p1, c1, c2, p2))
    return segs


def _transform_contour(contour: Contour, fn) -> Contour:
    out: Contour = []
    for cmd in contour:
        op = cmd[0]
        if op in ("M", "L"):
            out.append((op, fn(cmd[1])))
        elif op == "C":
            out.append(("C", fn(cmd[1]), fn(cmd[2]), fn(cmd[3])))
        else:
            out.append(cmd)
    return out


def _translate_contour(contour: Contour, dx: float, dy: float) -> Contour:
    return _transform_contour(contour, lambda p: (p[0] + dx, p[1] + dy))
