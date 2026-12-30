#!/usr/bin/env python3
"""Automated font quality assurance for Grand Mono (Latin + 2:1 CJK + Nerd Font v3).

  --member budapest|prague|london|paris|all   which family member to audit (default: all)
  --ttf-dir PATH                              where the .ttf files are (default: dist/ttf)
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path
from typing import Iterable

from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont, features

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from grandmono.builder import UPM_SCALE  # noqa: E402
from grandmono.merger import CJK_IDEOGRAPH_RANGES, CJK_PUNCT_RANGES, NERD_FONT_RANGES  # noqa: E402
from grandmono.metrics import MEMBERS  # noqa: E402

RAQM_HINT = (
    "Pillow has no raqm (HarfBuzz) support. On Windows put a fribidi DLL on PATH, "
    "for example C:\\Program Files\\FontForgeBuilds\\bin"
)

# One sign more than the longest ligature made of that sign alone: calt must leave these as typed.
LONG_RUNS = ("---", "+++", "***", "///", "&&&", "|||", "???", "<<<", ">>>", "====", "::::", "....")


def latin_glyph_names(font: TTFont) -> list[str]:
    """Glyphs drawn by this project: everything except the merged Nerd Font and CJK code points.

    Works on the shipped fonts too, which store no glyph names (post format 3.0):
    the selection goes by code point, and unencoded glyphs (ligatures, alternates) are kept.
    """
    donor_ranges = NERD_FONT_RANGES + CJK_PUNCT_RANGES + CJK_IDEOGRAPH_RANGES
    donor_names = {
        name for cp, name in font.getBestCmap().items() if any(lo <= cp <= hi for lo, hi in donor_ranges)
    }
    return [name for name in font.getGlyphOrder() if name not in donor_names]


def facet_runs(
    font: TTFont,
    names: Iterable[str],
    max_seg: float = 30.0,
    min_turn: float = 0.1,
    max_turn: float = 25.0,
    min_run: int = 4,
) -> list[str]:
    """Names of glyphs with a curve that was flattened into a run of short straight facets.

    A hit is at least `min_run` consecutive straight segments in one contour (both
    ends on-curve), each shorter than `max_seg` font units, where every pair of
    neighbours turns by `min_turn`..`max_turn` degrees, all in the same direction.
    Composite glyphs are skipped. The thresholds were calibrated on the shipped
    fonts: real corners, serifs and box drawing never form such a run.
    """
    glyf = font["glyf"]
    hits: list[str] = []
    for name in names:
        glyph = glyf[name]
        if glyph.numberOfContours <= 0:
            continue
        coords, ends, flags = glyph.getCoordinates(glyf)
        start = 0
        found = False
        for end in ends:
            pts = [(coords[i][0], coords[i][1], flags[i] & 1) for i in range(start, end + 1)]
            start = end + 1
            m = len(pts)
            if m < min_run + 1:
                continue
            segs: list[tuple[float, float] | None] = []  # (length, direction) of short straight segments
            for i in range(m):
                a, b = pts[i], pts[(i + 1) % m]
                seg = None
                if a[2] and b[2]:
                    dx, dy = b[0] - a[0], b[1] - a[1]
                    length = math.hypot(dx, dy)
                    if 0 < length < max_seg:
                        seg = (length, math.atan2(dy, dx))
                segs.append(seg)
            run, sign = 0, 0
            for i in range(2 * m):  # twice around, so a run may pass the contour's start point
                s0, s1 = segs[(i - 1) % m], segs[i % m]
                if s1 is None:
                    run, sign = 0, 0
                    continue
                if s0 is None:
                    run, sign = 1, 0
                    continue
                turn = math.degrees((s1[1] - s0[1] + math.pi) % (2 * math.pi) - math.pi)
                turn_sign = 1 if turn > 0 else -1
                if min_turn <= abs(turn) <= max_turn and (sign == 0 or turn_sign == sign):
                    run, sign = (run + 1 if run else 2), turn_sign
                else:
                    run, sign = 1, 0
                if run >= min_run:
                    found = True
                    break
            if found:
                break
        if found:
            hits.append(name)
    return hits


def _outline_bounds(font: TTFont, name: str) -> tuple[float, float, float, float] | None:
    """True bounds of the outline (glyf xMin/xMax also count off-curve control points)."""
    glyph_set = font.getGlyphSet()
    pen = BoundsPen(glyph_set)
    glyph_set[name].draw(pen)
    return pen.bounds


def cell_overflow(font: TTFont, names: Iterable[str]) -> list[str]:
    """Names of glyphs whose outline leaves their cell on the left or the right."""
    out: list[str] = []
    for name in names:
        b = _outline_bounds(font, name)
        if b and (b[0] < 0 or b[2] > font["hmtx"][name][0]):
            out.append(name)
    return out


def italic_overflow(font: TTFont) -> tuple[float, float]:
    """Worst overflow of A-Z and 0-9 past the left and the right cell edge, in design units (each >= 0).

    Reported, not judged: slanted capitals lean out of the cell by design.
    """
    cmap = font.getBestCmap()
    left = right = 0.0
    for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789":
        b = _outline_bounds(font, cmap[ord(ch)])
        if b:
            left = max(left, -b[0])
            right = max(right, b[2] - font["hmtx"][cmap[ord(ch)]][0])
    return (left / UPM_SCALE, right / UPM_SCALE)


def han_overflow(font: TTFont) -> list[str]:
    """Han ideographs that leave their double cell or the line, control points included."""
    glyf, hmtx = font["glyf"], font["hmtx"]
    top, bottom = font["hhea"].ascent, font["hhea"].descent
    out: list[str] = []
    for cp, name in font.getBestCmap().items():
        if not any(lo <= cp <= hi for lo, hi in CJK_IDEOGRAPH_RANGES):
            continue
        g = glyf[name]
        if g.numberOfContours and (g.xMin < 0 or g.xMax > hmtx[name][0] or g.yMin < bottom or g.yMax > top):
            out.append(chr(cp))
    return out


def a_grave_too_high(font: TTFont) -> bool:
    """CoreText looks at À to see whether a font leaves its accents enough room, and adds 20% to the line if not."""
    name = font.getBestCmap().get(0xC0)
    return name is not None and font["glyf"][name].yMax > font["hhea"].ascent


def audit_font(ttf_path: Path, member: str = "budapest") -> list[str]:
    errors: list[str] = []
    font = TTFont(str(ttf_path))
    expected_adv = MEMBERS[member]["Regular"].advance * UPM_SCALE

    # 1. Fixed/dual-pitch check (halfwidth = one cell, fullwidth CJK = two)
    if font["post"].isFixedPitch != 1:
        errors.append("post.isFixedPitch is not 1")
    if font["OS/2"].panose.bProportion != 9:
        errors.append(f"OS/2.panose.bProportion is {font['OS/2'].panose.bProportion}, expected 9")

    hmtx = font["hmtx"].metrics
    valid_widths = {expected_adv, expected_adv * 2}
    bad_widths = [(g, w) for g, (w, _) in hmtx.items() if w not in valid_widths]
    if bad_widths:
        errors.append(f"Invalid advance widths (expected {expected_adv} or {expected_adv*2}): {bad_widths[:5]}")

    # 2. Vertical metrics consistency
    hhea = font["hhea"]
    os2 = font["OS/2"]
    if hhea.ascent != os2.sTypoAscender or hhea.descent != os2.sTypoDescender:
        errors.append("hhea and OS/2 typo metrics disagree")
    if not (os2.fsSelection & (1 << 7)):
        errors.append("OS/2 USE_TYPO_METRICS bit not set")
    if a_grave_too_high(font):
        errors.append("À rises above the ascender: macOS then sets every line a fifth further apart")

    # 3. Required Unicode coverage (ASCII, Central European, Box Drawing, Powerline, CJK, Nerd Font)
    cmap = font.getBestCmap()
    required_chars = (
        "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
        " !\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~"
        "ÁÉÍÓÖŐÚÜŰáéíóöőúüűß€—–…•≠≤≥→⇒λ"
        "─│┌┐└┘├┤┬┴┼═║╔╗╚╝╭╮╯╰█▓▒░"
        "\ue0a0\ue0b0\ue0b2"
    )
    missing = [f"U+{ord(c):04X}" for c in required_chars if ord(c) not in cmap]
    if missing:
        errors.append(f"Missing required core codepoints: {missing[:10]}")

    # Check Nerd Font & CJK if present (unified build)
    has_cjk = ord("中") in cmap
    has_nf = 0xE7A8 in cmap
    if has_nf:
        for cp, label in [
            (0xE73C, "Python"), (0xE7A8, "Rust"), (0xF07B, "Folder"),
            (0xF17C, "Linux"), (0xF02A2, "MaterialDesign Git"),
        ]:
            if cp not in cmap:
                errors.append(f"Missing Nerd Font icon {label} U+{cp:04X}")
            elif hmtx[cmap[cp]][0] != expected_adv:
                errors.append(f"Nerd Font icon {label} width != {expected_adv}")

    if has_cjk:
        for ch in "布达佩斯大饭店编程字体，。！？":
            cp = ord(ch)
            if cp not in cmap:
                errors.append(f"Missing CJK glyph '{ch}' U+{cp:04X}")
            elif hmtx[cmap[cp]][0] != expected_adv * 2:
                errors.append(f"CJK glyph '{ch}' width != {expected_adv * 2}")

    # 4. Optical monospace width & sidebearing symmetry check (upright alphanumerics)
    if "Italic" not in ttf_path.name:
        glyf = font["glyf"]
        ga, gg = glyf["a"], glyf["g"]
        wa = ga.xMax - ga.xMin
        wg = gg.xMax - gg.xMin
        ratio = wg / max(wa, 1)
        if not (0.85 <= ratio <= 1.20):
            errors.append(f"Visual width mismatch: 'a'={wa}, 'g'={wg} (ratio={ratio:.2f})")

        min_sb = (24 if "Bold" in ttf_path.name else 30) * UPM_SCALE
        max_asym = 36 * UPM_SCALE
        bad_sb = []
        for ch in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789":
            name = ch if ch.isalpha() else ["zero","one","two","three","four","five","six","seven","eight","nine"][int(ch)]
            g = glyf[name]
            lsb = g.xMin
            rsb = expected_adv - g.xMax
            if lsb < min_sb or rsb < min_sb or abs(lsb - rsb) > max_asym:
                bad_sb.append(f"{ch}(L={lsb},R={rsb})")
        if bad_sb:
            errors.append(f"Sidebearing/symmetry violations: {', '.join(bad_sb[:8])}")

    # 5. GSUB calt ligatures & 2:1 CJK HarfBuzz shaping check
    if "GSUB" not in font:
        errors.append("Missing GSUB table")
    else:
        pil_font = ImageFont.truetype(str(ttf_path), 40)
        w2_ref = pil_font.getlength("ab")
        w3_ref = pil_font.getlength("abc")
        w4_ref = pil_font.getlength("abcd")
        for seq, ref in [
            ("->", w2_ref), ("=>", w2_ref), ("!=", w2_ref), ("|>", w2_ref),
            ("===", w3_ref), ("!==", w3_ref), ("<->", w3_ref), ("-->", w3_ref),
            ("<!--", w4_ref),
        ]:
            got = pil_font.getlength(seq)
            if abs(got - ref) > 0.5:
                errors.append(f"Ligature '{seq}' width {got} != reference {ref}")

        if has_cjk:
            w_cjk = pil_font.getlength("布达佩斯大")
            w_lat = pil_font.getlength("1234567890")
            if abs(w_cjk - w_lat) > 1.0:
                errors.append(f"CJK 2:1 mismatch: 5 Hanzi={w_cjk} vs 10 Latin={w_lat}")

        def _render_bytes(txt: str, feats: list[str] | None) -> bytes:
            im = Image.new("L", (160, 64), 0)
            dr = ImageDraw.Draw(im)
            dr.text((10, 8), txt, fill=255, font=pil_font, features=feats)
            return im.tobytes()

        if _render_bytes("->", None) == _render_bytes("->", ["-calt"]):
            errors.append("Ligature '->' did not visually shape with calt enabled!")
        changed = [run for run in LONG_RUNS if _render_bytes(run, None) != _render_bytes(run, ["-calt"])]
        if changed:
            errors.append(f"Runs of signs that calt does not leave as typed: {' '.join(changed)}")

    # 6. No curve may be flattened into a polyline
    facets = facet_runs(font, latin_glyph_names(font))
    if facets:
        errors.append(f"Polyline facets (flattened curves): {', '.join(facets[:8])}")

    # 7. Upright: every printable ASCII glyph stays inside its cell
    if "Italic" not in ttf_path.name:
        outside = cell_overflow(font, [cmap[cp] for cp in range(0x21, 0x7F) if cp in cmap])
        if outside:
            errors.append(f"Glyphs outside the cell: {', '.join(outside)}")

    # 8. Han ideographs stay inside their double cell and inside the line
    han = han_overflow(font)
    if han:
        errors.append(f"{len(han)} Han ideographs leave their box: {''.join(han[:8])}")

    font.close()
    return errors


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Audit the built Grand Mono fonts.")
    parser.add_argument("--member", choices=[*MEMBERS, "all"], default="all", help="Family member to audit (default: all)")
    parser.add_argument("--ttf-dir", type=Path, default=ROOT / "dist" / "ttf", help="Folder with the .ttf files")
    args = parser.parse_args(argv)

    # The ligature and 2:1 width checks shape text through Pillow, which needs raqm for that.
    if not features.check("raqm"):
        print(RAQM_HINT)
        sys.exit(2)

    ttf_dir = args.ttf_dir
    all_ok = True
    members = list(MEMBERS) if args.member == "all" else [args.member]
    for member, cfg in ((m, c) for m in members for c in MEMBERS[m].values()):
        p = ttf_dir / f"{cfg.postscript_name}.ttf"
        if not p.is_file():
            all_ok = False
            print(f"[FAIL] {p.name}:\n   - file not found in {ttf_dir}")
            continue
        errs = audit_font(p, member)
        if errs:
            all_ok = False
            print(f"[FAIL] {p.name}:")
            for e in errs:
                print(f"   - {e}")
        else:
            font = TTFont(str(p))
            glyf = font["glyf"]
            cm = font.getBestCmap()
            wa = glyf["a"].xMax - glyf["a"].xMin
            wg = glyf["g"].xMax - glyf["g"].xMin
            extras = []
            if 0xE7A8 in cm:
                extras.append("NF")
            if ord("中") in cm:
                extras.append("CJK 2:1")
            tag = " + ".join(["fixed-pitch", "calt"] + extras)
            if cfg.is_italic:
                over_l, over_r = italic_overflow(font)
                tag += f" | italic overflow L={over_l:g} R={over_r:g}"
            print(f"[PASS] {p.name:32s} | {len(font.getGlyphOrder()):5d} glyphs | a={wa} g={wg} | {tag}")
            font.close()

    if not all_ok:
        sys.exit(1)
    print("\nAll QA checks passed!")


if __name__ == "__main__":
    main()
