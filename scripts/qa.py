#!/usr/bin/env python3
"""Automated font quality assurance for Budapest Mono."""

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

    # 1. Fixed pitch check
    if font["post"].isFixedPitch != 1:
        errors.append("post.isFixedPitch is not 1")
    if font["OS/2"].panose.bProportion != 9:
        errors.append(f"OS/2.panose.bProportion is {font['OS/2'].panose.bProportion}, expected 9")

    hmtx = font["hmtx"].metrics
    bad_widths = [(g, w) for g, (w, _) in hmtx.items() if w != expected_adv]
    if bad_widths:
        errors.append(f"Non-monospace advance widths: {bad_widths[:5]}")

    # 2. Vertical metrics consistency
    hhea = font["hhea"]
    os2 = font["OS/2"]
    if hhea.ascent != os2.sTypoAscender or hhea.descent != os2.sTypoDescender:
        errors.append("hhea and OS/2 typo metrics disagree")
    if not (os2.fsSelection & (1 << 7)):
        errors.append("OS/2 USE_TYPO_METRICS bit not set")

    # 3. Required Unicode coverage
    cmap = font.getBestCmap()
    required_chars = (
        "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
        " !\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~"
        "ÁÉÍÓÖŐÚÜŰáéíóöőúüűß€—–…•≠≤≥→⇒λ"
        "─│┌┐└┘├┤┬┴┼═║╔╗╚╝╭╮╯╰█▓▒░"
        "\ue0a0\ue0b0\ue0b2"
    )
    missing = [f"U+{ord(c):04X} ({c})" for c in required_chars if ord(c) not in cmap]
    if missing:
        errors.append(f"Missing required codepoints: {missing[:10]}")

    # 4. Optical monospace width & sidebearing symmetry check (upright alphanumerics!)
    if "Italic" not in ttf_path.name:
        glyf = font["glyf"]
        ga, gg = glyf["a"], glyf["g"]
        wa = ga.xMax - ga.xMin
        wg = gg.xMax - gg.xMin
        ratio = wg / max(wa, 1)
        if not (0.85 <= ratio <= 1.20):
            errors.append(f"Visual width mismatch: 'a'={wa}, 'g'={wg} (ratio={ratio:.2f})")

        # Guard against negative sidebearings, edge collisions, or asymmetric shifts!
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

    # 5. GSUB calt ligatures exist & HarfBuzz shaping preserves strict monospace width!
    if "GSUB" not in font:
        errors.append("Missing GSUB table")
    else:
        pil_font = ImageFont.truetype(str(ttf_path), 40)
        # Verify 2-char, 3-char, 4-char ligatures have EXACT same advance as plain letters!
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

        # Verify pixel output of '->' actually differs from 'calt' disabled!
        def _render_bytes(txt: str, feats: list[str] | None) -> bytes:
            im = Image.new("L", (160, 64), 0)
            dr = ImageDraw.Draw(im)
            dr.text((10, 8), txt, fill=255, font=pil_font, features=feats)
            return im.tobytes()

        if _render_bytes("->", None) == _render_bytes("->", ["-calt"]):
            errors.append("Ligature '->' did not visually shape with calt enabled!")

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
            wa = glyf["a"].xMax - glyf["a"].xMin
            wg = glyf["g"].xMax - glyf["g"].xMin
            print(f"[PASS] {p.name:28s} | a_width={wa}, g_width={wg} | fixed-pitch + calt verified")

    if not all_ok:
        sys.exit(1)
    print("\nAll QA checks passed!")


if __name__ == "__main__":
    main()
