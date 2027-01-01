"""Where the letters of London, Paris, Milan and Copenhagen stand in their cells.

In a fixed cell a c or a k that is centred by its outermost points looks as if it stood on the
left, because its right side is open, and the gap after it looks wider than the one before.
`settle` measures the white on both sides of a letter and moves the letter a few units towards the
wider one. No outline changes, and in text the gaps between the letters become more even.
"""

from __future__ import annotations

import math

from grandmono.clipping import level_crossings
from grandmono.drawing import GlyphCanvas
from grandmono.glyphs.latin_ext import DIACRITIC_SPECS
from grandmono.metrics import StyleConfig

LOWER, UPPER, FIGURES = "abcdefghijklmnopqrstuvwxyz", "ABCDEFGHIJKLMNOPQRSTUVWXYZ", ("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine")
DEEP = 130.0  # white further than this from the edge of the cell does not belong to the gap (units)
SHARE = 0.5  # how much of the difference is taken out: stems and serifs should not leave their places entirely
FAR, NEAR = 10.0, 3.0  # the longest move, and the shortest one that is worth it
LEVELS = 24
_STROKED = {
    "Lslash": "L", "lslash": "l", "Dcroat": "D", "dcroat": "d", "Oslash": "O", "oslash": "o", "Hbar": "H", "hbar": "h", "Tbar": "T", "tbar": "t",
    "i": "dotlessi", "iogonek": "dotlessi", "uni0237": "j", "jcircumflex": "j", "lacute": "l",
    "uni01D6": "u", "uni01D8": "u", "uni01DA": "u", "uni01DC": "u",
}


def white(g: GlyphCanvas, s: StyleConfig, height: float) -> tuple[float, float]:
    """The mean width of the white left and right of a letter from the baseline up to `height`, along the slant of the style."""
    lean, left, right = math.tan(math.radians(-s.italic_angle)), 0.0, 0.0
    for i in range(LEVELS):
        y = (i + 0.5) * height / LEVELS
        xs, off = level_crossings(g, y), lean * (y - height / 2)
        x0, x1 = (xs[0] - off, xs[-1] - off) if xs else (DEEP, s.advance - DEEP)
        left += min(max(x0, 0.0), DEEP) / LEVELS
        right += min(max(s.advance - x1, 0.0), DEEP) / LEVELS
    return left, right


def shift(g: GlyphCanvas, s: StyleConfig, height: float, room: float | None = None) -> float:
    """How far to the right a letter has to move. room: how close to the edge of its cell that may bring it (32, in Bold 25)."""
    left, right = white(g, s, height)
    x0, _, x1, _ = g.bounds()
    if room is None:
        room = 32.0 if not s.is_bold else 25.0
    dx = max(-FAR, min(FAR, (right - left) / 2 * SHARE))
    dx = max(min(dx, s.advance - room - x1), 0.0) if dx > 0 else min(max(dx, room - x0), 0.0)
    return float(round(dx)) if abs(dx) >= NEAR else 0.0


def settle(glyphs: dict[str, GlyphCanvas], s: StyleConfig, room: float | None = None, aside: float = 0.0, stay: tuple[str, ...] = ()) -> None:
    """Move every letter to where the white on its two sides looks alike, and what carries a mark or a bar along with it.

    aside: how far they all move besides, except those in `stay`. With it Paris brings one edge of its stems close to the border between two columns of pixels at 13 pt.

    Capitals and figures of the italic lean out of their cells already, so they stay where they are.
    """
    base_of = {name: base for _, name, base, _, _ in DIACRITIC_SPECS} | _STROKED
    names = [(n, s.x_height) for n in (*LOWER, "g.ss03", "dotlessi", "thorn", "eng", "eth", "mu")]
    if not s.is_italic:
        names += [(n, s.cap_height) for n in (*UPPER, "Thorn", "Eng")] + [(n, s.fig_height) for n in FIGURES]
    moves = {n: shift(glyphs[n], s, float(height), room) + aside * (n not in stay) for n, height in names if n != "i"}
    moves |= {n: moves[base] for n, base in base_of.items() if base in moves}
    if aside:
        moves |= {n: moves["zero"] for n in ("zero.ss01", "zero.ss02")} | {"germandbls": aside}
    for n, dx in moves.items():
        if dx:
            glyphs[n].translate(dx, 0.0)
