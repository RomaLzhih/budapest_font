#!/usr/bin/env python3
"""Build all 4 Budapest Mono styles into dist/ttf/ and dist/woff2/.

By default builds the complete unified Budapest Mono family (Latin + 2:1 Chinese CJK
+ 10,380+ Nerd Font v3 icons + 35+ programming ligatures) into dist/ttf/, plus
lightweight Latin web fonts in dist/woff2/ for the browser specimen.
Pass --lite to skip CJK & Nerd Font merging for rapid Latin iteration.
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from budapest.builder import build_font  # noqa: E402
from budapest.merger import build_variant  # noqa: E402
from budapest.metrics import STYLES  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Budapest Mono font family.")
    parser.add_argument("--lite", action="store_true", help="Build Latin-only core without CJK/Nerd Font merge")
    parser.add_argument("--styles", nargs="*", default=None, help="Optional subset of styles")
    args = parser.parse_args()

    t0 = time.perf_counter()
    ttf_dir = ROOT / "dist" / "ttf"
    woff2_dir = ROOT / "dist" / "woff2"
    selected = {k: v for k, v in STYLES.items() if not args.styles or k in args.styles}

    for key, cfg in selected.items():
        t1 = time.perf_counter()
        out_ttf = ttf_dir / f"{cfg.postscript_name}.ttf"
        out_woff2 = woff2_dir / f"{cfg.postscript_name}.woff2"
        info = build_font(cfg, out_ttf, out_woff2)
        if not args.lite:
            merged = build_variant(
                out_ttf,
                cfg,
                out_ttf,
                include_nf=True,
                include_cjk=True,
                family_name=cfg.family_name,
                ps_prefix="BudapestMono",
            )
            w2_kb = out_woff2.stat().st_size / 1024
            print(
                f"[OK] {cfg.postscript_name:26s} | {merged['glyphs']:5d} glyphs "
                f"(+{merged['nf_added']} NF +{merged['cjk_added']} CJK) "
                f"| TTF {merged['size_mb']:5.2f} MB | WOFF2 {w2_kb:5.1f} KB ({time.perf_counter()-t1:.1f}s)"
            )
        else:
            ttf_kb = out_ttf.stat().st_size / 1024
            w2_kb = out_woff2.stat().st_size / 1024
            print(
                f"[OK] {info['style']:26s} | {info['glyph_count']:3d} glyphs "
                f"| {info['cmap_count']:3d} codepoints | TTF {ttf_kb:5.1f} KB | WOFF2 {w2_kb:5.1f} KB"
            )

    dt = time.perf_counter() - t0
    print(f"\nBuilt {len(selected)} style(s) in {dt:.2f}s -> {ttf_dir}")


if __name__ == "__main__":
    main()
