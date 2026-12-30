#!/usr/bin/env python3
"""Did anything that was there before change? Compares two folders of compiled Grand Mono fonts.

    python3 scripts/compare_fonts.py OLD_DIR NEW_DIR

For every font in OLD_DIR it checks the outline and the width of each glyph, the glyph of each character and the
substitutions against the font of the same name in NEW_DIR, and lists the characters that are new. It fails if anything
old has changed or gone: so letters can be added to a member with the proof that they are all that is new.
"""

from __future__ import annotations

import argparse
import io
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import zip_longest
from pathlib import Path

from fontTools.ttLib import TTFont


def _partners(a: TTFont, b: TTFont) -> dict[str, str | None]:
    """The glyph of b for every glyph of a.

    Complete fonts carry no glyph names. There the characters tell which one it is, and the order for a glyph without one.
    """
    was, now = a.getBestCmap(), b.getBestCmap()
    partner = {n: now.get(cp) for cp, n in was.items()}
    bare = [n for n in a.getGlyphOrder() if n not in partner]
    if a["post"].formatType == 3.0:
        coded = set(now.values())
        others = [n for n in b.getGlyphOrder() if n not in coded]
        partner.update((n, m) for n, m in zip_longest(bare, others) if n is not None)
    else:
        names = set(b.getGlyphOrder())
        partner.update((n, n if n in names else None) for n in bare)
    return partner


def _same_outline(a, b, name: str, partner: str) -> bool:
    x, y = a.glyphs[name], b.glyphs[partner]
    raw = getattr(x, "data", None), getattr(y, "data", None)
    if raw[0] is not None and raw[0] == raw[1] and raw[0][:1] < b"\x80":  # the same bytes, unless they name other glyphs by number
        return True
    (points, ends, flags), (points_b, ends_b, flags_b) = a[name].getCoordinates(a), b[partner].getCoordinates(b)
    return points == points_b and list(ends) == list(ends_b) and bytes(flags) == bytes(flags_b)


def _substitutions(font: TTFont, names: dict[str, str | None]) -> str:
    """GSUB as text, with other names for its glyphs."""
    if "GSUB" not in font:
        return ""
    out = io.StringIO()
    font.saveXML(out, tables=["GSUB"], writeVersion=False)
    return re.sub(r'"([^"]*)"', lambda m: '"' + ",".join(str(names.get(n, n)) for n in m[1].split(",")) + '"', out.getvalue())


def compare(old: Path, new: Path) -> tuple[list[str], str]:
    """(what changed, the characters that are new)"""
    if not new.is_file():
        return ["the font is missing"], ""
    a, b = TTFont(old, lazy=True), TTFont(new, lazy=True)
    was, now, partner = a.getBestCmap(), b.getBestCmap(), _partners(a, b)
    both = {n: m for n, m in partner.items() if m is not None}
    changed = [f"{n} is gone" for n in partner if n not in both]
    changed += [f"{n} has another width" for n, m in both.items() if a["hmtx"][n] != b["hmtx"][m]]
    changed += [f"{n} has another outline" for n, m in both.items() if not _same_outline(a["glyf"], b["glyf"], n, m)]
    changed += [f"U+{cp:04X} shows another glyph" for cp, n in was.items() if n in both and now.get(cp) != both[n]]
    if _substitutions(a, partner) != _substitutions(b, {}):
        changed.append("the substitutions are not the same")
    return changed, "".join(chr(cp) for cp in sorted(set(now) - set(was)))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("old", type=Path, help="folder with the fonts as they were")
    ap.add_argument("new", type=Path, help="folder with the fonts to check")
    args = ap.parse_args(argv)
    fonts = sorted(args.old.glob("*.ttf"))
    if not fonts:
        ap.error(f"no .ttf files in {args.old}")
    failed = 0
    with ProcessPoolExecutor() as pool:
        for font, (changed, more) in zip(fonts, pool.map(compare, fonts, [args.new / f.name for f in fonts])):
            failed += bool(changed)
            print(f"{'CHANGED' if changed else 'as before'}  {font.stem}: {len(more)} new characters {more}")
            for line in changed[:20]:
                print(f"    {line}")
            if len(changed) > 20:
                print(f"    and {len(changed) - 20} more")
    print(f"{failed} of {len(fonts)} fonts changed" if failed else f"Nothing old has changed in {len(fonts)} fonts.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
