"""Shared helpers for the Grand Mono test suite."""

from __future__ import annotations

import math
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STYLE_KEYS = ("Regular", "Bold", "Italic", "BoldItalic")

# Fixed timestamp for head.created/modified, so a build depends only on the sources.
BUILD_EPOCH = "1700000000"


def build_lite(member: str, out_dir: Path, src_dir: Path | None = None) -> dict[str, Path]:
    """Build one member's four Latin-only fonts in a subprocess; return {style key: .ttf path}.

    `src_dir` is the directory that holds the `grandmono` package (default: this
    checkout's `src`). The matching .woff2 is at `woff2_of(path)`.
    """
    src_dir = Path(src_dir) if src_dir is not None else ROOT / "src"
    out_dir = Path(out_dir)
    env = dict(os.environ, SOURCE_DATE_EPOCH=BUILD_EPOCH)
    subprocess.run(
        [sys.executable, str(ROOT / "tests" / "_lite_driver.py"), str(src_dir), str(out_dir), member],
        check=True,
        env=env,
    )
    fonts: dict[str, Path] = {}
    for key in STYLE_KEYS:
        matches = sorted((out_dir / "ttf").glob(f"*-{key}.ttf"))
        assert len(matches) == 1, f"expected one {key} font in {out_dir / 'ttf'}, found {matches}"
        fonts[key] = matches[0]
    return fonts


def woff2_of(ttf_path: Path) -> Path:
    """The .woff2 that build_lite wrote next to a .ttf."""
    return ttf_path.parent.parent / "woff2" / (ttf_path.stem + ".woff2")


def shape(path: Path, text: str, features: dict[str, bool] | None = None) -> list[str]:
    """Glyph names after HarfBuzz has shaped `text` with the font at `path`."""
    import uharfbuzz as hb
    from fontTools.ttLib import TTFont

    font = hb.Font(hb.Face(Path(path).read_bytes()))
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, features or {})
    order = TTFont(path, lazy=True).getGlyphOrder()
    return [order[info.codepoint] for info in buf.glyph_infos]


def _serif_donors_missing() -> bool:
    from grandmono.merger import DonorNotFound, resolve_serif_donors

    try:
        resolve_serif_donors("prague")
    except DonorNotFound:
        return True
    return False


def _needs_donors():
    import pytest

    return pytest.mark.skipif(_serif_donors_missing(), reason="The Song and Kaiti donor fonts are not available (see donors/ in the README)")


needs_donors = _needs_donors()


def one_glyph_font(draw):
    """A minimal 2000-UPM font whose only glyph "x" (U+0078, advance 1200) is what draw(pen) draws."""
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen

    pen = TTGlyphPen(None)
    draw(pen)
    glyph = pen.glyph()
    glyph.recalcBounds(None)
    fb = FontBuilder(2000, isTTF=True)
    fb.setupGlyphOrder([".notdef", "x"])
    fb.setupCharacterMap({0x78: "x"})
    fb.setupGlyf({".notdef": TTGlyphPen(None).glyph(), "x": glyph})
    # lsb = xMin, as in a real font: a renderer shifts the outline by (lsb - xMin)
    fb.setupHorizontalMetrics({".notdef": (1200, 0), "x": (1200, glyph.xMin)})
    fb.setupHorizontalHeader(ascent=1760, descent=-480)
    fb.setupNameTable({"familyName": "Test", "styleName": "Regular"})
    fb.setupOS2()
    fb.setupPost()
    return fb.font


def _needs_raqm():
    import pytest
    from PIL import features

    return pytest.mark.skipif(not features.check("raqm"), reason="Pillow has no raqm (HarfBuzz) support")


needs_raqm = _needs_raqm()


def sb(font, ch: str) -> tuple[float, float]:
    """Left and right sidebearing of a character, in design units (font units / 2).

    Measured like scripts/qa.py does: from the glyph's stored xMin / xMax.
    """
    glyph = font["glyf"][font.getBestCmap()[ord(ch)]]
    advance = font["hmtx"][font.getBestCmap()[ord(ch)]][0]
    return (glyph.xMin / 2, (advance - glyph.xMax) / 2)


def width(font, ch: str) -> float:
    """Width of a character's bounding box, in design units."""
    glyph = font["glyf"][font.getBestCmap()[ord(ch)]]
    return (glyph.xMax - glyph.xMin) / 2


def contours(font, name: str) -> list[tuple[list, list]]:
    """[(points, on-curve flags)] of a glyph."""
    coords, ends, flags = font["glyf"][name].getCoordinates(font["glyf"])
    starts = [0] + [e + 1 for e in ends[:-1]]
    return [(list(coords[a:e + 1]), [flags[k] & 1 for k in range(a, e + 1)]) for a, e in zip(starts, ends)]


def counters(path: Path, ch: str, px: int = 200, features: list[str] | None = None) -> list[float]:
    """Height of the middle of every white area a character encloses, in design units."""
    from PIL import Image, ImageChops, ImageDraw, ImageFont

    base = px * 11 // 10
    im = Image.new("L", (px, px * 3 // 2), 0)
    ImageDraw.Draw(im).text((px // 5, base), ch, font=ImageFont.truetype(str(path), px), fill=255, anchor="ls", features=features)
    im = im.point(lambda v: 255 * (v > 127))
    ImageDraw.floodfill(im, (0, 0), 255)  # the white around the character
    found = []
    while (white := im.tobytes().find(0)) >= 0:
        before = im.copy()
        ImageDraw.floodfill(im, (white % px, white // px), 255)
        _, y0, _, y1 = ImageChops.difference(im, before).getbbox()
        found.append((base - (y0 + y1) / 2) / px * 1000)
    return found


def white_areas(im) -> list[int]:
    """Size in pixels of every white area the ink of a picture encloses (ink 255, white 0)."""
    w, h = im.size
    data, group, size, last = im.tobytes(), {0: 0}, {0: 0}, [(0, w, 0)]  # group 0: the white around the glyph

    def first(i):
        while group[i] != i:
            i = group[i]
        return i

    for y in range(h):  # row by row: a run of white joins the runs it touches in the row before
        row, runs, x = data[y * w:(y + 1) * w], [], 0
        while (a := row.find(b"\0", x)) >= 0:
            x = row.find(b"\xff", a)
            x = w if x < 0 else x
            i = 0 if a == 0 or x == w or y == h - 1 else len(group)
            group[i], size[i] = i, size.get(i, 0) + x - a
            for b, c, j in last:
                if b < x and a < c and (j := first(j)) != (k := first(i)):
                    low, high = sorted((j, k))
                    group[high] = low
                    size[low] += size[high]
            runs.append((a, x, i))
        last = runs
    return [size[i] for i in group if i and group[i] == i]


# Where to measure a level stroke: how far into the character (share of its width), and which stroke from the top.
_LEVEL_STROKES = {
    "e": (0.55, 1), "z": (0.45, 0), "n": (0.55, 0), "m": (0.33, 0), "o": (0.50, 0), "s": (0.50, 0),
    "A": (0.50, 1), "E": (0.55, 0), "F": (0.55, 0), "H": (0.50, 0), "L": (0.60, 0), "T": (0.20, 0), "Z": (0.40, 0),
    "2": (0.60, -1), "4": (0.35, 1), "5": (0.60, 0), "7": (0.40, 0),
}


def level_strokes(path: Path) -> dict[str, float]:
    """Thickness of one level stroke of many characters, in design units, measured on renderings of 1000 px per em."""
    from fontTools.ttLib import TTFont
    from PIL import Image, ImageDraw, ImageFont

    font = ImageFont.truetype(str(path), 1000)
    slant = -math.tan(math.radians(TTFont(path, lazy=True)["post"].italicAngle))
    out = {}
    for ch, (share, which) in _LEVEL_STROKES.items():
        im = Image.new("L", (900, 1300), 0)
        ImageDraw.Draw(im).text((150, 950), ch, font=font, fill=255, anchor="ls")
        im = im.transform(im.size, Image.AFFINE, (1, -slant, slant * 950, 0, 1, 0), Image.BILINEAR)  # stand it up
        x0, _, x1, _ = im.getbbox()
        runs = []
        for d in range(-4, 5):  # the median of nine columns: a joint nearby does not count
            x = int(x0 + (share + d * 0.012) * (x1 - x0))
            column = bytes(255 * (v > 127) for v in im.crop((x, 0, x + 1, im.height)).tobytes())
            strokes = [len(run) for run in column.split(b"\0") if run]
            runs.append(strokes[min(which, len(strokes) - 1)])
        out[ch] = sorted(runs)[len(runs) // 2]
    return out


def light_lines(path: Path, chars: str, sizes, zoom: int = 8) -> list[tuple[str, int]]:
    """(character, px) wherever a small rendering is lighter inside a stroke that is solid when drawn big.

    Pillow renders like the author's terminal: FreeType, grayscale, auto-hinted. Two outlines that
    only just meet come apart there. Drawn `zoom` times bigger and scaled down, the same place is black.
    Such a line has ink on both sides. An edge has not, and hinting may move it by more than a pixel.
    """
    from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

    def draw(ch: str, size: int, scale: int):
        im = Image.new("L", (2 * size * scale, 2 * size * scale), 0)
        font = ImageFont.truetype(str(path), size * scale)
        ImageDraw.Draw(im).text((size // 2 * scale, size * 3 // 2 * scale), ch, font=font, fill=255, anchor="ls")
        return im

    def between(ink):
        """Pixels with ink on two opposite sides, at most two pixels away."""
        out = Image.new("L", ink.size, 0)
        for dx, dy in ((1, 0), (0, 1), (1, 1), (1, -1)):
            sides = [
                ImageChops.lighter(ImageChops.offset(ink, k * dx, k * dy), ImageChops.offset(ink, 2 * k * dx, 2 * k * dy))
                for k in (1, -1)
            ]
            out = ImageChops.lighter(out, ImageChops.multiply(*sides))
        return out

    found = []
    for size in sizes:
        for ch in chars:
            # pixels whose neighbours are solid too
            inside = draw(ch, size, zoom).reduce(zoom).filter(ImageFilter.MinFilter(3)).point(lambda v: 255 * (v >= 250))
            small = draw(ch, size, 1)
            light = ImageChops.multiply(small.point(lambda v: 255 * (v < 215)), between(small.point(lambda v: 255 * (v >= 215))))
            if ImageChops.multiply(inside, light).histogram()[255] >= 2:
                found.append((ch, size))
    return found


def shared_box_glyphs(style) -> dict:
    """Box drawing, blocks and Powerline as the module all members share draws them in this style's cell."""
    from grandmono.builder import _canvas_to_ttglyph
    from grandmono.glyphs.box_drawing import build_box_drawing_and_powerline

    glyphs, _ = build_box_drawing_and_powerline(style)
    out = {name: _canvas_to_ttglyph(canvas) for name, canvas in glyphs.items()}
    for glyph in out.values():
        glyph.recalcBounds(None)
    return out
