"""Central European (Hungarian/Czech/Polish/German/French) Latin-1/Latin-Ext
and common coding/typographic symbols for Budapest Mono.
"""

from __future__ import annotations

import math

from budapest.drawing import GlyphCanvas
from budapest.metrics import StyleConfig


def _build_accent(kind: str, s: StyleConfig, is_upper: bool) -> GlyphCanvas:
    """Create a Viennese-styled diacritic mark positioned cleanly above xh or cap."""
    g = GlyphCanvas(s.advance)
    cx = s.cx + (34.0 if s.is_italic and is_upper else (24.0 if s.is_italic else 0.0))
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
        for dx in (-68, 56):
            g.polygon([
                (cx + dx - 22, y0), (cx + dx + 18, y0),
                (cx + dx + 74, y0 + top_h), (cx + dx + 14, y0 + top_h),
            ])
    elif kind == "dieresis":
        dy = y0 + dot_r + 4
        g.dot_oval(cx - 98, dy, r=dot_r)
        g.dot_oval(cx + 98, dy, r=dot_r)
    elif kind == "circumflex":
        g.capsule((cx - 108, y0 + 10), (cx, y0 + top_h - 6), h * 0.85, cap="soft")
        g.capsule((cx + 108, y0 + 10), (cx, y0 + top_h - 6), h * 0.85, cap="soft")
    elif kind == "caron":
        g.capsule((cx - 104, y0 + top_h - 6), (cx, y0 + 10), h * 0.85, cap="soft")
        g.capsule((cx + 104, y0 + top_h - 6), (cx, y0 + 10), h * 0.85, cap="soft")
    elif kind == "tilde":
        g.stroke_cubic_chain(
            [((cx - 122, y0 + 26), (cx - 48, y0 + top_h + 18), (cx + 48, y0 - 16), (cx + 122, y0 + top_h - 24))],
            v * 0.78, h * 0.90, start_cap="soft", end_cap="soft",
        )
    elif kind == "macron":
        g.rect(cx - 120, y0 + 20, cx + 120, y0 + 20 + h * 0.85)
    elif kind == "breve":
        g.stroke_arc(cx, y0 + 78, 92, 62, 195, 345, v * 0.78, h * 0.85, start_cap="soft", end_cap="soft")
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
    elif kind == "ogonek":
        cx_b = s.cx + 45
        g.stroke_cubic_chain(
            [((cx_b, 8), (cx_b - 34, -68), (cx_b - 18, -148), (cx_b + 66, -162))],
            v * 0.64, h * 0.78, start_cap="butt", end_cap="soft",
        )
    return g


def _build_dotless_i(base_glyphs: dict[str, GlyphCanvas], s: StyleConfig) -> GlyphCanvas:
    """Build dotless 'ı' matching the active style (upright or cursive)."""
    g = GlyphCanvas(s.advance)
    if s.is_italic:
        g.stroke_catmull(
            [(145, 422), (268, 520), (310, 514), (238, 215), (222, 54), (295, 10), (445, 86)],
            v_stem=s.v_stem, nib_angle_deg=s.nib_angle_deg, thin_stem=s.thin_stem,
            start_cap="round", end_cap="round", taper_start=0.65, taper_end=0.62,
        )
    else:
        v = s.v_stem
        ix = s.cx + 18
        g.rect(ix - v * 0.5, 0, ix + v * 0.5, s.x_height)
        g.wedge_top_left(ix - v * 0.5, s.x_height, 176, drop=78)
        g.flared_serif(ix, 0, v, 214, 206, top=False, tip_h=s.serif_tip_h, flare_h=s.serif_height)
        g.center_x_in_cell()
    return g


# (codepoint, glyph_name, base_glyph_name, accent_kind, is_upper)
_DIACRITIC_SPECS: list[tuple[int, str, str, str, bool]] = [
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


def build_latin_ext_and_symbols(
    s: StyleConfig,
    base_glyphs: dict[str, GlyphCanvas],
) -> tuple[dict[str, GlyphCanvas], dict[int, str]]:
    """Build Latin-1, Central European Latin-Ext, and typographic/coding symbols."""
    glyphs: dict[str, GlyphCanvas] = {}
    cmap: dict[int, str] = {}

    v = s.v_stem
    h = s.h_stem
    cap = float(s.cap_height)
    xh = float(s.x_height)
    ov = float(s.overshoot)
    L = s.left
    R = s.right
    cx = s.cx
    om = s.op_mid
    dot_r = 62.0 if not s.is_bold else 74.0

    # Non-breaking space (U+00A0)
    glyphs["nbspace"] = GlyphCanvas(s.advance)
    cmap[0x00A0] = "nbspace"

    # Dotless i (U+0131)
    dotlessi = _build_dotless_i(base_glyphs, s)
    glyphs["dotlessi"] = dotlessi
    cmap[0x0131] = "dotlessi"

    # Compose all diacritic letters cleanly
    lookup = dict(base_glyphs)
    lookup["dotlessi"] = dotlessi
    for cp, name, base_name, acc_kind, is_upper in _DIACRITIC_SPECS:
        if base_name not in lookup:
            continue
        g = lookup[base_name].copy()
        acc = _build_accent(acc_kind, s, is_upper)
        g.merge(acc)
        glyphs[name] = g
        cmap[cp] = name

    # Special Latin letters: Ø ø, Ł ł, Đ đ, ß
    for cp, name, base_name in (
        (0x00D8, "Oslash", "O"),
        (0x00F8, "oslash", "o"),
    ):
        g = base_glyphs[base_name].copy()
        top_y = cap + 35 if base_name == "O" else xh + 35
        g.diag_bar(L + 16, -35, R - 16, top_y, h * 0.92)
        glyphs[name] = g
        cmap[cp] = name

    for cp, name, base_name, y_mid in (
        (0x0141, "Lslash", "L", 355.0),
        (0x0142, "lslash", "l", 420.0),
    ):
        g = base_glyphs[base_name].copy()
        g.capsule((L + 20, y_mid - 75), (R - 140, y_mid + 75), h * 0.85, cap="soft")
        glyphs[name] = g
        cmap[cp] = name

    for cp, name, base_name, y_mid in (
        (0x0110, "Dcroat", "D", cap * 0.50),
        (0x0111, "dcroat", "d", 650.0),
    ):
        g = base_glyphs[base_name].copy()
        if base_name == "D":
            g.rect(L - 42, y_mid - h * 0.45, L + 160, y_mid + h * 0.45)
        else:
            g.rect(R - 165, y_mid - h * 0.45, R + 32, y_mid + h * 0.45)
        glyphs[name] = g
        cmap[cp] = name

    # German Eszett ß (U+00DF)
    g = GlyphCanvas(s.advance)
    g.stroke_cubic_chain(
        [
            ((L + 16, 0), (L + 16, 360), (L + 16, 560), (L + 16, 665)),
            ((L + 16, 665), (L + 16, 785), (cx + 120, 795), (R - 22, 650)),
            ((R - 22, 650), (R - 22, 530), (cx + 25, 455), (cx - 45, 435)),
            ((cx - 45, 435), (cx + 55, 420), (R + 4, 345), (R + 4, 195)),
            ((R + 4, 195), (R + 4, -ov), (cx + 10, -ov), (cx - 56, 20)),
        ],
        v * 0.88, h * 0.94, start_cap="butt", end_cap="soft",
    )
    if s.is_italic:
        g.shear(s.italic_angle, pivot_y=360.0)
    glyphs["germandbls"] = g
    cmap[0x00DF] = "germandbls"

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
    for dx in (-186, 0, 186):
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
        for off in (-92, 92):
            tip = cx + off + sign * 66
            back = cx + off - sign * 66
            g.capsule((back, om + 140), (tip, om), h * 0.90, cap="soft")
            g.capsule((back, om - 140), (tip, om), h * 0.90, cap="soft")
        glyphs[name] = g
        cmap[cp] = name

    # Euro € (U+20AC)
    g = base_glyphs["C"].copy()
    g.rect(L - 36, cap * 0.56, cx + 115, cap * 0.56 + h * 0.84)
    g.rect(L - 36, cap * 0.36, cx + 95, cap * 0.36 + h * 0.84)
    glyphs["Euro"] = g
    cmap[0x20AC] = "Euro"

    # Section § (U+00A7)
    g = GlyphCanvas(s.advance)
    g.stroke_cubic_chain(
        [
            ((R - 44, cap - 75), (R - 80, cap + 10), (L + 40, cap + 10), (L + 42, cap - 115)),
            ((L + 42, cap - 115), (L + 44, 480), (R - 30, 440), (R - 30, 315)),
            ((R - 30, 315), (R - 30, 200), (L + 60, 175), (L + 60, 295)),
            ((L + 60, 295), (L + 60, 405), (R - 60, 405), (R - 60, 270)),
            ((R - 60, 270), (R - 60, 155), (L + 30, 150), (L + 30, 50)),
            ((L + 30, 50), (L + 30, -90), (R - 50, -95), (R - 26, 20)),
        ],
        v * 0.72, h * 0.82, start_cap="soft", end_cap="soft",
    )
    glyphs["section"] = g
    cmap[0x00A7] = "section"

    # Math operators: ± × ÷ ≠ ≤ ≥ ≈ ∞
    g = GlyphCanvas(s.advance)
    g.rect(cx - 178, om + 92 - h * 0.45, cx + 178, om + 92 + h * 0.45)
    g.rect(cx - h * 0.48, om + 92 - 150, cx + h * 0.48, om + 92 + 150)
    g.rect(cx - 178, om - 148 - h * 0.45, cx + 178, om - 148 + h * 0.45)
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

    g = GlyphCanvas(s.advance)
    g.capsule((R - 26, om + 225), (L + 26, om + 55), h * 0.96, cap="soft")
    g.capsule((R - 26, om - 115), (L + 26, om + 55), h * 0.96, cap="soft")
    g.rect(L + 24, om - 205, R - 24, om - 205 + h * 0.95)
    glyphs["lessequal"] = g
    cmap[0x2264] = "lessequal"

    g = GlyphCanvas(s.advance)
    g.capsule((L + 26, om + 225), (R - 26, om + 55), h * 0.96, cap="soft")
    g.capsule((L + 26, om - 115), (R - 26, om + 55), h * 0.96, cap="soft")
    g.rect(L + 24, om - 205, R - 24, om - 205 + h * 0.95)
    glyphs["greaterequal"] = g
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
    g.ring(cx - 118, om, 126, 118, v * 0.68, h * 0.84, k=0.56)
    g.ring(cx + 118, om, 126, 118, v * 0.68, h * 0.84, k=0.56)
    glyphs["infinity"] = g
    cmap[0x221E] = "infinity"

    # Arrows: ← ↑ → ↓ ↔ ⇒ ⇔ (U+2190..2194, U+21D2, U+21D4)
    g = GlyphCanvas(s.advance)
    g.rect(L + 36, om - h * 0.44, R, om + h * 0.44)
    g.capsule((L + 168, om + 162), (L + 10, om), h * 0.96, cap="soft")
    g.capsule((L + 168, om - 162), (L + 10, om), h * 0.96, cap="soft")
    glyphs["arrowleft"] = g
    cmap[0x2190] = "arrowleft"

    g = GlyphCanvas(s.advance)
    g.rect(L, om - h * 0.44, R - 36, om + h * 0.44)
    g.capsule((R - 168, om + 162), (R - 10, om), h * 0.96, cap="soft")
    g.capsule((R - 168, om - 162), (R - 10, om), h * 0.96, cap="soft")
    glyphs["arrowright"] = g
    cmap[0x2192] = "arrowright"

    g = GlyphCanvas(s.advance)
    g.rect(cx - h * 0.46, 30, cx + h * 0.46, cap - 40)
    g.capsule((cx - 155, cap - 185), (cx, cap - 12), h * 0.96, cap="soft")
    g.capsule((cx + 155, cap - 185), (cx, cap - 12), h * 0.96, cap="soft")
    glyphs["arrowup"] = g
    cmap[0x2191] = "arrowup"

    g = GlyphCanvas(s.advance)
    g.rect(cx - h * 0.46, 40, cx + h * 0.46, cap - 30)
    g.capsule((cx - 155, 185), (cx, 12), h * 0.96, cap="soft")
    g.capsule((cx + 155, 185), (cx, 12), h * 0.96, cap="soft")
    glyphs["arrowdown"] = g
    cmap[0x2193] = "arrowdown"

    g = GlyphCanvas(s.advance)
    g.rect(L + 48, om - h * 0.44, R - 48, om + h * 0.44)
    g.capsule((L + 152, om + 148), (L + 8, om), h * 0.94, cap="soft")
    g.capsule((L + 152, om - 148), (L + 8, om), h * 0.94, cap="soft")
    g.capsule((R - 152, om + 148), (R - 8, om), h * 0.94, cap="soft")
    g.capsule((R - 152, om - 148), (R - 8, om), h * 0.94, cap="soft")
    glyphs["arrowboth"] = g
    cmap[0x2194] = "arrowboth"

    g = GlyphCanvas(s.advance)
    g.rect(L, om + 64 - h * 0.38, R - 95, om + 64 + h * 0.38)
    g.rect(L, om - 64 - h * 0.38, R - 95, om - 64 + h * 0.38)
    g.capsule((R - 188, om + 178), (R - 8, om), h * 0.94, cap="soft")
    g.capsule((R - 188, om - 178), (R - 8, om), h * 0.94, cap="soft")
    glyphs["arrowdblright"] = g
    cmap[0x21D2] = "arrowdblright"

    g = GlyphCanvas(s.advance)
    g.rect(L + 90, om + 62 - h * 0.38, R - 90, om + 62 + h * 0.38)
    g.rect(L + 90, om - 62 - h * 0.38, R - 90, om - 62 + h * 0.38)
    g.capsule((L + 168, om + 166), (L + 8, om), h * 0.92, cap="soft")
    g.capsule((L + 168, om - 166), (L + 8, om), h * 0.92, cap="soft")
    g.capsule((R - 168, om + 166), (R - 8, om), h * 0.92, cap="soft")
    g.capsule((R - 168, om - 166), (R - 8, om), h * 0.92, cap="soft")
    glyphs["arrowdblboth"] = g
    cmap[0x21D4] = "arrowdblboth"

    # Greek λ (U+03BB) and π (U+03C0) — beloved by programmers!
    g = GlyphCanvas(s.advance)
    g.stroke_cubic_chain(
        [((L + 42, cap - 10), (cx - 10, cap + 8), (cx + 12, 460), (R - 18, 0))],
        v * 0.94, h * 0.94, start_cap="soft", end_cap="butt",
    )
    g.diag_bar(cx + 6, 415, L + 22, 0, v * 0.86)
    glyphs["lambda"] = g
    cmap[0x03BB] = "lambda"

    g = GlyphCanvas(s.advance)
    g.rect(L - 10, xh - h, R + 10, xh)
    g.rect(L + 58, 0, L + 58 + v * 0.88, xh)
    g.stroke_cubic_chain(
        [((R - 82, xh), (R - 82, 220), (R - 82, 95), (R - 64, 24)),
         ((R - 64, 24), (R - 46, -12), (R - 4, -8), (R + 24, 18))],
        v * 0.88, h * 0.92, end_cap="soft",
    )
    glyphs["pi"] = g
    cmap[0x03C0] = "pi"

    return glyphs, cmap
