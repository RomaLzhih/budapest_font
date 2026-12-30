"""Kit of Grand Mono Budapest: a round cutter, the numbers of each style, and the parts of its letters.

Letters like those a machine cuts into the number plate of a hotel room. One
bit draws every stroke, so level and upright strokes are almost equally thick.
There are no serifs, the rounds lean towards a square, and arms run out level.

The recipes cut every stroke flat at its end. bit.py rounds the ends and the
outer corners afterwards, the way a turning bit leaves them.
"""

from __future__ import annotations

from grandmono.edges import Node, Tool, edge, inner_square, outline, reverse, root
from grandmono.metrics import StyleConfig

SQUARE = 1.30  # squareness of the round letters


class Cutter(Tool):
    """The numbers of one Budapest style, and the strokes they make."""

    square = SQUARE

    def __init__(self, s: StyleConfig):
        super().__init__(s)
        # Left edges inside the cell; the right ones mirror them.
        self.stem_x = self.pick(60.0, 50.0)
        self.round_x = self.pick(46.0, 38.0)
        self.m_x = self.pick(44.0, 36.0)
        self.v_x = self.pick(48.0, 42.0)  # tops of v, y, A, V, X, Y
        self.w_x = self.pick(42.0, 36.0)
        self.z_x = self.pick(62.0, 55.0)
        # Diagonals: the main and the secondary stroke, and the flat where two of them meet.
        self.thick, self.thin = self.v * 0.97, self.v * 0.93
        self.flat = self.pick(88.0, 114.0)

    # ---- straight strokes ----------------------------------------------

    def stem(self, g, xl, xr, y0, y1) -> None:
        g.rect(xl, y0, xr, y1)

    def bar(self, g, x0, x1, y0, y1) -> None:
        g.rect(x0, y0, x1, y1)

    # ---- ends of curved strokes ----------------------------------------

    def end(self, where: str, x: float, y: float, start: bool, scale: float = 1.0) -> tuple[Node, Node]:
        """(outer, inner) node of a curved stroke's end, cut upright at x with its middle at y.

        where: "tr", "tl", "br" or "bl", the corner of the letter the end sits in. start: the
        stroke begins here rather than ends.
        """
        half = self.h * 0.526 * scale  # half the height of the cut
        if where[0] == "t":
            nodes = ((half, -26.0), (-half, -36.0))
        else:
            nodes = ((-half, 26.0), (half, 36.0))
        out = []
        for dy, a in nodes:
            a = a if where[1] == "r" else 180 - a
            out.append((x, y + dy, a + 180 if start else a))
        return out[0], out[1]

    def tip(self, where: str, x: float, y: float, start: bool = False, drop: float = 8.0, lean: float = 6.0, h=None) -> tuple[Node, Node]:
        """(outer, inner) node of an arm that runs out level and is cut upright at x.

        y: the top (or the bottom) of the round the arm belongs to. drop: how far its end stays inside of that.
        """
        h, up = self.h if h is None else h, where[0] == "t"
        out = []
        for d, share in ((drop, 1.0), (drop + h, 0.7)):
            a = (-lean if up else lean) * share
            a = a if where[1] == "r" else 180 - a
            out.append((x, y - d if up else y + d, a + 180 if start else a))
        return out[0], out[1]

    # ---- rounds --------------------------------------------------------

    def oval(self, g, xl, xr, y0, y1, square=SQUARE, hole=False) -> None:
        cx, cy = (xl + xr) / 2, (y0 + y1) / 2
        nodes = [(cx, y1, 0), (xr, cy, -90), (cx, y0, 180), (xl, cy, 90), (cx, y1, 0)]
        outline(g, nodes[0][:2], edge(nodes, square), hole)

    def ring(self, g, xl, xr, y0, y1, v=None, h=None) -> None:
        v, h = self.v if v is None else v, self.h if h is None else h
        cx, cy = (xl + xr) / 2, (y0 + y1) / 2
        self.oval(g, xl, xr, y0, y1)
        inner = inner_square((cx, y1, 0), (xr, cy, -90), (cx, y1 - h, 0), (xr - v, cy, -90), SQUARE, (v + h) / 2)
        self.oval(g, xl + v, xr - v, y0 + h, y1 - h, inner, True)

    def half_ring(self, g, xs, xm, xr, y0, y1, v, h) -> None:
        """Closed bowl of B D P R: level from xs to xm, then half a round out to xr."""
        m = (y0 + y1) / 2
        k = inner_square((xm, y1, 0), (xr, m, -90), (xm, y1 - h, 0), (xr - v, m, -90), SQUARE, (v + h) / 2 * 1.02)
        outer = edge([(xs, y1, 0), (xm, y1, 0), (xr, m, -90), (xm, y0, 180), (xs, y0, 180)], SQUARE)
        nodes = [(xs, y1 - h, 0), (xm, y1 - h, 0), (xr - v, m, -90), (xm, y0 + h, 180), (xs, y0 + h, 180)]
        i0, inner = reverse((nodes[0][:2], edge(nodes, k)))
        outline(g, (xs, y1), outer + [("L", i0)] + inner)

    # ---- parts of letters ----------------------------------------------

    def arch(self, g, xs, xr, v=None, h=None, spring=196.0, joint=44.0, turned=False, foot=None) -> None:
        """Arch from the edge xs of a stem to an upright that ends at xr, with that upright.

        joint: how far below the x-height the arch leaves the stem. turned: rotated by 180 degrees, for u.
        foot: what the upright runs into, its right and its left edge, in place of the line.
        """
        v, h = self.v if v is None else v, self.h if h is None else h
        top, xi, xh = self.xh + self.ov * 0.6, xr - v, self.xh
        low = joint + h * (1.26 if self.s.is_italic else 1.12)  # hardly thinner where it leaves the stem; the slant takes a tenth
        y, (right, left) = top - spring, foot or ([(xr, 0, -90)], [(xi, 0, -90)])
        one = [root((xs, xh - joint, 47)), (xs, xh - joint, 47), (xs + (xr - xs) * 0.57, top, 0), (xr, y, -90), *right]
        two = [root((xs, xh - low, 60)), (xs, xh - low, 60), (xs + (xi - xs) * 0.53, top - h, 0), (xi, y - 8, -90), *left]
        if turned:
            one, two = ([(self.W - px, xh - py, a + 180) for px, py, a in nodes] for nodes in (one, two))
        self.band(g, one, two, fit=[(2, 2, (v + h) / 2 * 1.03)])

    def bowl(self, g, xs, xr, y0=0.0, y1=None) -> None:
        """Bowl of b d p q from the stem edge xs out to xr, on either side."""
        y1 = self.xh if y1 is None else y1
        v, h, ov = self.v * 0.99, self.h, self.ov
        m, side = (y0 + y1) / 2, 1 if xr > xs else -1
        jo, ji = 42.0, 42.0 + h * 1.10
        face = lambda a: a if side > 0 else 180 - a  # noqa: E731
        xi = xr - side * v
        xo, xn = xs + (xr - xs) * 0.54, xs + (xi - xs) * 0.51
        one = [
            root((xs, y1 - jo, face(46))), (xs, y1 - jo, face(46)), (xo, y1 + ov, face(0)), (xr, m, -90),
            (xo, y0 - ov, face(180)), (xs, y0 + jo, face(134)), root((xs, y0 + jo, face(134)), 1),
        ]
        two = [
            root((xs, y1 - ji, face(59))), (xs, y1 - ji, face(59)), (xn, y1 + ov - h, face(0)), (xi, m, -90),
            (xn, y0 - ov + h, face(180)), (xs, y0 + ji, face(121)), root((xs, y0 + ji, face(121)), 1),
        ]
        t = (v + h) / 2 * 1.02
        self.band(g, one, two, fit=[(2, 2, t), (3, 3, t)])
