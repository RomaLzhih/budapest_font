#!/usr/bin/env python3
"""Build the Grand Mono family into dist/ttf/ and dist/woff2/.

The family has six members, each with four styles:
  budapest    Grand Mono Budapest     (GrandMonoBudapest-*.ttf)
  prague      Grand Mono Prague       (GrandMonoPrague-*.ttf)
  london      Grand Mono London       (GrandMonoLondon-*.ttf)
  paris       Grand Mono Paris        (GrandMonoParis-*.ttf)
  milan       Grand Mono Milan        (GrandMonoMilan-*.ttf)
  copenhagen  Grand Mono Copenhagen   (GrandMonoCopenhagen-*.ttf)

By default builds all members complete (Latin + 2:1 Chinese CJK + 10,380+ Nerd
Font v3 icons + 35+ programming ligatures) into dist/ttf/, plus lightweight
Latin web fonts in dist/woff2/ for the browser specimen.

  --member NAME                  which member to build: one of the six, or all (default)
  --out-dir PATH                 write <PATH>/ttf and <PATH>/woff2 instead of dist/
  --lite                         skip CJK & Nerd Font merging for rapid Latin iteration
  --styles Regular Bold ...      only these styles

A complete build needs donor fonts. All donors of every selected member are
checked before anything is written; if one is missing nothing is built.
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import grandmono.merger as merger  # noqa: E402
from grandmono.builder import build_font  # noqa: E402
from grandmono.metrics import MEMBERS  # noqa: E402


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Build the Grand Mono font family.")
    parser.add_argument("--member", choices=[*MEMBERS, "all"], default="all", help="Family member to build (default: all)")
    parser.add_argument("--out-dir", type=Path, default=ROOT / "dist", help="Output folder (default: dist)")
    parser.add_argument("--lite", action="store_true", help="Build Latin-only core without CJK/Nerd Font merge")
    parser.add_argument("--styles", nargs="*", default=None, help="Optional subset of styles")
    args = parser.parse_args(argv)

    members = list(MEMBERS) if args.member == "all" else [args.member]

    # A complete build reads donor fonts. Make sure all of them are there before writing anything.
    if not args.lite:
        problems: list[str] = []
        for member in members:
            try:
                merger.check_donors(member)
            except merger.DonorNotFound as exc:
                problems.append(str(exc))
        if problems:
            print("\n\n".join(problems))
            print("\nNothing was built. Use --member to build a single member, or --lite for Latin only.")
            sys.exit(2)

    t0 = time.perf_counter()
    ttf_dir = args.out_dir / "ttf"
    woff2_dir = args.out_dir / "woff2"
    built = 0

    for member in members:
        selected = {k: v for k, v in MEMBERS[member].items() if not args.styles or k in args.styles}
        for key, cfg in selected.items():
            t1 = time.perf_counter()
            out_ttf = ttf_dir / f"{cfg.postscript_name}.ttf"
            out_woff2 = woff2_dir / f"{cfg.postscript_name}.woff2"
            info = build_font(cfg, out_ttf, out_woff2)
            if not args.lite:
                merged = merger.build_variant(
                    out_ttf,
                    cfg,
                    out_ttf,
                    include_nf=True,
                    include_cjk=True,
                    family_name=cfg.family_name,
                    ps_prefix=cfg.postscript_name.split("-")[0],
                )
                w2_kb = out_woff2.stat().st_size / 1024
                print(
                    f"[OK] {cfg.postscript_name:28s} | {merged['glyphs']:5d} glyphs "
                    f"(+{merged['nf_added']} NF +{merged['cjk_added']} CJK) "
                    f"| TTF {merged['size_mb']:5.2f} MB | WOFF2 {w2_kb:5.1f} KB ({time.perf_counter()-t1:.1f}s)"
                )
            else:
                ttf_kb = out_ttf.stat().st_size / 1024
                w2_kb = out_woff2.stat().st_size / 1024
                print(
                    f"[OK] {cfg.postscript_name:28s} | {info['glyph_count']:3d} glyphs "
                    f"| {info['cmap_count']:3d} codepoints | TTF {ttf_kb:5.1f} KB | WOFF2 {w2_kb:5.1f} KB"
                )
            built += 1

    dt = time.perf_counter() - t0
    print(f"\nBuilt {built} style(s) in {dt:.2f}s -> {ttf_dir}")


if __name__ == "__main__":
    main()
