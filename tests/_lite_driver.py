"""Build the Latin-only fonts of one family member from a given source tree.

Usage: python _lite_driver.py <src_dir> <out_dir> [member]

`member` defaults to "plaque". The tests run this in a subprocess with
SOURCE_DATE_EPOCH set, so two builds of the same sources are byte-identical.
"""

from __future__ import annotations

import sys
from pathlib import Path


def main(argv: list[str]) -> None:
    src_dir = Path(argv[0]).resolve()
    out_dir = Path(argv[1]).resolve()
    member = argv[2] if len(argv) > 2 else "plaque"

    sys.path.insert(0, str(src_dir))
    from budapest import metrics
    from budapest.builder import build_font

    styles = metrics.STYLES if member in ("plaque", "original") else metrics.MEMBERS[member]
    (out_dir / "ttf").mkdir(parents=True, exist_ok=True)
    (out_dir / "woff2").mkdir(parents=True, exist_ok=True)
    for cfg in styles.values():
        build_font(
            cfg,
            out_dir / "ttf" / f"{cfg.postscript_name}.ttf",
            out_dir / "woff2" / f"{cfg.postscript_name}.woff2",
        )


if __name__ == "__main__":
    main(sys.argv[1:])
