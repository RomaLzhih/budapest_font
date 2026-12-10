#!/usr/bin/env python3
"""Automated font quality assurance for Budapest Mono (Latin + 2:1 CJK + Nerd Font v3)."""

from __future__ import annotations

import sys
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from budapest.builder import UPM_SCALE  # noqa: E402
from budapest.metrics import STYLES  # noqa: E402


def audit_font(ttf_path: Path, expected_adv: int = 600 * UPM_SCALE) -> list[str]:
    errors: list[str] = []
    font = TTFont(str(ttf_path))

    # 1. Fixed/dual-pitch check (halfwidth = 1200, fullwidth CJK = 2400)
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

    font.close()
    return errors


def main() -> None:
    ttf_dir = ROOT / "dist" / "ttf"
    all_ok = True
    for cfg in STYLES.values():
        p = ttf_dir / f"{cfg.postscript_name}.ttf"
        errs = audit_font(p, expected_adv=cfg.advance * UPM_SCALE)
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
            print(f"[PASS] {p.name:28s} | {len(font.getGlyphOrder()):5d} glyphs | a={wa} g={wg} | {tag}")
            font.close()

    if not all_ok:
        sys.exit(1)
    print("\nAll QA checks passed!")


if __name__ == "__main__":
    main()
