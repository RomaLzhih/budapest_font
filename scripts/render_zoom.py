#!/usr/bin/env python3
"""Render large proof lines of one or more fonts, to inspect curves and joins up close.

    python scripts/render_zoom.py --ttf A.ttf --ttf B.ttf --text "aces CGS" --size 200 --out proof.png
    python scripts/render_zoom.py --member beitie            # the Beitie zoom specimen

One block per font, one line per --text. With --member the fonts are read from
--ttf-dir (default dist/ttf): Regular and Italic, or the one style given with --style.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, features

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from budapest.metrics import MEMBERS  # noqa: E402
from qa import RAQM_HINT  # noqa: E402

PAPER = (253, 250, 246)
INK = (21, 18, 15)
MUTED = (133, 122, 104)
DEFAULT_TEXT = "aces CGS 2569 &@"



def have_raqm() -> bool:
    return bool(features.check("raqm"))


def render(fonts: list[Path], texts: list[str], size: int, feats: list[str], out: Path) -> None:
    engine = ImageFont.Layout.RAQM if have_raqm() else ImageFont.Layout.BASIC
    margin = max(24, size // 5)
    label_font = ImageFont.load_default(size=max(14, size // 12))
    label_h = max(14, size // 12) + margin // 3
    line_h = int(size * 1.24)

    blocks = []
    width = 0
    for path in fonts:
        font = ImageFont.truetype(str(path), size, layout_engine=engine)
        kwargs = {"features": [f"{f}=1" for f in feats]} if feats else {}
        for text in texts:
            width = max(width, int(font.getlength(text, **kwargs)))
        blocks.append((path, font, kwargs))

    height = margin + len(blocks) * (label_h + len(texts) * line_h + margin // 2) + margin // 2
    im = Image.new("RGB", (width + 2 * margin, height), PAPER)
    dr = ImageDraw.Draw(im)
    y = margin
    for path, font, kwargs in blocks:
        dr.text((margin, y), path.stem, fill=MUTED, font=label_font)
        y += label_h
        for text in texts:
            dr.text((margin, y), text, fill=INK, font=font, **kwargs)
            y += line_h
        y += margin // 2
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out)
    print(f"[OK] {out}  ({im.width}x{im.height})")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ttf", action="append", type=Path, default=[], help="font file (repeatable: one block per font)")
    ap.add_argument("--member", choices=sorted(MEMBERS), help="take the fonts of this family member from --ttf-dir")
    ap.add_argument("--style", choices=["Regular", "Bold", "Italic", "BoldItalic"], help="with --member: only this style")
    ap.add_argument("--ttf-dir", type=Path, default=ROOT / "dist" / "ttf", help="with --member: where its fonts are")
    ap.add_argument("--text", action="append", default=[], help=f'line to render (repeatable; default "{DEFAULT_TEXT}")')
    ap.add_argument("--size", type=int, default=280, help="font size in pixels (default 280)")
    ap.add_argument("--features", default="", help="comma-separated OpenType features to switch on, e.g. ss01,zero")
    ap.add_argument("--out", type=Path, help="output PNG (may be left out only with --member beitie)")
    args = ap.parse_args(argv)

    fonts = list(args.ttf)
    if args.member:
        styles = MEMBERS[args.member]
        keys = [args.style] if args.style else ["Regular", "Italic"]
        fonts += [args.ttf_dir / f"{styles[k].postscript_name}.ttf" for k in keys]
    if not fonts:
        ap.error("give --ttf or --member")
    missing = [p for p in fonts if not p.is_file()]
    if missing:
        ap.error("font file not found: " + ", ".join(str(p) for p in missing))

    out = args.out
    if out is None:
        if args.member != "beitie" or args.ttf:
            ap.error("--out is required (it may be left out only with --member beitie)")
        out = ROOT / "specimen" / "renders" / "beitie_hidpi_curves_zoom.png"

    feats = [f for f in args.features.split(",") if f]
    if feats and not have_raqm():
        print(RAQM_HINT)
        return 2

    render(fonts, args.text or [DEFAULT_TEXT], args.size, feats, out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
