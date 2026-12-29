"""The turning bit of Grand Mono Budapest: what it leaves of a letter whose strokes were cut flat.

A stroke ends in a half circle as wide as the stroke, and touches the line where the flat cut was. The outside
of a bend becomes an arc of the bit's radius. Corners inside a letter stay sharp, and so does every corner that
another stroke of the same letter covers.
"""

from __future__ import annotations

import math

from grandmono.clipping import segments, split_cubic
from grandmono.drawing import GlyphCanvas
from grandmono.edges import cross_lines, segment

Seg = tuple


def _unit(a, b):
    d = math.dist(a, b) or 1.0
    return ((b[0] - a[0]) / d, (b[1] - a[1]) / d)


def _dir(seg: Seg, end: bool):
    """Direction of travel at the start or the end of a segment."""
    pts = seg if not end else seg[::-1]
    other = next((q for q in pts[1:] if math.dist(pts[0], q) > 1e-6), pts[-1])
    return _unit(pts[0], other) if not end else _unit(other, pts[0])


def _points(seg: Seg, n: int = 24) -> list:
    if len(seg) == 2:
        return [seg[0], seg[1]]
    return [seg[0]] + [split_cubic(seg, i / n)[0][3] for i in range(1, n)] + [seg[3]]


def _length(seg: Seg) -> float:
    pts = _points(seg)
    return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))


def _trim(seg: Seg, head: float, tail: float) -> Seg:
    """The segment without its first `head` and its last `tail` units."""
    n = _length(seg)
    if len(seg) == 2:
        (x0, y0), (x1, y1) = seg
        f = lambda k: (x0 + (x1 - x0) * k, y0 + (y1 - y0) * k)  # noqa: E731
        return (f(head / n), f(1 - tail / n))

    def at(target):
        lo, hi = 0.0, 1.0
        for _ in range(26):
            k = (lo + hi) / 2
            lo, hi = (k, hi) if _length(split_cubic(seg, k)[0]) < target else (lo, k)
        return (lo + hi) / 2

    t0, t1 = (at(head) if head > 0 else 0.0), (at(n - tail) if tail > 0 else 1.0)
    piece = split_cubic(seg, t1)[0] if t1 < 1 else tuple(seg)
    return split_cubic(piece, t0 / t1)[1] if t0 > 0 else piece


def _winding(polys: list, p) -> int:
    n = 0
    for pts in polys:
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            if (y0 <= p[1]) != (y1 <= p[1]) and (x0 + (p[1] - y0) * (x1 - x0) / (y1 - y0)) > p[0]:
                n += 1 if y1 > y0 else -1
    return n


def _covered(polys: list, own: int, p, d, e) -> bool:
    """Does another contour put ink around the corner p, where contour `own` has none? d, e: directions into and out of p."""
    # walk around p through the side that has no ink of this contour, a little away from its two edges
    a0, a1 = math.atan2(e[1], e[0]), math.atan2(-d[1], -d[0])
    free = (a1 - a0) % math.tau or math.tau  # the ink lies on the right of the path, so its left side is free
    for k in (0.04, 0.12, 0.25, 0.5, 0.75, 0.88, 0.96):
        a = a0 + free * k
        q = (p[0] + math.cos(a) * 1.2, p[1] + math.sin(a) * 1.2)
        if _winding(polys, q) and not _winding([polys[own]], q):
            return True
    return False


def _arc(p, dp, q, dq) -> list:
    """From p, going in direction dp, to q, going in direction dq, as round as it gets."""
    a, b = math.degrees(math.atan2(dp[1], dp[0])), math.degrees(math.atan2(dq[1], dq[0]))
    turn = (b - a + 180) % 360 - 180
    if abs(turn) < 100:
        return [segment((*p, a), (*q, b), 1.0)]
    # two pieces that meet where the turn is half done
    x = cross_lines(p, dp, q, dq)[0]
    m = math.radians(a + turn / 2)
    if x is None:
        return [segment((*p, a), (*q, b), 1.0)]
    half = math.radians(abs(turn) / 2)
    r = math.dist(p, x) / math.tan(half)  # radius of the circle that touches both edges at p and q
    n = (dp[1], -dp[0]) if turn < 0 else (-dp[1], dp[0])
    c = (p[0] + n[0] * r, p[1] + n[1] * r)
    out = (math.sin(m), -math.cos(m)) if turn > 0 else (-math.sin(m), math.cos(m))
    e = (c[0] + out[0] * r, c[1] + out[1] * r)
    mid = math.degrees(m)
    return [segment((*p, a), (*e, mid), 1.0), segment((*e, mid), (*q, b), 1.0)]


def soften(g: GlyphCanvas, r: float) -> GlyphCanvas:
    """The glyph as a bit of radius r leaves it."""
    out = GlyphCanvas(g.width)
    contours = [[x for x in segments(k) if _length(x) > 0.05] for k in g.contours]
    polys = [[p for seg in segs for p in _points(seg)[:-1]] + [segs[0][0]] for segs in contours]
    corners = []
    for own, segs in enumerate(contours):
        n = len(segs)
        turn, hidden = [], []
        for i in range(n):  # corner i: between segment i and the next one
            d, e = _dir(segs[i], True), _dir(segs[(i + 1) % n], False)
            a = math.atan2(d[0] * e[1] - d[1] * e[0], d[0] * e[0] + d[1] * e[1])
            turn.append(-a if a < -math.radians(16) else 0.0)  # a right turn sticks out
            hidden.append(bool(turn[-1]) and _covered(polys, own, segs[i][-1], d, e))
        corners.append((turn, hidden))
    # a covered corner comes to light when the corner beside it, of the stroke that covers it, is rounded
    bare = [(own, segs[i][-1]) for own, segs in enumerate(contours) for i in range(len(segs)) if corners[own][0][i] and not corners[own][1][i]]
    for own, segs in enumerate(contours):
        n = len(segs)
        turn, hidden = corners[own]
        hidden = [z and not any(k != own and math.dist(segs[i][-1], q) < r * 0.8 for k, q in bare) for i, z in enumerate(hidden)]
        cut = [[0.0, 0.0] for _ in segs]
        cap: dict[int, tuple] = {}  # segment that is the flat end of a stroke -> (extreme point, its direction)
        for i in sorted(range(n), key=lambda i: _length(segs[i])):  # the shortest sides first: in a block they are the ends
            seg = segs[i]
            a, b = (i - 1) % n, i  # its two corners
            if a in cap or (i + 1) % n in cap:
                continue
            if n < 3 or len(seg) != 2 or not (turn[a] and turn[b]) or hidden[a] or hidden[b]:
                continue
            d, e = _dir(segs[a], True), _dir(segs[(i + 1) % n], False)  # up one side, down the other
            if d[0] * e[0] + d[1] * e[1] > -math.cos(math.radians(24)):
                continue  # the sides are not parallel: a vertex, not an end
            w = _unit((0, 0), (d[0] - e[0], d[1] - e[1]))  # the way the stroke runs
            across = (w[1], -w[0])
            p, q = seg
            t = abs((q[0] - p[0]) * across[0] + (q[1] - p[1]) * across[1]) / 2
            if t > r * 1.45:
                continue
            f = _dir(seg, False)
            rise = abs(w[0] * -f[1] + w[1] * f[0])  # cosine between the stroke and the normal of its cut
            m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
            c = (m[0] - w[0] * t / rise, m[1] - w[1] * t / rise)
            along = lambda z: (z[0] - c[0]) * w[0] + (z[1] - c[1]) * w[1]  # noqa: E731
            la, lb = along(p), along(q)
            if la <= 0 or lb <= 0 or la > _length(segs[a]) * 0.98 or lb > _length(segs[(i + 1) % n]) * 0.98:
                continue
            cut[a][1], cut[(i + 1) % n][0] = la, lb
            cap[i] = ((c[0] + w[0] * t, c[1] + w[1] * t), across)
        for i in range(n):  # the corner between two strokes, or of a flat vertex
            j = (i + 1) % n
            if turn[i] and not hidden[i] and i not in cap and j not in cap:
                cut[i][1] = cut[j][0] = r * math.tan(min(turn[i], math.radians(150)) / 2)
        for i, seg in enumerate(segs):  # two corners on a short segment share it
            total, have = sum(cut[i]), _length(seg) * 0.999
            if total > have and i not in cap:
                cut[i] = [c * have / total for c in cut[i]]
        for i in range(n):  # the shorter side of a corner decides for both
            j = (i + 1) % n
            if turn[i] and not hidden[i] and i not in cap and j not in cap:
                cut[i][1] = cut[j][0] = min(cut[i][1], cut[j][0])
        ends = {i: _trim(seg, *cut[i]) if any(cut[i]) else tuple(seg) for i, seg in enumerate(segs) if i not in cap}
        order = [i for i in range(n) if i not in cap]
        new = [("M", ends[order[0]][0])]
        for k, i in enumerate(order):
            seg, j = ends[i], order[(k + 1) % len(order)]
            if math.dist(seg[0], seg[-1]) > 0.02:
                new.append(("L", seg[1]) if len(seg) == 2 else ("C", *seg[1:]))
            p, q = seg[-1], ends[j][0]
            if math.dist(p, q) <= 0.02:
                continue
            dp, dq = _dir(seg, True), _dir(ends[j], False)
            if j != (i + 1) % n:  # a cap lies between them
                top, way = cap[(i + 1) % n]
                new += _arc(p, dp, top, way) + _arc(top, way, q, dq)
            else:
                new += _arc(p, dp, q, dq)
        new.append(("Z",))
        out.contours.append(new)
    return out
