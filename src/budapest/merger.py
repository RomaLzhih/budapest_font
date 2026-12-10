"""Nerd Font v3 and 2:1 Chinese (CJK) glyph merger for Budapest Mono.

Produces two extended distributions from the core Budapest Mono 2000-UPM fonts:
- Budapest Mono NF (dist/nerd/): Core + ~10,380 official Nerd Font v3 icons
  (strict 1200-unit cell alignment).
- Budapest Mono CN (dist/cn/):   Core + ~10,380 Nerd Font v3 icons + 21,500+
  Chinese CJK glyphs & punctuation strictly at 2400-unit (2:1) fullwidth:
    * Regular     -> Noto Sans CJK SC Regular
    * Bold        -> Noto Sans CJK SC Bold
    * Italic      -> AR PL UKai CN (calligraphic Kaiti, gentle -5 deg lean,
                     with Noto Sans CJK SC fallback for full GBK/Unicode coverage)
    * Bold Italic -> Noto Sans CJK SC Bold (slanted -8 deg)
"""

from __future__ import annotations

import math
import os
import shutil
import subprocess
from pathlib import Path
from typing import Iterable

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.filterPen import DecomposingFilterPen
from fontTools.pens.roundingPen import RoundingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTCollection, TTFont, newTable
from fontTools.ttLib.tables._c_m_a_p import CmapSubtable

from budapest import __version__
from budapest.builder import UPM_SCALE
from budapest.metrics import StyleConfig

# Official Nerd Font v3 Unicode ranges (includes supplementary plane Material Design Icons!)
NERD_FONT_RANGES: list[tuple[int, int]] = [
    (0x23FB, 0x23FE),      # IEC Power Symbols
    (0x2665, 0x2665),      # Octicons heart
    (0x26A1, 0x26A1),      # Octicons zap
    (0x2B58, 0x2B58),      # IEC Power circle
    (0xE000, 0xE00A),      # Pomicons
    (0xE0A0, 0xE0D7),      # Powerline + Powerline Extra
    (0xE200, 0xE2A9),      # Font Awesome Extension
    (0xE300, 0xE3E3),      # Weather Icons
    (0xE5FA, 0xE6B7),      # Seti-UI + Custom
    (0xE700, 0xE8EF),      # Devicons
    (0xEA60, 0xEC1E),      # Codicons
    (0xED00, 0xF2FF),      # Font Awesome
    (0xF300, 0xF375),      # Font Logos
    (0xF400, 0xF533),      # Octicons
    (0xEE00, 0xEE0B),      # Progress indicators
    (0xF0001, 0xF1AF0),    # Material Design Icons (supplementary plane)
]

# Full CJK ideographs, punctuation, radicals, Kana, and fullwidth forms
CJK_PUNCT_RANGES: list[tuple[int, int]] = [
    (0x3000, 0x303F),      # CJK Symbols & Punctuation (、。「」『』【】《》)
    (0x3040, 0x30FF),      # Hiragana & Katakana
    (0xFE10, 0xFE1F),      # Vertical forms
    (0xFE30, 0xFE4F),      # CJK Compatibility Forms
    (0xFF01, 0xFF60),      # Fullwidth ASCII & Punctuation (，。！？；：（）)
    (0xFFE0, 0xFFE6),      # Fullwidth Currency/Signs (￥)
]

CJK_IDEOGRAPH_RANGES: list[tuple[int, int]] = [
    (0x2E80, 0x2EFF),      # CJK Radicals Supplement
    (0x31C0, 0x31EF),      # CJK Strokes
    (0x4E00, 0x9FFF),      # CJK Unified Ideographs (20,992 Hanzi!)
    (0xF900, 0xFAFF),      # CJK Compatibility Ideographs
]

def _find_font(
    env_var: str,
    candidates: Iterable[Path],
    fc_pattern: str | None = None,
) -> Path:
    """Resolve a donor font portably across Linux/macOS via env var, known paths, or fc-match."""
    env_val = os.environ.get(env_var)
    if env_val:
        p = Path(env_val).expanduser()
        if p.exists():
            return p
    for c in candidates:
        p = c.expanduser()
        if p.exists():
            return p
    if fc_pattern and shutil.which("fc-match"):
        try:
            out = subprocess.check_output(
                ["fc-match", "-f", "%{file}", fc_pattern],
                text=True,
                stderr=subprocess.DEVNULL,
            ).strip()
            if out and Path(out).exists():
                return Path(out)
        except Exception:
            pass
    return next(iter(candidates)).expanduser()


# Portable donor font discovery (supports env overrides + Linux/macOS + fontconfig)
DEFAULT_NF_REGULAR = _find_font(
    "BUDAPEST_NF_REGULAR",
    [
        Path.home() / ".local/share/fonts/JetBrainsMonoNerdFontMono-Regular.ttf",
        Path.home() / "Library/Fonts/JetBrainsMonoNerdFontMono-Regular.ttf",
        Path("/usr/share/fonts/TTF/JetBrainsMonoNerdFontMono-Regular.ttf"),
        Path("/usr/share/fonts/truetype/nerd-fonts/SymbolsNerdFontMono-Regular.ttf"),
        Path.home() / ".local/share/fonts/SymbolsNerdFontMono-Regular.ttf",
        Path.home() / "Library/Fonts/SymbolsNerdFontMono-Regular.ttf",
    ],
    fc_pattern="JetBrainsMono Nerd Font Mono:style=Regular",
)
DEFAULT_NF_BOLD = _find_font(
    "BUDAPEST_NF_BOLD",
    [
        Path.home() / ".local/share/fonts/JetBrainsMonoNerdFontMono-Bold.ttf",
        Path.home() / "Library/Fonts/JetBrainsMonoNerdFontMono-Bold.ttf",
        Path("/usr/share/fonts/TTF/JetBrainsMonoNerdFontMono-Bold.ttf"),
        DEFAULT_NF_REGULAR,
    ],
    fc_pattern="JetBrainsMono Nerd Font Mono:style=Bold",
)
DEFAULT_NOTO_SANS_REG = _find_font(
    "BUDAPEST_NOTO_MEDIUM",
    [
        Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc"),
        Path("/usr/share/fonts/noto-cjk/NotoSansCJK-Medium.ttc"),
        Path("/usr/share/fonts/google-noto-cjk/NotoSansCJK-Medium.ttc"),
        Path.home() / "Library/Fonts/NotoSansCJKsc-Medium.otf",
        Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
    ],
    fc_pattern="Noto Sans CJK SC:style=Medium",
)
DEFAULT_NOTO_SANS_BOLD = _find_font(
    "BUDAPEST_NOTO_BOLD",
    [
        Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"),
        Path("/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc"),
        Path("/usr/share/fonts/google-noto-cjk/NotoSansCJK-Bold.ttc"),
        Path.home() / "Library/Fonts/NotoSansCJKsc-Bold.otf",
    ],
    fc_pattern="Noto Sans CJK SC:style=Bold",
)
DEFAULT_UKAI = _find_font(
    "BUDAPEST_UKAI",
    [
        Path("/usr/share/fonts/truetype/arphic/ukai.ttc"),
        Path("/usr/share/fonts/arphic-ukai/ukai.ttc"),
        Path.home() / "Library/Fonts/ukai.ttc",
    ],
    fc_pattern="AR PL UKai CN",
)


def _in_ranges(cp: int, ranges: Iterable[tuple[int, int]]) -> bool:
    for lo, hi in ranges:
        if lo <= cp <= hi:
            return True
    return False


def _update_cmap(font: TTFont, cmap_dict: dict[int, str]) -> None:
    """Rebuild cmap table with both Format 4 (BMP) and Format 12 (full Unicode)."""
    cmap_table = newTable("cmap")
    cmap_table.tableVersion = 0
    subtables = []

    bmp_map = {cp: name for cp, name in cmap_dict.items() if cp <= 0xFFFF}
    has_non_bmp = any(cp > 0xFFFF for cp in cmap_dict)

    # Format 4 subtables (Unicode BMP + Windows Unicode BMP)
    for pid, eid in ((0, 3), (3, 1)):
        st = CmapSubtable.newSubtable(4)
        st.platformID = pid
        st.platEncID = eid
        st.language = 0
        st.cmap = dict(bmp_map)
        subtables.append(st)

    # Format 12 subtables (Unicode Full + Windows UCS-4) for Material Design Icons > U+FFFF!
    if has_non_bmp:
        for pid, eid in ((0, 4), (3, 10)):
            st = CmapSubtable.newSubtable(12)
            st.platformID = pid
            st.platEncID = eid
            st.language = 0
            st.cmap = dict(cmap_dict)
            subtables.append(st)

    cmap_table.tables = subtables
    font["cmap"] = cmap_table


def _update_names(
    font: TTFont,
    s: StyleConfig,
    family_name: str,
    ps_prefix: str,
    description: str,
) -> None:
    """Update OpenType name table cleanly for an extended variant family."""
    ps_name = f"{ps_prefix}-{s.style_name.replace(' ', '')}"
    full_name = f"{family_name} {s.style_name}" if s.style_name != "Regular" else family_name
    uid = f"{ps_name};{__version__}"
    version_str = f"Version {__version__}"

    entries = {
        0: "Copyright (c) 2026 Budapest Mono Authors. Includes SIL OFL Nerd Fonts & Noto/Arphic CJK.",
        1: family_name,
        2: s.style_name,
        3: uid,
        4: full_name,
        5: version_str,
        6: ps_name,
        9: "Budapest Mono Project",
        10: description,
    }
    name_tbl = font["name"]
    for name_id, text in entries.items():
        name_tbl.setName(text, name_id, 3, 1, 0x0409)  # Windows English US
        name_tbl.setName(text, name_id, 1, 0, 0)       # Mac Roman


class _SafeRoundingPen(RoundingPen):
    """RoundingPen that preserves trailing None in TrueType all-off-curve qCurveTo."""

    def qCurveTo(self, *points):
        self._outPen.qCurveTo(
            *(None if pt is None else (self.roundFunc(pt[0]), self.roundFunc(pt[1])) for pt in points)
        )


def _copy_glyph_to_tt(
    src_glyph_set,
    gname: str,
    matrix: tuple[float, float, float, float, float, float],
    is_cff: bool,
    max_err: float = 1.6,
):
    """Draw a source glyph (decomposing any composites) through affine transform into a TTGlyph."""
    tt_pen = TTGlyphPen(None)
    round_pen = _SafeRoundingPen(tt_pen)
    if is_cff:
        # CFF uses CCW outer contours; TrueType glyf requires CW outer contours!
        target_pen = Cu2QuPen(round_pen, max_err=max_err, reverse_direction=True)
    else:
        target_pen = round_pen
    tf_pen = TransformPen(target_pen, matrix)
    decomp_pen = DecomposingFilterPen(tf_pen, src_glyph_set)
    src_glyph_set[gname].draw(decomp_pen)
    glyph = tt_pen.glyph()
    if glyph.numberOfContours > 0:
        glyph.recalcBounds(None)
    return glyph


def inject_nerd_font(
    font: TTFont,
    s: StyleConfig,
    nf_ttf_path: Path | None = None,
) -> int:
    """Inject official Nerd Font v3 icons scaled to 2000 UPM / 1200-unit cell."""
    if nf_ttf_path is None:
        nf_ttf_path = DEFAULT_NF_BOLD if (s.is_bold and DEFAULT_NF_BOLD.exists()) else DEFAULT_NF_REGULAR
    if not nf_ttf_path.exists():
        raise FileNotFoundError(f"Nerd Font source not found: {nf_ttf_path}")

    nf = TTFont(str(nf_ttf_path))
    nf_cmap = nf.getBestCmap()
    nf_gs = nf.getGlyphSet()
    nf_upm = nf["head"].unitsPerEm
    nf_is_cff = "CFF " in nf or "CFF2" in nf

    target_upm = font["head"].unitsPerEm  # 2000
    target_adv = s.advance * UPM_SCALE    # 1200
    scale = target_upm / float(nf_upm)    # 2.0 for JetBrainsMonoNF (1000 UPM)

    # Vertical alignment: match Powerline / icon vertical center cleanly
    nf_y_mid = (nf["hhea"].ascent + nf["hhea"].descent) * 0.5
    bd_y_mid = (font["hhea"].ascent + font["hhea"].descent) * 0.5
    dy_base = bd_y_mid - nf_y_mid * scale

    cmap = dict(font.getBestCmap())
    glyf = font["glyf"]
    hmtx = font["hmtx"]
    glyph_order = list(font.getGlyphOrder())
    existing_names = set(glyph_order)

    added = 0
    for cp in sorted(nf_cmap.keys()):
        if cp in cmap:
            continue  # Never overwrite native Budapest Mono glyphs (e.g. seamless Powerline!)
        if not _in_ranges(cp, NERD_FONT_RANGES):
            continue

        src_gname = nf_cmap[cp]
        new_name = f"nf_{cp:05X}"
        while new_name in existing_names:
            new_name += "_"

        # Center icon horizontally inside 1200-unit cell!
        src_adv = nf["hmtx"][src_gname][0]
        dx = (target_adv - src_adv * scale) * 0.5

        # Full-height Powerline Extra dividers (E0B8..E0D7) stretch vertically to exact cell bounds
        if 0xE0B8 <= cp <= 0xE0D7:
            nf_h = float(nf["hhea"].ascent - nf["hhea"].descent)
            bd_h = float(font["hhea"].ascent - font["hhea"].descent)
            sy = bd_h / nf_h
            dy = font["hhea"].descent - nf["hhea"].descent * sy
            mat = (scale, 0.0, 0.0, sy, dx, dy)
        else:
            mat = (scale, 0.0, 0.0, scale, dx, dy_base)

        tt_g = _copy_glyph_to_tt(nf_gs, src_gname, mat, is_cff=nf_is_cff, max_err=1.2)
        glyf[new_name] = tt_g
        lsb = tt_g.xMin if tt_g.numberOfContours > 0 else 0
        hmtx[new_name] = (target_adv, lsb)
        glyph_order.append(new_name)
        existing_names.add(new_name)
        cmap[cp] = new_name
        added += 1

    font.setGlyphOrder(glyph_order)
    _update_cmap(font, cmap)
    nf.close()
    return added


def _load_noto_sc(ttc_path: Path) -> TTFont:
    ttc = TTCollection(str(ttc_path))
    for f in ttc.fonts:
        full = f["name"].getDebugName(4) or ""
        if "CJK SC" in full and "Mono" not in full:
            return f
    return ttc.fonts[2]


def _load_ukai_cn(ttc_path: Path) -> TTFont:
    ttc = TTCollection(str(ttc_path))
    for f in ttc.fonts:
        full = f["name"].getDebugName(4) or ""
        if "UKai CN" in full:
            return f
    return ttc.fonts[0]


def inject_cjk(
    font: TTFont,
    s: StyleConfig,
    noto_reg_path: Path = DEFAULT_NOTO_SANS_REG,
    noto_bold_path: Path = DEFAULT_NOTO_SANS_BOLD,
    ukai_path: Path = DEFAULT_UKAI,
) -> int:
    """Inject 21,500+ Chinese CJK glyphs strictly at 2400-unit (2:1) fullwidth."""
    target_cjk_adv = s.advance * UPM_SCALE * 2  # 2400 = 2 * 1200!
    bd_y_center = 640.0  # Optical center of Budapest Mono in 2000 UPM ([-480..1760])

    # Load primary Noto Sans CJK SC (matching weight)
    noto_path = noto_bold_path if s.is_bold else noto_reg_path
    noto = _load_noto_sc(noto_path)
    noto_gs = noto.getGlyphSet()
    noto_cmap = noto.getBestCmap()
    noto_scale = 2.04
    noto_dx = (target_cjk_adv - 1000.0 * noto_scale) * 0.5  # 180.0
    noto_dy = bd_y_center - 382.0 * noto_scale              # -139.3
    # For Bold Italic: apply gentle -8 deg slant to Noto Sans CJK SC Bold
    noto_shear = math.tan(math.radians(8.0)) if (s.is_italic and s.is_bold) else 0.0

    # Load AR PL UKai CN for Regular Italic (handwritten Kaiti echoing cursive Latin!)
    use_ukai = s.is_italic and not s.is_bold and ukai_path.exists()
    ukai = None
    ukai_gs = None
    ukai_cmap = {}
    ukai_scale = 2.10
    ukai_dx = (target_cjk_adv - 1024.0 * ukai_scale) * 0.5  # 124.8
    ukai_dy = bd_y_center - 406.0 * ukai_scale              # -212.6
    ukai_shear = math.tan(math.radians(5.0))                # Graceful 5 deg italic lean
    if use_ukai:
        ukai = _load_ukai_cn(ukai_path)
        ukai_gs = ukai.getGlyphSet()
        ukai_cmap = ukai.getBestCmap()

    cmap = dict(font.getBestCmap())
    glyf = font["glyf"]
    hmtx = font["hmtx"]
    glyph_order = list(font.getGlyphOrder())
    existing_names = set(glyph_order)

    # Collect target CJK codepoints (ideographs + punctuation + Kana)
    all_cjk_ranges = CJK_PUNCT_RANGES + CJK_IDEOGRAPH_RANGES
    candidate_cps = sorted(
        cp for cp in noto_cmap.keys() if cp not in cmap and _in_ranges(cp, all_cjk_ranges)
    )

    added = 0
    for cp in candidate_cps:
        is_ideograph = _in_ranges(cp, CJK_IDEOGRAPH_RANGES)
        new_name = f"cjk_{cp:04X}"
        while new_name in existing_names:
            new_name += "_"

        # Use AR PL UKai CN for Regular Italic Chinese ideographs (fallback to Noto if missing)
        if use_ukai and is_ideograph and cp in ukai_cmap:
            src_gname = ukai_cmap[cp]
            # Affine transform: scale -> translate -> shear around y = bd_y_center
            # x' = sx*x + sh*(sy*y + dy - yc) + dx = sx*x + (sh*sy)*y + (dx + sh*(dy - yc))
            mat = (
                ukai_scale,
                0.0,
                ukai_shear * ukai_scale,
                ukai_scale,
                ukai_dx + ukai_shear * (ukai_dy - bd_y_center),
                ukai_dy,
            )
            tt_g = _copy_glyph_to_tt(ukai_gs, src_gname, mat, is_cff=False)
        else:
            src_gname = noto_cmap[cp]
            sh = noto_shear if (s.is_italic and not is_ideograph) or (s.is_italic and s.is_bold) else (
                ukai_shear if (use_ukai and is_ideograph) else 0.0
            )
            mat = (
                noto_scale,
                0.0,
                sh * noto_scale,
                noto_scale,
                noto_dx + sh * (noto_dy - bd_y_center),
                noto_dy,
            )
            tt_g = _copy_glyph_to_tt(noto_gs, src_gname, mat, is_cff=True, max_err=1.6)

        glyf[new_name] = tt_g
        lsb = tt_g.xMin if tt_g.numberOfContours > 0 else 0
        hmtx[new_name] = (target_cjk_adv, lsb)
        glyph_order.append(new_name)
        existing_names.add(new_name)
        cmap[cp] = new_name
        added += 1

    font.setGlyphOrder(glyph_order)
    _update_cmap(font, cmap)

    # Set OS/2 Unicode range & CodePage bits for Simplified Chinese (GBK/CJK)
    os2 = font["OS/2"]
    os2.ulUnicodeRange2 |= (1 << (48 - 32))  # CJK Symbols and Punctuation
    os2.ulUnicodeRange2 |= (1 << (49 - 32))  # Hiragana
    os2.ulUnicodeRange2 |= (1 << (50 - 32))  # Katakana
    os2.ulUnicodeRange2 |= (1 << (59 - 32))  # CJK Unified Ideographs
    os2.ulCodePageRange1 |= (1 << 18)        # Chinese Simplified (936)

    # Compact post format 3.0 (saves ~500 KB of glyph names on 32k-glyph CJK fonts)
    font["post"].formatType = 3.0
    font["post"].extraNames = []
    font["post"].mapping = {}

    return added


def build_variant(
    base_ttf: Path,
    s: StyleConfig,
    out_ttf: Path,
    include_nf: bool = True,
    include_cjk: bool = True,
    family_name: str | None = None,
    ps_prefix: str = "BudapestMono",
) -> dict:
    """Enrich a compiled Budapest Mono TTF with Nerd Font v3 icons and 2:1 Chinese CJK."""
    font = TTFont(str(base_ttf))
    nf_count = 0
    cjk_count = 0

    if include_nf:
        nf_count = inject_nerd_font(font, s)
    if include_cjk:
        cjk_count = inject_cjk(font, s)

    fam = family_name or s.family_name
    desc_parts = ["Viennese Engraved Semi-Serif coding font with fountain-pen cursive italic"]
    if include_cjk:
        desc_parts.append("2:1 Chinese CJK (Noto Sans CJK SC + AR PL UKai italic)")
    if include_nf:
        desc_parts.append("Nerd Font v3 icons")
    _update_names(
        font,
        s,
        family_name=fam,
        ps_prefix=ps_prefix,
        description=", ".join(desc_parts) + ".",
    )

    if include_nf or include_cjk:
        font["post"].formatType = 3.0
        font["post"].extraNames = []
        font["post"].mapping = {}

    out_ttf.parent.mkdir(parents=True, exist_ok=True)
    font.save(str(out_ttf))
    total_glyphs = len(font.getGlyphOrder())
    total_cmap = len(font.getBestCmap())
    font.close()

    return {
        "out": str(out_ttf),
        "glyphs": total_glyphs,
        "codepoints": total_cmap,
        "nf_added": nf_count,
        "cjk_added": cjk_count,
        "size_mb": out_ttf.stat().st_size / (1024 * 1024),
    }
