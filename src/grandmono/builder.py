"""Font compilation pipeline for Grand Mono (.ttf and .woff2 via fontTools)."""

from __future__ import annotations

import math
from pathlib import Path

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.roundingPen import RoundingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import newTable

from grandmono import __version__
from grandmono.drawing import GlyphCanvas
from grandmono.features import generate_fea
from grandmono.metrics import StyleConfig
from grandmono.weld import weld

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
    # imported here: all of these modules import this one
    from grandmono.budapest.assemble import assemble_budapest_glyphs
    from grandmono.copenhagen.assemble import assemble_copenhagen_glyphs
    from grandmono.london.assemble import assemble_london_glyphs
    from grandmono.milan.assemble import assemble_milan_glyphs
    from grandmono.paris.assemble import assemble_paris_glyphs
    from grandmono.prague.assemble import assemble_prague_glyphs

    assemble = {
        "budapest": assemble_budapest_glyphs,
        "prague": assemble_prague_glyphs,
        "london": assemble_london_glyphs,
        "paris": assemble_paris_glyphs,
        "milan": assemble_milan_glyphs,
        "copenhagen": assemble_copenhagen_glyphs,
    }
    return assemble[s.design](s)


# Compile at 2x scale (UPM = 2000) for HiDPI/4K TrueType sub-unit curve precision
# while keeping exact integer scaling: 600-unit cells -> 1200.
UPM_SCALE = 2


# Members whose letters are put together from strokes that run into each other. Their strokes are
# welded into one border before they are compiled, so that nothing overlaps (see weld.py).
WELDED = ("london", "paris", "milan", "copenhagen")


def weld_glyphs(glyphs: dict[str, GlyphCanvas], cmap: dict[int, str]) -> set[str]:
    """Weld the strokes of every glyph and return the names of those glyphs.

    Box drawing, blocks and Powerline symbols stay as they are: they run over the edge of their cell on purpose.
    """
    tiles = {name for cp, name in cmap.items() if 0x2500 <= cp <= 0x259F or cp >= 0xE000}
    for name, canvas in glyphs.items():
        if name not in tiles:
            canvas.contours = weld(canvas.contours)
    return set(glyphs) - tiles


def _canvas_to_ttglyph(canvas: GlyphCanvas, scale: float = UPM_SCALE, overlaps: bool = True):
    """Convert a float-precision cubic GlyphCanvas to a HiDPI-smooth TrueType TTGlyph."""
    tt_pen = TTGlyphPen(None)
    round_pen = RoundingPen(tt_pen)
    cu2qu_pen = Cu2QuPen(round_pen, max_err=0.45, reverse_direction=False)
    canvas.draw_to_pen(cu2qu_pen, coord_scale=scale)
    glyph = tt_pen.glyph()
    # Mark overlapping simple contours so every rasterizer renders cleanly
    if overlaps and glyph.numberOfContours > 1 and hasattr(glyph, "flags") and len(glyph.flags) > 0:
        glyph.flags[0] |= 0x40  # OVERLAP_SIMPLE
    return glyph


# Name table description (name ID 10) of each family member.
_DESCRIPTIONS: dict[str, str] = {
    "budapest": (
        "Grand Mono Budapest: a monospace coding typeface cut with a round bit like an engraved "
        "plaque, with a looped handwriting italic and programming ligatures."
    ),
    "prague": (
        "Grand Mono Prague: a monospace coding typeface cut with a chisel like an inscription, "
        "with a written chancery italic and programming ligatures."
    ),
    "london": (
        "Grand Mono London: a monospace coding typeface in Oxford Gothic style with Westminster "
        "pointed lancet arches, diamond nib spurs, a Tudor Bastarda gothic cursive italic and programming ligatures."
    ),
    "paris": (
        "Grand Mono Paris: a monospace coding typeface in 1900 Art Nouveau Belle Époque style with "
        "corset stems, arched canopies, blossoms and pearls, a copperplate italic and programming ligatures."
    ),
    "milan": (
        "Grand Mono Milan: a monospace coding typeface inspired by Milan Fashion Week and La Scala, "
        "with ultra-airy stems, sinuous S-wave silk ribbons, willow-petal dots, a flowing Italian italic and programming ligatures."
    ),
    "copenhagen": (
        "Grand Mono Copenhagen: a monospace coding typeface inspired by Hans Christian Andersen fairy tales, "
        "blending Nordic Half-Uncial arches and papercut silhouettes with North Star dots and programming ligatures."
    ),
}

# PANOSE of each family member: serif style, contrast (4 low, 5 medium low).
_PANOSE: dict[str, tuple[int, int]] = {
    "budapest": (15, 4),  # rounded sans
    "prague": (10, 4),  # triangle: wedge serifs
    "london": (4, 4),  # square cove: bracketed slabs
    "paris": (7, 5),  # thin
    "milan": (7, 5),  # thin calligraphic
    "copenhagen": (10, 4),  # Nordic papercut wedge / Uncial
}


def build_font(s: StyleConfig, out_ttf: Path, out_woff2: Path | None = None) -> dict:
    """Compile one style of Grand Mono into TTF (and optionally WOFF2) at 2000 UPM."""
    glyphs, cmap = assemble_glyphs(s)
    welded = weld_glyphs(glyphs, cmap) if s.design in WELDED else set()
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
        tt_g = _canvas_to_ttglyph(canvas, scale=sc, overlaps=name not in welded)
        tt_glyphs[name] = tt_g
        b = canvas.bounds()
        lsb = int(round(b[0] * sc)) if b else 0
        if tt_g.numberOfContours > 0:
            # A renderer shifts the outline by (hmtx lsb - glyf xMin). Storing the compiled
            # outline's own xMin guarantees every glyph renders exactly where it was drawn
            # and keeps head.flags bit 1 (lsb at x=0) set.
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
            "copyright": "Copyright (c) 2026 Grand Mono Authors. Inspired by The Grand Budapest Hotel.",
            "designer": "Grand Mono Project",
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
    os2.panose.bSerifStyle, os2.panose.bContrast = _PANOSE[s.design]
    os2.panose.bWeight = 8 if s.is_bold else 5
    os2.panose.bProportion = 9      # Monospaced!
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
