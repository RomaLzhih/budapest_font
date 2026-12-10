#!/usr/bin/env python3
"""Build all 4 Budapest Mono styles into dist/ttf/ and dist/woff2/."""

from __future__ import annotations

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from budapest.builder import build_font  # noqa: E402
from budapest.metrics import STYLES  # noqa: E402


def main() -> None:
    t0 = time.perf_counter()
    ttf_dir = ROOT / "dist" / "ttf"
    woff2_dir = ROOT / "dist" / "woff2"

    for key, cfg in STYLES.items():
        out_ttf = ttf_dir / f"{cfg.postscript_name}.ttf"
        out_woff2 = woff2_dir / f"{cfg.postscript_name}.woff2"
        info = build_font(cfg, out_ttf, out_woff2)
        ttf_kb = out_ttf.stat().st_size / 1024
        w2_kb = out_woff2.stat().st_size / 1024
        print(
            f"[OK] {info['style']:26s} | {info['glyph_count']:3d} glyphs "
            f"| {info['cmap_count']:3d} codepoints | TTF {ttf_kb:5.1f} KB | WOFF2 {w2_kb:5.1f} KB"
        )

    dt = time.perf_counter() - t0
    print(f"\nBuilt all {len(STYLES)} styles in {dt:.2f}s -> {ttf_dir}")


if __name__ == "__main__":
    main()
