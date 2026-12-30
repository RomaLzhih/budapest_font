"""Nerd Font v3 and 2:1 Chinese (CJK) glyph merger for Grand Mono.

Turns the core 2000-UPM fonts of all family members into the complete ones in dist/ttf/:
~10,380 official Nerd Font v3 icons, one cell wide, and 21,500+ Chinese glyphs, exactly two
cells wide. A cell is `StyleConfig.advance`: 1200 units in every member.

Prague, London, Paris, Milan and Copenhagen take Chinese with serifs: Song for the upright
styles, Kaiti for the italic ones (inject_cjk_serif). Chinese of Budapest (inject_cjk):
    * Regular     -> Noto Sans CJK SC Medium
    * Bold        -> Noto Sans CJK SC Bold
    * Italic      -> AR PL UKai CN (calligraphic Kaiti, gentle -5 deg lean,
                     with Noto Sans CJK SC fallback for full GBK/Unicode coverage)
    * Bold Italic -> Noto Sans CJK SC Bold (slanted -8 deg)
"""

from __future__ import annotations

import hashlib
import math
import os
import shutil
import subprocess
from functools import lru_cache
from pathlib import Path
from typing import Iterable, Sequence

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.filterPen import DecomposingFilterPen
from fontTools.pens.roundingPen import RoundingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTCollection, TTFont, newTable
from fontTools.ttLib.tables._c_m_a_p import CmapSubtable

from grandmono import __version__
from grandmono.builder import UPM_SCALE
from grandmono.metrics import StyleConfig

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
        # fc-match never answers "not found": for a family it lacks it names its nearest
        # fallback font. Take its answer only when that font is of the family asked for.
        try:
            out = subprocess.check_output(
                ["fc-match", "-f", "%{file}\\n%{family}", fc_pattern],
                text=True,
                stderr=subprocess.DEVNULL,
            )
            file, _, families = out.strip().partition("\n")
            wanted = fc_pattern.split(":", 1)[0].strip().lower()
            if file and Path(file).exists() and wanted in {f.strip().lower() for f in families.split(",")}:
                return Path(file)
        except Exception:
            pass
    return next(iter(candidates)).expanduser()


# Portable donor font discovery (supports env overrides + Linux/macOS + fontconfig)
DEFAULT_NF_REGULAR = _find_font(
    "GRANDMONO_NF_REGULAR",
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
    "GRANDMONO_NF_BOLD",
    [
        Path.home() / ".local/share/fonts/JetBrainsMonoNerdFontMono-Bold.ttf",
        Path.home() / "Library/Fonts/JetBrainsMonoNerdFontMono-Bold.ttf",
        Path("/usr/share/fonts/TTF/JetBrainsMonoNerdFontMono-Bold.ttf"),
        DEFAULT_NF_REGULAR,
    ],
    fc_pattern="JetBrainsMono Nerd Font Mono:style=Bold",
)
DEFAULT_NOTO_SANS_REG = _find_font(
    "GRANDMONO_NOTO_MEDIUM",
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
    "GRANDMONO_NOTO_BOLD",
    [
        Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"),
        Path("/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc"),
        Path("/usr/share/fonts/google-noto-cjk/NotoSansCJK-Bold.ttc"),
        Path.home() / "Library/Fonts/NotoSansCJKsc-Bold.otf",
    ],
    fc_pattern="Noto Sans CJK SC:style=Bold",
)
DEFAULT_UKAI = _find_font(
    "GRANDMONO_UKAI",
    [
        Path("/usr/share/fonts/truetype/arphic/ukai.ttc"),
        Path("/usr/share/fonts/arphic-ukai/ukai.ttc"),
        Path.home() / "Library/Fonts/ukai.ttc",
    ],
    fc_pattern="AR PL UKai CN",
)


# ---------------------------------------------------------------------------
# Donors of the members with serifs, and the donor check all members share
# ---------------------------------------------------------------------------

REPO_ROOT = Path(__file__).resolve().parents[2]
DONOR_DIR = REPO_ROOT / "donors"  # git-ignored: donor fonts are never committed


class DonorNotFound(FileNotFoundError):
    """A font that glyphs are taken from could not be found."""


# The members with serifs: how far the Kaiti of their italics leans (degrees), and how the
# description (name ID 10) of the complete font begins.
SERIF_MEMBERS: dict[str, tuple[float, str]] = {
    "prague": (5.0, "Grand Mono Prague: coding font cut with a chisel, with written chancery italic"),
    "london": (5.0, "Grand Mono London: Oxford Gothic coding font with lancet arches and Tudor Bastarda italic"),
    "paris": (7.0, "Grand Mono Paris: 1900 Art Nouveau coding font with corset stems, arched canopies and copperplate italic"),
    "milan": (7.0, "Grand Mono Milan: Milan Fashion Week silk-ribbon coding font with S-wave bars and flowing italic"),
    "copenhagen": (6.0, "Grand Mono Copenhagen: Nordic fairy-tale Half-Uncial and Andersen papercut coding font"),
}

# role -> (environment variable that can point at the file, file names to look for)
SERIF_DONORS: dict[str, tuple[str, tuple[str, ...]]] = {
    "song_regular": ("GRANDMONO_SONG_REGULAR", ("SourceHanSerifSC-SemiBold.otf",)),
    "song_bold": ("GRANDMONO_SONG_BOLD", ("SourceHanSerifSC-Bold.otf",)),
    "kai_regular": ("GRANDMONO_KAI_REGULAR", ("LXGWWenKai-Regular.ttf",)),
    "kai_bold": ("GRANDMONO_KAI_BOLD", ("LXGWWenKai-Medium.ttf",)),
    "nf_regular": ("GRANDMONO_NF_REGULAR", ("JetBrainsMonoNerdFontMono-Regular.ttf", "SymbolsNerdFontMono-Regular.ttf")),
    "nf_bold": ("GRANDMONO_NF_BOLD", ("JetBrainsMonoNerdFontMono-Bold.ttf", "JetBrainsMonoNerdFontMono-Regular.ttf")),
}


def _default_donor_dirs() -> list[Path]:
    dirs = [DONOR_DIR]
    if os.environ.get("LOCALAPPDATA"):
        dirs.append(Path(os.environ["LOCALAPPDATA"]) / "Microsoft" / "Windows" / "Fonts")
    if os.environ.get("WINDIR"):
        dirs.append(Path(os.environ["WINDIR"]) / "Fonts")
    dirs.append(Path.home() / ".local" / "share" / "fonts")
    dirs.append(Path.home() / "Library" / "Fonts")
    return dirs


def find_donor(env_var: str, filenames: Sequence[str], search_dirs: Sequence[Path] | None = None) -> Path:
    """Find a donor font: the environment variable first, then the folders, in order.

    Default folders: <repo>/donors, the per-user and system font folders of
    Windows, ~/.local/share/fonts, ~/Library/Fonts. An earlier file name wins
    over an earlier folder. Raises DonorNotFound.
    """
    env_val = os.environ.get(env_var)
    if env_val:
        path = Path(env_val).expanduser()
        if path.is_file():
            return path
    dirs = list(search_dirs) if search_dirs is not None else _default_donor_dirs()
    for name in filenames:
        for folder in dirs:
            path = Path(folder) / name
            if path.is_file():
                return path
    raise DonorNotFound(f"{' or '.join(filenames)} (set {env_var}, or put the file in {DONOR_DIR})")


def resolve_serif_donors(member: str, search_dirs: Sequence[Path] | None = None) -> dict[str, Path]:
    """Every donor of a member with serifs as {role: path}; one DonorNotFound lists all that are missing."""
    found: dict[str, Path] = {}
    missing: list[str] = []
    for role, (env_var, filenames) in SERIF_DONORS.items():
        try:
            found[role] = find_donor(env_var, filenames, search_dirs)
        except DonorNotFound:
            missing.append(f"  {role}: {' or '.join(filenames)}  (environment variable {env_var})")
    if missing:
        raise DonorNotFound(
            f"Grand Mono {member.title()} needs donor fonts that were not found:\n"
            + "\n".join(missing)
            + f"\nPut the files in {DONOR_DIR} (git-ignored) or set the environment variables."
        )
    return found


def check_donors(member: str) -> None:
    """Raise DonorNotFound unless every required donor of a family member can be read. Writes nothing."""
    if member in SERIF_MEMBERS:
        resolve_serif_donors(member)
        return
    if member != "budapest":
        raise ValueError(f"unknown family member: {member!r}")
    wanted = [
        ("GRANDMONO_NF_REGULAR", DEFAULT_NF_REGULAR),
        ("GRANDMONO_NF_BOLD", DEFAULT_NF_BOLD),
        ("GRANDMONO_NOTO_MEDIUM", DEFAULT_NOTO_SANS_REG),
        ("GRANDMONO_NOTO_BOLD", DEFAULT_NOTO_SANS_BOLD),
    ]  # GRANDMONO_UKAI is optional: without it inject_cjk gives the Italic its Chinese from Noto
    missing = [f"  {path}  (environment variable {env_var})" for env_var, path in wanted if not Path(path).is_file()]
    if missing:
        raise DonorNotFound(
            "Grand Mono Budapest needs donor fonts that were not found:\n"
            + "\n".join(missing)
            + "\nSet the environment variables to where the files are."
        )


@lru_cache(maxsize=None)
def _describe_donor(path: Path) -> str:
    """File name, version string (name ID 5) and SHA-256 of a donor, for the build log."""
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    font = TTFont(str(path), lazy=True, fontNumber=0)
    version = font["name"].getDebugName(5) or "?"
    font.close()
    return f"{path.name} | {version} | sha256 {digest}"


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
    copyright: str | None = None,
) -> None:
    """Update OpenType name table cleanly for an extended variant family."""
    ps_name = f"{ps_prefix}-{s.style_name.replace(' ', '')}"
    full_name = f"{family_name} {s.style_name}" if s.style_name != "Regular" else family_name
    uid = f"{ps_name};{__version__}"
    version_str = f"Version {__version__}"

    entries = {
        0: copyright or "Copyright (c) 2026 Grand Mono Authors. Includes SIL OFL Nerd Fonts & Noto/Arphic CJK.",
        1: family_name,
        2: s.style_name,
        3: uid,
        4: full_name,
        5: version_str,
        6: ps_name,
        9: "Grand Mono Project",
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
    if glyph.numberOfContours > 1:
        # The rule of builder._canvas_to_ttglyph, for donor glyphs too: the parts of many icons
        # overlap, and without the flag FreeType adds up the coverage of each contour. The fonts
        # shipped in dist/ carry it on every merged glyph with more than one contour.
        glyph.flags[0] |= 0x40  # OVERLAP_SIMPLE
    return glyph


def inject_nerd_font(
    font: TTFont,
    s: StyleConfig,
    nf_ttf_path: Path | None = None,
) -> int:
    """Inject official Nerd Font v3 icons, scaled to 2000 UPM and to the width of this member's cell."""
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
    # 2.0 for JetBrainsMonoNF (1000 UPM, 600-unit cell). In a wider cell the icons would grow with
    # it, so that those that join their neighbours (progress bars, dividers) still reach both edges.
    scale = target_upm / float(nf_upm) * (s.advance / 600.0)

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
            continue  # Never overwrite native Grand Mono glyphs (e.g. seamless Powerline!)
        if not _in_ranges(cp, NERD_FONT_RANGES):
            continue

        src_gname = nf_cmap[cp]
        new_name = f"nf_{cp:05X}"
        while new_name in existing_names:
            new_name += "_"

        # Center icon horizontally inside its cell!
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
    """Inject the Budapest member's 21,500+ Chinese glyphs strictly at 2400 units (2:1)."""
    target_cjk_adv = s.advance * UPM_SCALE * 2  # 2400 = 2 * 1200
    bd_y_center = 640.0  # Optical center of Grand Mono in 2000 UPM ([-480..1760])

    # Load primary Noto Sans CJK SC (matching weight)
    noto_path = noto_bold_path if s.is_bold else noto_reg_path
    noto = _load_noto_sc(noto_path)
    noto_gs = noto.getGlyphSet()
    noto_cmap = noto.getBestCmap()
    noto_scale = 2.04
    noto_dx = (target_cjk_adv - 1000.0 * noto_scale) * 0.5
    noto_dy = bd_y_center - 382.0 * noto_scale
    # For Bold Italic: apply gentle -8 deg slant to Noto Sans CJK SC Bold
    noto_shear = math.tan(math.radians(8.0)) if (s.is_italic and s.is_bold) else 0.0

    # Load AR PL UKai CN for Regular Italic (handwritten Kaiti echoing cursive Latin!)
    use_ukai = s.is_italic and not s.is_bold and ukai_path.exists()
    ukai = None
    ukai_gs = None
    ukai_cmap = {}
    ukai_scale = 2.10
    ukai_dx = (target_cjk_adv - 1024.0 * ukai_scale) * 0.5
    ukai_dy = bd_y_center - 406.0 * ukai_scale  # it sits low in its em: from a scale of 2.14 on, characters leave the line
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


def inject_cjk_serif(
    font: TTFont,
    s: StyleConfig,
    song_path: Path,
    kai_path: Path | None,
    only: Iterable[int] | None = None,
) -> int:
    """Inject the Chinese of a member with serifs at 2400 units (2:1): Song for the roman, Kaiti for the italic.

    Every code point comes from the Song donor (Source Han Serif SC), upright.
    With `kai_path` (the italic styles) a code point the Kaiti donor (LXGW
    WenKai) also has is taken from there instead, leaning as SERIF_MEMBERS says;
    one it lacks stays the upright Song glyph. `only` limits the code points (tests).
    """
    target_cjk_adv = s.advance * UPM_SCALE * 2  # 2400
    y_center = 640.0  # optical centre of the cell at 2000 UPM ([-480..1760])

    song = TTFont(str(song_path))
    song_gs = song.getGlyphSet()
    song_cmap = song.getBestCmap()
    cell_ratio = min(1.0, s.advance / 600.0)
    song_scale = 2.04 * cell_ratio
    song_mat = (
        song_scale, 0.0, 0.0, song_scale,
        (target_cjk_adv - 1000.0 * song_scale) * 0.5,
        y_center - 382.0 * song_scale,
    )

    kai = kai_gs = None
    kai_cmap: dict[int, str] = {}
    kai_mat = None
    if kai_path is not None:
        kai = TTFont(str(kai_path))
        kai_gs = kai.getGlyphSet()
        kai_cmap = kai.getBestCmap()
        kai_scale = 2.06 * cell_ratio
        kai_dx = (target_cjk_adv - 1000.0 * kai_scale) * 0.5
        kai_dy = 628.0 - 352.0 * kai_scale
        sh = math.tan(math.radians(SERIF_MEMBERS[s.design][0]))
        # scale -> translate -> shear around y = y_center (same construction as inject_cjk)
        kai_mat = (kai_scale, 0.0, sh * kai_scale, kai_scale, kai_dx + sh * (kai_dy - y_center), kai_dy)

    cmap = dict(font.getBestCmap())
    glyf = font["glyf"]
    hmtx = font["hmtx"]
    glyph_order = list(font.getGlyphOrder())
    existing_names = set(glyph_order)

    wanted = None if only is None else set(only)
    all_cjk_ranges = CJK_PUNCT_RANGES + CJK_IDEOGRAPH_RANGES
    candidate_cps = sorted(
        cp for cp in song_cmap
        if cp not in cmap and _in_ranges(cp, all_cjk_ranges) and (wanted is None or cp in wanted)
    )

    added = 0
    for cp in candidate_cps:
        new_name = f"cjk_{cp:04X}"
        while new_name in existing_names:
            new_name += "_"

        if cp in kai_cmap:
            tt_g = _copy_glyph_to_tt(kai_gs, kai_cmap[cp], kai_mat, is_cff=False)
        else:
            tt_g = _copy_glyph_to_tt(song_gs, song_cmap[cp], song_mat, is_cff=True, max_err=1.6)

        glyf[new_name] = tt_g
        lsb = tt_g.xMin if tt_g.numberOfContours > 0 else 0
        hmtx[new_name] = (target_cjk_adv, lsb)
        glyph_order.append(new_name)
        existing_names.add(new_name)
        cmap[cp] = new_name
        added += 1

    font.setGlyphOrder(glyph_order)
    _update_cmap(font, cmap)

    # Same OS/2 and post handling as inject_cjk
    os2 = font["OS/2"]
    os2.ulUnicodeRange2 |= (1 << (48 - 32))  # CJK Symbols and Punctuation
    os2.ulUnicodeRange2 |= (1 << (49 - 32))  # Hiragana
    os2.ulUnicodeRange2 |= (1 << (50 - 32))  # Katakana
    os2.ulUnicodeRange2 |= (1 << (59 - 32))  # CJK Unified Ideographs
    os2.ulCodePageRange1 |= (1 << 18)        # Chinese Simplified (936)

    font["post"].formatType = 3.0
    font["post"].extraNames = []
    font["post"].mapping = {}

    song.close()
    if kai is not None:
        kai.close()
    return added


def _build_serif_variant(
    base_ttf: Path,
    s: StyleConfig,
    out_ttf: Path,
    include_nf: bool,
    include_cjk: bool,
    family_name: str | None,
    ps_prefix: str | None,
) -> dict:
    """build_variant for a member with serifs: its own donors, placement and name strings."""
    donors = resolve_serif_donors(s.design)
    font = TTFont(str(base_ttf))
    nf_count = 0
    cjk_count = 0

    if include_nf:
        nf_path = donors["nf_bold" if s.is_bold else "nf_regular"]
        print(f"       donor icons : {_describe_donor(nf_path)}")
        nf_count = inject_nerd_font(font, s, nf_path)
    if include_cjk:
        song_path = donors["song_bold" if s.is_bold else "song_regular"]
        kai_path = donors["kai_bold" if s.is_bold else "kai_regular"] if s.is_italic else None
        print(f"       donor song  : {_describe_donor(song_path)}")
        if kai_path is not None:
            print(f"       donor kaiti : {_describe_donor(kai_path)}")
        cjk_count = inject_cjk_serif(font, s, song_path, kai_path)

    desc_parts = [SERIF_MEMBERS[s.design][1]]
    if include_cjk:
        desc_parts.append("2:1 Chinese CJK (Source Han Serif SC + LXGW WenKai italic)")
    if include_nf:
        desc_parts.append("Nerd Font v3 icons")
    ps_prefix = ps_prefix or s.postscript_name.rsplit("-", 1)[0]
    _update_names(
        font,
        s,
        family_name=family_name or s.family_name,
        ps_prefix=ps_prefix,
        description=", ".join(desc_parts) + ".",
        copyright=(
            "Copyright (c) 2026 Grand Mono Authors. "
            "Includes SIL OFL Nerd Fonts, Source Han Serif & LXGW WenKai CJK."
        ),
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


def build_variant(
    base_ttf: Path,
    s: StyleConfig,
    out_ttf: Path,
    include_nf: bool = True,
    include_cjk: bool = True,
    family_name: str | None = None,
    ps_prefix: str | None = None,
) -> dict:
    """Enrich a compiled Grand Mono TTF with Nerd Font v3 icons and 2:1 Chinese CJK."""
    if s.design in SERIF_MEMBERS:
        return _build_serif_variant(base_ttf, s, out_ttf, include_nf, include_cjk, family_name, ps_prefix)

    font = TTFont(str(base_ttf))
    nf_count = 0
    cjk_count = 0

    if include_nf:
        nf_count = inject_nerd_font(font, s)
    if include_cjk:
        cjk_count = inject_cjk(font, s)

    fam = family_name or s.family_name
    ps_prefix = ps_prefix or s.postscript_name.rsplit("-", 1)[0]
    desc_parts = ["Grand Mono Budapest: coding font cut with a round bit, with looped handwriting italic"]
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
