"""Central European (Hungarian/Czech/Polish/German/French) Latin-1/Latin-Ext
and common coding/typographic symbols for Grand Mono.
"""

from __future__ import annotations

from grandmono.clipping import level_crossings
from grandmono.drawing import GlyphCanvas
from grandmono.edges import Tool, level_width
from grandmono.metrics import StyleConfig


def mark_center(s: StyleConfig, is_upper: bool) -> float:
    """Middle of a mark above a letter: letters of the italic lean, so their tops stand further right."""
    return s.cx + (0.0 if not s.is_italic else 34.0 if is_upper else 24.0)


def _build_accent(kind: str, s: StyleConfig, is_upper: bool, cx: float) -> GlyphCanvas:
    """Create a diacritic mark positioned cleanly above xh or cap, its middle at cx."""
    g = GlyphCanvas(s.advance)
    k = s.advance / 600.0  # wide marks stretch with the cell
    y0 = (s.cap_height + 46.0) if is_upper else (s.x_height + 54.0)
    h = s.h_stem * 0.88
    v = s.v_stem * 0.78
    # Keep uppercase accents safely below ascender (880)
    top_h = 104.0 if is_upper else 128.0
    dot_r = 48.0 if not s.is_bold else 58.0

    if kind == "acute":
        g.polygon([
            (cx - 30, y0), (cx + 16, y0),
            (cx + 84, y0 + top_h), (cx + 14, y0 + top_h),
        ])
    elif kind == "grave":
        g.polygon([
            (cx - 16, y0), (cx + 30, y0),
            (cx - 14, y0 + top_h), (cx - 84, y0 + top_h),
        ])
    elif kind == "hungarumlaut":
        # Signature Hungarian double acute (ő / ű / Ő / Ű)!
        for dx in (-68 * k, 56 * k):
            g.polygon([
                (cx + dx - 22, y0), (cx + dx + 18, y0),
                (cx + dx + 74, y0 + top_h), (cx + dx + 14, y0 + top_h),
            ])
    elif kind == "dieresis":
        dy = y0 + dot_r + 4
        g.dot_oval(cx - 98 * k, dy, r=dot_r)
        g.dot_oval(cx + 98 * k, dy, r=dot_r)
    elif kind == "circumflex":
        g.strokes([
            ((cx - 108 * k, y0 + 10), (cx, y0 + top_h - 6)),
            ((cx + 108 * k, y0 + 10), (cx, y0 + top_h - 6)),
        ], h * 0.85)
    elif kind == "caron":
        g.strokes([
            ((cx - 104 * k, y0 + top_h - 6), (cx, y0 + 10)),
            ((cx + 104 * k, y0 + top_h - 6), (cx, y0 + 10)),
        ], h * 0.85)
    elif kind == "tilde":
        g.stroke_cubic_chain(
            [((cx - 122 * k, y0 + 26), (cx - 48 * k, y0 + top_h + 18), (cx + 48 * k, y0 - 16), (cx + 122 * k, y0 + top_h - 24))],
            v * 0.78, h * 0.90, start_cap="soft", end_cap="soft",
        )
    elif kind == "macron":
        g.rect(cx - 120 * k, y0 + 20, cx + 120 * k, y0 + 20 + h * 0.85)
    elif kind == "breve":
        g.stroke_arc(cx, y0 + 78, 92 * k, 62, 195, 345, v * 0.78, h * 0.85, start_cap="soft", end_cap="soft")
    elif kind == "ring":
        rr = 56.0 if is_upper else 64.0
        g.ring(cx, y0 + rr - 6, rr, rr, h * 0.56, h * 0.56, k=0.56)
    elif kind == "dotaccent":
        g.dot_oval(cx, y0 + dot_r + 6, r=dot_r)
    elif kind == "cedilla":
        # Below baseline
        cx_b = s.cx - (26.0 if s.is_italic else 0.0)
        g.stroke_cubic_chain(
            [
                ((cx_b + 8, 8), (cx_b - 4, -52), (cx_b + 58, -68), (cx_b + 56, -126)),
                ((cx_b + 56, -126), (cx_b + 54, -182), (cx_b - 22, -196), (cx_b - 70, -168)),
            ],
            v * 0.64, h * 0.78, start_cap="butt", end_cap="soft",
        )
    return g


# How far left of a letter's right end the ogonek leaves its foot.
_OGONEK = {"A": 62.0, "a": 62.0, "E": 90.0, "e": 80.0}


def _ogonek(s: StyleConfig, letter: str, base: GlyphCanvas) -> GlyphCanvas:
    """A hook that grows out of the foot the letter stands on at its right."""
    g = GlyphCanvas(s.advance)
    x = level_crossings(base, 24.0)[-1] - _OGONEK[letter]
    g.stroke_cubic_chain(
        [((x, 30), (x - 38, -62), (x - 20, -148), (x + 62, -162))],
        s.v_stem * 0.50, s.h_stem * 0.69, start_cap="butt", end_cap="soft",
    )
    return g


def caron_center(s: StyleConfig, d: GlyphCanvas) -> float:
    """Middle of the caron over d: far enough to the left to stay clear of the ascender."""
    return level_crossings(d, s.x_height + 172.0)[0] - 168.0


def _t_caron(s: StyleConfig, t: GlyphCanvas) -> GlyphCanvas:
    """The caron of t: a stroke beside the stem, as Czech typography writes it."""
    g = GlyphCanvas(s.advance)
    x = level_crossings(t, 640.0)[-1] + (76.0 if not s.is_italic else 60.0)
    g.polygon([(x, 604), (x + 40, 604), (x + (92 if not s.is_bold else 104), 788), (x + 6, 788)])
    return g


# (codepoint, glyph_name, base_glyph_name, accent_kind, is_upper)
DIACRITIC_SPECS: list[tuple[int, str, str, str, bool]] = [
    # Latin-1 Uppercase
    (0x00C0, "Agrave", "A", "grave", True),
    (0x00C1, "Aacute", "A", "acute", True),
    (0x00C2, "Acircumflex", "A", "circumflex", True),
    (0x00C3, "Atilde", "A", "tilde", True),
    (0x00C4, "Adieresis", "A", "dieresis", True),
    (0x00C5, "Aring", "A", "ring", True),
    (0x00C7, "Ccedilla", "C", "cedilla", True),
    (0x00C8, "Egrave", "E", "grave", True),
    (0x00C9, "Eacute", "E", "acute", True),
    (0x00CA, "Ecircumflex", "E", "circumflex", True),
    (0x00CB, "Edieresis", "E", "dieresis", True),
    (0x00CC, "Igrave", "I", "grave", True),
    (0x00CD, "Iacute", "I", "acute", True),
    (0x00CE, "Icircumflex", "I", "circumflex", True),
    (0x00CF, "Idieresis", "I", "dieresis", True),
    (0x00D1, "Ntilde", "N", "tilde", True),
    (0x00D2, "Ograve", "O", "grave", True),
    (0x00D3, "Oacute", "O", "acute", True),
    (0x00D4, "Ocircumflex", "O", "circumflex", True),
    (0x00D5, "Otilde", "O", "tilde", True),
    (0x00D6, "Odieresis", "O", "dieresis", True),
    (0x00D9, "Ugrave", "U", "grave", True),
    (0x00DA, "Uacute", "U", "acute", True),
    (0x00DB, "Ucircumflex", "U", "circumflex", True),
    (0x00DC, "Udieresis", "U", "dieresis", True),
    (0x00DD, "Yacute", "Y", "acute", True),
    # Latin-1 Lowercase
    (0x00E0, "agrave", "a", "grave", False),
    (0x00E1, "aacute", "a", "acute", False),
    (0x00E2, "acircumflex", "a", "circumflex", False),
    (0x00E3, "atilde", "a", "tilde", False),
    (0x00E4, "adieresis", "a", "dieresis", False),
    (0x00E5, "aring", "a", "ring", False),
    (0x00E7, "ccedilla", "c", "cedilla", False),
    (0x00E8, "egrave", "e", "grave", False),
    (0x00E9, "eacute", "e", "acute", False),
    (0x00EA, "ecircumflex", "e", "circumflex", False),
    (0x00EB, "edieresis", "e", "dieresis", False),
    (0x00EC, "igrave", "dotlessi", "grave", False),
    (0x00ED, "iacute", "dotlessi", "acute", False),
    (0x00EE, "icircumflex", "dotlessi", "circumflex", False),
    (0x00EF, "idieresis", "dotlessi", "dieresis", False),
    (0x00F1, "ntilde", "n", "tilde", False),
    (0x00F2, "ograve", "o", "grave", False),
    (0x00F3, "oacute", "o", "acute", False),
    (0x00F4, "ocircumflex", "o", "circumflex", False),
    (0x00F5, "otilde", "o", "tilde", False),
    (0x00F6, "odieresis", "o", "dieresis", False),
    (0x00F9, "ugrave", "u", "grave", False),
    (0x00FA, "uacute", "u", "acute", False),
    (0x00FB, "ucircumflex", "u", "circumflex", False),
    (0x00FC, "udieresis", "u", "dieresis", False),
    (0x00FD, "yacute", "y", "acute", False),
    (0x00FF, "ydieresis", "y", "dieresis", False),
    # Central European (Hungarian, Czech, Slovak, Polish, Romanian, Baltic)
    (0x0100, "Amacron", "A", "macron", True),
    (0x0101, "amacron", "a", "macron", False),
    (0x0102, "Abreve", "A", "breve", True),
    (0x0103, "abreve", "a", "breve", False),
    (0x0104, "Aogonek", "A", "ogonek", True),
    (0x0105, "aogonek", "a", "ogonek", False),
    (0x0106, "Cacute", "C", "acute", True),
    (0x0107, "cacute", "c", "acute", False),
    (0x010C, "Ccaron", "C", "caron", True),
    (0x010D, "ccaron", "c", "caron", False),
    (0x010E, "Dcaron", "D", "caron", True),
    (0x010F, "dcaron", "d", "caron", False),
    (0x0112, "Emacron", "E", "macron", True),
    (0x0113, "emacron", "e", "macron", False),
    (0x0118, "Eogonek", "E", "ogonek", True),
    (0x0119, "eogonek", "e", "ogonek", False),
    (0x011A, "Ecaron", "E", "caron", True),
    (0x011B, "ecaron", "e", "caron", False),
    (0x011E, "Gbreve", "G", "breve", True),
    (0x011F, "gbreve", "g", "breve", False),
    (0x012A, "Imacron", "I", "macron", True),
    (0x012B, "imacron", "dotlessi", "macron", False),
    (0x0130, "Idotaccent", "I", "dotaccent", True),
    (0x0143, "Nacute", "N", "acute", True),
    (0x0144, "nacute", "n", "acute", False),
    (0x0147, "Ncaron", "N", "caron", True),
    (0x0148, "ncaron", "n", "caron", False),
    (0x014C, "Omacron", "O", "macron", True),
    (0x014D, "omacron", "o", "macron", False),
    (0x0150, "Ohungarumlaut", "O", "hungarumlaut", True),
    (0x0151, "ohungarumlaut", "o", "hungarumlaut", False),
    (0x0154, "Racute", "R", "acute", True),
    (0x0155, "racute", "r", "acute", False),
    (0x0158, "Rcaron", "R", "caron", True),
    (0x0159, "rcaron", "r", "caron", False),
    (0x015A, "Sacute", "S", "acute", True),
    (0x015B, "sacute", "s", "acute", False),
    (0x015E, "Scedilla", "S", "cedilla", True),
    (0x015F, "scedilla", "s", "cedilla", False),
    (0x0160, "Scaron", "S", "caron", True),
    (0x0161, "scaron", "s", "caron", False),
    (0x0162, "Tcedilla", "T", "cedilla", True),
    (0x0163, "tcedilla", "t", "cedilla", False),
    (0x0164, "Tcaron", "T", "caron", True),
    (0x0165, "tcaron", "t", "caron", False),
    (0x016A, "Umacron", "U", "macron", True),
    (0x016B, "umacron", "u", "macron", False),
    (0x016E, "Uring", "U", "ring", True),
    (0x016F, "uring", "u", "ring", False),
    (0x0170, "Uhungarumlaut", "U", "hungarumlaut", True),
    (0x0171, "uhungarumlaut", "u", "hungarumlaut", False),
    (0x0178, "Ydieresis", "Y", "dieresis", True),
    (0x0179, "Zacute", "Z", "acute", True),
    (0x017A, "zacute", "z", "acute", False),
    (0x017B, "Zdotaccent", "Z", "dotaccent", True),
    (0x017C, "zdotaccent", "z", "dotaccent", False),
    (0x017D, "Zcaron", "Z", "caron", True),
    (0x017E, "zcaron", "z", "caron", False),
]


def section(p: Tool) -> GlyphCanvas:
    """The section sign: two S's hooked into each other, one stroke and the same stroke turned upside down."""
    g, c, w, t = p.canvas(), p.c, p.v * p.pick(0.80, 0.70), p.h * p.pick(0.82, 0.70)
    p.trace(g, [
        (c + 153, 636, 152, t), (c + 5, 734 - t / 2, 180, t), (c - 162, 590, -90, w), (c, 456, -20, w),
        (c + 162, 322, -90, w), (c, 164, 160, w),
    ], cut_start=True)
    turned = g.copy()
    turned.rotate(180, c, 310)
    g.merge(turned)
    return g


def or_equal(p: Tool, cells: int = 1) -> tuple[GlyphCanvas, GlyphCanvas]:
    """Less-or-equal and greater-or-equal, or the ligatures <= and >= if two cells wide.

    A gap stays open between the angle and its bar.
    """
    s = p.s
    W, t, bar, gap = p.W * cells, p.h * 0.96, p.h * 0.95, 48.0
    half = (p.W / 2 - s.lsb - 24) if cells == 1 else 270.0 * p.W / 600
    low, high = s.op_mid - p.pick(280.0, 300.0), s.op_mid + p.pick(280.0, 300.0)
    middle, rise = (low + bar + gap + high) / 2, 170.0
    for _ in range(6):  # half the height between the middles of the strokes; how thick they are upright depends on their slope
        rise = high - middle - level_width((0, 0), (rise, 2 * half), t) / 2
    out = []
    for side in (-1, 1):  # the side the tip points to
        g, x, tip = p.canvas(), W / 2 - side * half, W / 2 + side * half
        g.strokes([((x, middle + rise), (tip, middle)), ((x, middle - rise), (tip, middle))], t)
        g.rect(W / 2 - half, low, W / 2 + half, low + bar)
        g.translate(p.W - W, 0.0)
        out.append(g)
    return out[0], out[1]


def build_latin_ext_and_symbols(
    p: Tool,
    base_glyphs: dict[str, GlyphCanvas],
) -> tuple[dict[str, GlyphCanvas], dict[int, str]]:
    """Latin-1, Central European Latin-Ext, and typographic/coding symbols, made of a member's own letters.

    The dotless i and the sharp s come with the letters.
    """
    s = p.s
    glyphs: dict[str, GlyphCanvas] = {}
    cmap: dict[int, str] = {}

    v = s.v_stem
    h = s.h_stem
    cap = float(s.cap_height)
    xh = float(s.x_height)
    L = s.left
    R = s.right
    cx = s.cx
    om = s.op_mid
    dot_r = 62.0 if not s.is_bold else 74.0
    k = s.advance / 600.0  # wide symbols stretch with the cell

    # Non-breaking space (U+00A0)
    glyphs["nbspace"] = GlyphCanvas(s.advance)
    cmap[0x00A0] = "nbspace"

    cmap[0x0131] = "dotlessi"
    cmap[0x00DF] = "germandbls"

    for cp, name, base_name, acc_kind, is_upper in DIACRITIC_SPECS:
        base = base_glyphs[base_name]
        g = base.copy()
        if name == "tcaron":
            g.merge(_t_caron(s, base))
        elif acc_kind == "ogonek":
            g.merge(_ogonek(s, base_name, base))
        else:
            g.merge(_build_accent(acc_kind, s, is_upper, caron_center(s, base) if name == "dcaron" else mark_center(s, is_upper)))
        glyphs[name] = g
        cmap[cp] = name

    # Special Latin letters: Ø ø, Ł ł, Đ đ
    for cp, name, base_name in (
        (0x00D8, "Oslash", "O"),
        (0x00F8, "oslash", "o"),
    ):
        g = base_glyphs[base_name].copy()
        top_y = cap + 35 if base_name == "O" else xh + 35
        g.diag_bar(L + 16, -35, R - 16, top_y, h * 0.92)
        glyphs[name] = g
        cmap[cp] = name

    # Bars through a stem, wherever the member puts it: how far they reach to its left and its right.
    # In the italic the one of l lies lower, clear of the loop of Budapest, which leaves the stem at 486.
    for cp, name, base_name, y, left, right, slope in (
        (0x0141, "Lslash", "L", 320.0, 44.0, 220.0, 0.45),
        (0x0142, "lslash", "l", 340.0 if s.is_italic else 390.0, 118.0, 118.0, 0.45),
        (0x0110, "Dcroat", "D", cap * 0.50, 48.0, 68.0, 0.0),
        (0x0111, "dcroat", "d", s.x_height + 110.0, 112.0, 50.0, 0.0),
    ):
        g = base_glyphs[base_name].copy()
        x0, x1 = level_crossings(g, y)[:2]
        a, b, mid, t = max(12.0, x0 - left), min(s.advance - 8.0, x1 + right), (x0 + x1) / 2, h * (0.90 if not s.is_bold else 0.78)
        if slope:
            g.capsule((a, y + (a - mid) * slope), (b, y + (b - mid) * slope), t, cap="soft")
        else:
            g.rect(a, y - t / 2, b, y + t / 2)
        glyphs[name] = g
        cmap[cp] = name

    # ---------------- Typographic & Coding Symbols ----------------

    # Degree ° (U+00B0)
    g = GlyphCanvas(s.advance)
    g.ring(cx, 620, 96, 96, h * 0.72, h * 0.72, k=0.56)
    glyphs["degree"] = g
    cmap[0x00B0] = "degree"

    # Middle dot · (U+00B7) & Bullet • (U+2022)
    g = GlyphCanvas(s.advance)
    g.dot_oval(cx, om, r=dot_r)
    glyphs["periodcentered"] = g
    cmap[0x00B7] = "periodcentered"

    g = GlyphCanvas(s.advance)
    g.oval(cx, om, 88 if not s.is_bold else 102, 88 if not s.is_bold else 102, k=0.56)
    glyphs["bullet"] = g
    cmap[0x2022] = "bullet"

    # En-dash – (U+2013) and Em-dash — (U+2014)
    g = GlyphCanvas(s.advance)
    g.rect(48, om - h * 0.45, s.advance - 48, om + h * 0.45)
    glyphs["endash"] = g
    cmap[0x2013] = "endash"

    g = GlyphCanvas(s.advance)
    g.rect(0, om - h * 0.45, s.advance, om + h * 0.45)
    glyphs["emdash"] = g
    cmap[0x2014] = "emdash"

    # Ellipsis … (U+2026)
    g = GlyphCanvas(s.advance)
    er = 48.0 if not s.is_bold else 56.0
    for dx in (-186 * k, 0, 186 * k):
        g.dot_oval(cx + dx, 64, r=er)
    glyphs["ellipsis"] = g
    cmap[0x2026] = "ellipsis"

    # Smart curly quotes ‘ ’ “ ”
    g = GlyphCanvas(s.advance)
    g.dot_oval(cx - 8, 608, r=dot_r * 0.92)
    g.stroke_cubic_chain([((cx - 24, 622), (cx - 28, 690), (cx + 10, 756), (cx + 58, 782))], v * 0.60, h * 0.72, end_cap="soft")
    glyphs["quoteleft"] = g
    cmap[0x2018] = "quoteleft"

    g = GlyphCanvas(s.advance)
    g.dot_oval(cx + 8, 704, r=dot_r * 0.92)
    g.stroke_cubic_chain([((cx + 24, 690), (cx + 28, 622), (cx - 10, 556), (cx - 58, 530))], v * 0.60, h * 0.72, end_cap="soft")
    glyphs["quoteright"] = g
    cmap[0x2019] = "quoteright"

    g = GlyphCanvas(s.advance)
    for dx in (-86, 86):
        g.merge(glyphs["quoteleft"], dx=dx)
    glyphs["quotedblleft"] = g
    cmap[0x201C] = "quotedblleft"

    g = GlyphCanvas(s.advance)
    for dx in (-86, 86):
        g.merge(glyphs["quoteright"], dx=dx)
    glyphs["quotedblright"] = g
    cmap[0x201D] = "quotedblright"

    # Guillemets « » (U+00AB, U+00BB)
    for cp, name, sign in ((0x00AB, "guillemotleft", -1), (0x00BB, "guillemotright", 1)):
        g = GlyphCanvas(s.advance)
        for off in (-92 * k, 92 * k):
            tip = cx + off + sign * 66 * k
            back = cx + off - sign * 66 * k
            g.strokes([
                ((back, om + 140), (tip, om)),
                ((back, om - 140), (tip, om)),
            ], h * 0.90)
        glyphs[name] = g
        cmap[cp] = name

    # Euro € (U+20AC)
    g = base_glyphs["C"].copy()
    g.rect(L - 36, cap * 0.56, cx + 115, cap * 0.56 + h * 0.84)
    g.rect(L - 36, cap * 0.36, cx + 95, cap * 0.36 + h * 0.84)
    glyphs["Euro"] = g
    cmap[0x20AC] = "Euro"

    glyphs["section"] = section(p)
    cmap[0x00A7] = "section"

    # Math operators: ± × ÷ ≠ ≤ ≥ ≈ ∞
    g = GlyphCanvas(s.advance)
    g.rect(cx - 178 * k, om + 92 - h * 0.45, cx + 178 * k, om + 92 + h * 0.45)
    g.rect(cx - h * 0.48, om + 92 - 150, cx + h * 0.48, om + 92 + 150)
    g.rect(cx - 178 * k, om - 148 - h * 0.45, cx + 178 * k, om - 148 + h * 0.45)
    glyphs["plusminus"] = g
    cmap[0x00B1] = "plusminus"

    g = GlyphCanvas(s.advance)
    mr = 148.0
    g.capsule((cx - mr, om - mr), (cx + mr, om + mr), h * 0.96, cap="soft")
    g.capsule((cx - mr, om + mr), (cx + mr, om - mr), h * 0.96, cap="soft")
    glyphs["multiply"] = g
    cmap[0x00D7] = "multiply"

    g = GlyphCanvas(s.advance)
    g.rect(L + 16, om - h * 0.46, R - 16, om + h * 0.46)
    g.dot_oval(cx, om + 148, r=dot_r)
    g.dot_oval(cx, om - 148, r=dot_r)
    glyphs["divide"] = g
    cmap[0x00F7] = "divide"

    g = base_glyphs["equal"].copy()
    g.diag_bar(cx - 108, om - 205, cx + 108, om + 205, h * 1.05)
    glyphs["notequal"] = g
    cmap[0x2260] = "notequal"

    glyphs["lessequal"], glyphs["greaterequal"] = or_equal(p)
    cmap[0x2264] = "lessequal"
    cmap[0x2265] = "greaterequal"

    g = GlyphCanvas(s.advance)
    for dy in (-74, 74):
        g.stroke_cubic_chain(
            [((L, om + dy - 26), (L + 90, om + dy + 90), (R - 90, om + dy - 90), (R, om + dy + 26))],
            v * 0.78, h * 0.92, start_cap="soft", end_cap="soft",
        )
    glyphs["approxequal"] = g
    cmap[0x2248] = "approxequal"

    g = GlyphCanvas(s.advance)
    g.ring(cx - 118 * k, om, 126 * k, 118, v * 0.68, h * 0.84, k=0.56)
    g.ring(cx + 118 * k, om, 126 * k, 118, v * 0.68, h * 0.84, k=0.56)
    glyphs["infinity"] = g
    cmap[0x221E] = "infinity"

    # Arrows: ← ↑ → ↓ ↔ ⇒ ⇔ (U+2190..2194, U+21D2, U+21D4)
    g = GlyphCanvas(s.advance)
    g.rect(L + 36, om - h * 0.44, R, om + h * 0.44)
    g.strokes([
        ((L + 168, om + 162), (L + 10, om)),
        ((L + 168, om - 162), (L + 10, om)),
    ], h * 0.96)
    glyphs["arrowleft"] = g
    cmap[0x2190] = "arrowleft"

    g = GlyphCanvas(s.advance)
    g.rect(L, om - h * 0.44, R - 36, om + h * 0.44)
    g.strokes([
        ((R - 168, om + 162), (R - 10, om)),
        ((R - 168, om - 162), (R - 10, om)),
    ], h * 0.96)
    glyphs["arrowright"] = g
    cmap[0x2192] = "arrowright"

    g = GlyphCanvas(s.advance)
    g.rect(cx - h * 0.46, 30, cx + h * 0.46, cap - 40)
    g.strokes([
        ((cx - 155, cap - 185), (cx, cap - 12)),
        ((cx + 155, cap - 185), (cx, cap - 12)),
    ], h * 0.96)
    glyphs["arrowup"] = g
    cmap[0x2191] = "arrowup"

    g = GlyphCanvas(s.advance)
    g.rect(cx - h * 0.46, 40, cx + h * 0.46, cap - 30)
    g.strokes([
        ((cx - 155, 185), (cx, 12)),
        ((cx + 155, 185), (cx, 12)),
    ], h * 0.96)
    glyphs["arrowdown"] = g
    cmap[0x2193] = "arrowdown"

    g = GlyphCanvas(s.advance)
    g.rect(L + 48, om - h * 0.44, R - 48, om + h * 0.44)
    g.strokes([
        ((L + 152, om + 148), (L + 8, om)),
        ((L + 152, om - 148), (L + 8, om)),
    ], h * 0.94)
    g.strokes([
        ((R - 152, om + 148), (R - 8, om)),
        ((R - 152, om - 148), (R - 8, om)),
    ], h * 0.94)
    glyphs["arrowboth"] = g
    cmap[0x2194] = "arrowboth"

    g = GlyphCanvas(s.advance)
    g.rect(L, om + 64 - h * 0.38, R - 95, om + 64 + h * 0.38)
    g.rect(L, om - 64 - h * 0.38, R - 95, om - 64 + h * 0.38)
    g.strokes([
        ((R - 188, om + 178), (R - 8, om)),
        ((R - 188, om - 178), (R - 8, om)),
    ], h * 0.94)
    glyphs["arrowdblright"] = g
    cmap[0x21D2] = "arrowdblright"

    g = GlyphCanvas(s.advance)
    g.rect(L + 90, om + 62 - h * 0.38, R - 90, om + 62 + h * 0.38)
    g.rect(L + 90, om - 62 - h * 0.38, R - 90, om - 62 + h * 0.38)
    g.strokes([
        ((L + 168, om + 166), (L + 8, om)),
        ((L + 168, om - 166), (L + 8, om)),
    ], h * 0.92)
    g.strokes([
        ((R - 168, om + 166), (R - 8, om)),
        ((R - 168, om - 166), (R - 8, om)),
    ], h * 0.92)
    glyphs["arrowdblboth"] = g
    cmap[0x21D4] = "arrowdblboth"

    # Greek λ (U+03BB) and π (U+03C0) — beloved by programmers! Each member draws its own π.
    g = GlyphCanvas(s.advance)
    g.stroke_cubic_chain(
        [((L + 42, cap - 10), (cx - 10, cap + 8), (cx + 12, 460), (R - 18, 0))],
        v * 0.94, h * 0.94, start_cap="soft", end_cap="butt",
    )
    g.diag_bar(cx + 6, 415, L + 22, 0, v * 0.86)
    glyphs["lambda"] = g
    cmap[0x03BB] = "lambda"
    cmap[0x03C0] = "pi"

    return glyphs, cmap
