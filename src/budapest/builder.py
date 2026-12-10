"""Font compilation pipeline for Budapest Mono (.ttf and .woff2 via fontTools)."""

from __future__ import annotations

import math
from pathlib import Path

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.roundingPen import RoundingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import newTable

from budapest import __version__
from budapest.drawing import GlyphCanvas
from budapest.features import generate_fea
from budapest.glyphs.box_drawing import build_box_drawing_and_powerline
from budapest.glyphs.digits import build_digits
from budapest.glyphs.italic_lower import build_italic_lowercase
from budapest.glyphs.italic_upper import (
    build_italic_digits,
    build_italic_punctuation,
    build_italic_uppercase,
)
from budapest.glyphs.latin_ext import build_latin_ext_and_symbols
from budapest.glyphs.ligatures import build_ligatures
from budapest.glyphs.lowercase import build_lowercase
from budapest.glyphs.punctuation import build_punctuation
from budapest.glyphs.uppercase import build_uppercase
from budapest.metrics import StyleConfig

# Standard printable ASCII codepoint -> glyph name map
ASCII_CMAP: dict[int, str] = {
    0x0020: "space",
    0x0021: "exclam",
    0x0022: "quotedbl",
    0x0023: "numbersign",
    0x0024: "dollar",
    0x0025: "percent",
    0x0026: "ampersand",
    0x0027: "quotesingle",
    0x0028: "parenleft",
    0x0029: "parenright",
    0x002A: "asterisk",
    0x002B: "plus",
    0x002C: "comma",
    0x002D: "hyphen",
    0x002E: "period",
    0x002F: "slash",
    0x0030: "zero",
    0x0031: "one",
    0x0032: "two",
    0x0033: "three",
    0x0034: "four",
    0x0035: "five",
    0x0036: "six",
    0x0037: "seven",
    0x0038: "eight",
    0x0039: "nine",
    0x003A: "colon",
    0x003B: "semicolon",
    0x003C: "less",
    0x003D: "equal",
    0x003E: "greater",
    0x003F: "question",
    0x0040: "at",
    0x005B: "bracketleft",
    0x005C: "backslash",
    0x005D: "bracketright",
    0x005E: "asciicircum",
    0x005F: "underscore",
    0x0060: "grave",
    0x007B: "braceleft",
    0x007C: "bar",
    0x007D: "braceright",
    0x007E: "asciitilde",
}
for _c in range(26):
    ASCII_CMAP[0x0041 + _c] = chr(0x0041 + _c)
    ASCII_CMAP[0x0061 + _c] = chr(0x0061 + _c)


def assemble_glyphs(s: StyleConfig) -> tuple[dict[str, GlyphCanvas], dict[int, str]]:
    """Generate all glyphs and Unicode cmap for one style."""
    if s.design == "beitie":
        from budapest.beitie.assemble import assemble_beitie_glyphs  # imported here: it imports this module

        return assemble_beitie_glyphs(s)

    glyphs: dict[str, GlyphCanvas] = {}
    cmap: dict[int, str] = dict(ASCII_CMAP)

    if s.is_italic:
        glyphs.update(build_italic_punctuation(s))
        glyphs.update(build_italic_uppercase(s))
        glyphs.update(build_italic_lowercase(s))
        glyphs.update(build_italic_digits(s))
    else:
        glyphs.update(build_punctuation(s))
        glyphs.update(build_uppercase(s))
        glyphs.update(build_lowercase(s))
        glyphs.update(build_digits(s))

    # Extended Latin (Hungarian / Central European / Latin-1) & typographic symbols
    ext_glyphs, ext_cmap = build_latin_ext_and_symbols(s, glyphs)
    glyphs.update(ext_glyphs)
    cmap.update(ext_cmap)

    # Box Drawing, Block Elements & Powerline (always upright for seamless tiling)
    box_glyphs, box_cmap = build_box_drawing_and_powerline(s)
    glyphs.update(box_glyphs)
    cmap.update(box_cmap)

    # Programming ligatures
    liga_glyphs = build_ligatures(s, glyphs)
    glyphs.update(liga_glyphs)

    return glyphs, cmap


# Compile at 2x scale (UPM = 2000) for HiDPI/4K TrueType sub-unit curve precision
# while keeping exact integer scaling on 600-unit cells -> 1200-unit advance!
UPM_SCALE = 2


def _canvas_to_ttglyph(canvas: GlyphCanvas, scale: float = UPM_SCALE):
    """Convert a float-precision cubic GlyphCanvas to a HiDPI-smooth TrueType TTGlyph."""
    tt_pen = TTGlyphPen(None)
    round_pen = RoundingPen(tt_pen)
    cu2qu_pen = Cu2QuPen(round_pen, max_err=0.45, reverse_direction=False)
    canvas.draw_to_pen(cu2qu_pen, coord_scale=scale)
    glyph = tt_pen.glyph()
    # Mark overlapping simple contours so every rasterizer renders cleanly
    if glyph.numberOfContours > 1 and hasattr(glyph, "flags") and len(glyph.flags) > 0:
        glyph.flags[0] |= 0x40  # OVERLAP_SIMPLE
    return glyph


# Name table description (name ID 10) of each family member.
_DESCRIPTIONS: dict[str, str] = {
    "original": (
        "A Viennese Engraved Semi-Serif monospace coding typeface with "
        "fountain-pen cursive italic and programming ligatures."
    ),
    "beitie": (
        "Budapest Mono Beitie: a carved-roman monospace coding typeface with "
        "a written cursive italic and programming ligatures."
    ),
}


def build_font(s: StyleConfig, out_ttf: Path, out_woff2: Path | None = None) -> dict:
    """Compile one style of Budapest Mono into TTF (and optionally WOFF2) at 2000 UPM."""
    glyphs, cmap = assemble_glyphs(s)
    sc = UPM_SCALE

    # Stable glyph order: .notdef first, space second, then alphabetical
    glyph_order = [".notdef", "space"] + sorted(
        k for k in glyphs.keys() if k not in (".notdef", "space")
    )

    fb = FontBuilder(s.upm * sc, isTTF=True)
    fb.setupGlyphOrder(glyph_order)
    fb.setupCharacterMap(cmap)

    tt_glyphs = {}
    metrics = {}
    for name in glyph_order:
        canvas = glyphs[name]
        tt_g = _canvas_to_ttglyph(canvas, scale=sc)
        tt_glyphs[name] = tt_g
        b = canvas.bounds()
        lsb = int(round(b[0] * sc)) if b else 0
        if s.design == "beitie" and tt_g.numberOfContours > 0:
            # A renderer shifts the outline by (hmtx lsb - glyf xMin). The line above takes the lsb from
            # the cubic control polygon, which can lie left of the compiled outline; the original member
            # is shipped that way and keeps it. Beitie stores the compiled outline's own left edge, so
            # every glyph is rendered exactly where it was drawn.
            tt_g.recalcBounds(None)
            lsb = tt_g.xMin
        metrics[name] = (int(canvas.width * sc), lsb)

    fb.setupGlyf(tt_glyphs)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(
        ascent=s.ascender * sc,
        descent=s.descender * sc,
        lineGap=0,
    )

    full_name = f"{s.family_name} {s.style_name}" if s.style_name != "Regular" else s.family_name
    version_str = f"Version {__version__}"

    fb.setupNameTable(
        {
            "familyName": s.family_name,
            "styleName": s.style_name,
            "uniqueFontIdentifier": f"{s.postscript_name};{__version__}",
            "fullName": full_name,
            "version": version_str,
            "psName": s.postscript_name,
            "copyright": "Copyright (c) 2026 Budapest Mono Authors. Inspired by The Grand Budapest Hotel.",
            "designer": "Budapest Mono Project",
            "description": _DESCRIPTIONS[s.design],
        }
    )

    # OS/2 fsSelection flags:
    # bit 0 = ITALIC, bit 5 = BOLD, bit 6 = REGULAR, bit 7 = USE_TYPO_METRICS
    fs_sel = 1 << 7  # USE_TYPO_METRICS (ensures consistent line-height across OSes!)
    if s.is_italic:
        fs_sel |= 1 << 0
    if s.is_bold:
        fs_sel |= 1 << 5
    if not s.is_bold and not s.is_italic:
        fs_sel |= 1 << 6

    # macStyle flags: bit 0 = Bold, bit 1 = Italic
    mac_style = (1 if s.is_bold else 0) | (2 if s.is_italic else 0)

    fb.setupOS2(
        version=4,
        sTypoAscender=s.ascender * sc,
        sTypoDescender=s.descender * sc,
        sTypoLineGap=0,
        usWinAscent=s.ascender * sc,
        usWinDescent=abs(s.descender) * sc,
        sxHeight=s.x_height * sc,
        sCapHeight=s.cap_height * sc,
        usWeightClass=s.weight_class,
        fsSelection=fs_sel,
        fsType=0,  # Installable embedding
        yStrikeoutPosition=s.strikeout_pos * sc,
        yStrikeoutSize=s.strikeout_thickness * sc,
        achVendID="BDPT",
    )

    # Set PANOSE monospace proportion flag (bProportion = 9 -> Monospaced)
    os2 = fb.font["OS/2"]
    os2.panose.bFamilyType = 2      # Latin Text
    os2.panose.bSerifStyle = 4      # Obtuse Cove / Engraved Semi-Serif
    os2.panose.bWeight = 8 if s.is_bold else 5
    os2.panose.bProportion = 9      # Monospaced!
    os2.panose.bContrast = 4        # Medium-low refined contrast
    os2.panose.bLetterForm = 9 if s.is_italic else 2
    os2.xAvgCharWidth = s.advance * sc

    fb.setupPost(
        italicAngle=s.italic_angle,
        underlinePosition=s.underline_pos * sc,
        underlineThickness=s.underline_thickness * sc,
        isFixedPitch=1,
    )

    head = fb.font["head"]
    head.macStyle = mac_style
    # Set bit 0 (baseline at y=0) & bit 1 (lsb at x=0); omit bit 3 so HiDPI fractional ppem scales smoothly!
    head.flags = 0x0003

    # Caret slope in hhea matching italic angle
    if s.is_italic:
        hhea = fb.font["hhea"]
        hhea.caretSlopeRise = 1000
        hhea.caretSlopeRun = int(round(1000 * math.tan(math.radians(-s.italic_angle))))

    fb.setupMaxp()

    # Add TrueType 'gasp' table: symmetric grayscale & subpixel smoothing across all ppem sizes
    gasp = newTable("gasp")
    gasp.version = 1
    gasp.gaspRange = {0xFFFF: 0x000A}  # GASP_DOGRAY (0x0002) | GASP_SYMMETRIC_SMOOTHING (0x0008)
    fb.font["gasp"] = gasp

    # Compile OpenType GSUB features (calt programming ligatures + ss01..ss03)
    fea_code = generate_fea(s.design)
    addOpenTypeFeaturesFromString(fb.font, fea_code)

    out_ttf.parent.mkdir(parents=True, exist_ok=True)
    fb.font.save(str(out_ttf))

    if out_woff2 is not None:
        out_woff2.parent.mkdir(parents=True, exist_ok=True)
        fb.font.flavor = "woff2"
        fb.font.save(str(out_woff2))
        fb.font.flavor = None

    return {
        "style": s.postscript_name,
        "glyph_count": len(glyph_order),
        "cmap_count": len(cmap),
        "ttf": str(out_ttf),
        "woff2": str(out_woff2) if out_woff2 else None,
    }
