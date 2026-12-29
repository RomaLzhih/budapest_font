"""Shared helpers for the Budapest Mono test suite."""

from __future__ import annotations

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

    `src_dir` is the directory that holds the `budapest` package (default: this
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


def _beitie_donors_missing() -> bool:
    from budapest.merger import DonorNotFound, resolve_beitie_donors

    try:
        resolve_beitie_donors()
    except DonorNotFound:
        return True
    return False


def _needs_donors():
    import pytest

    return pytest.mark.skipif(_beitie_donors_missing(), reason="Beitie donor fonts are not available (see donors/ in the README)")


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
    """Box drawing, blocks and Powerline as the module both members share draws them in this style's cell."""
    from budapest.builder import _canvas_to_ttglyph
    from budapest.glyphs.box_drawing import build_box_drawing_and_powerline

    glyphs, _ = build_box_drawing_and_powerline(style)
    out = {name: _canvas_to_ttglyph(canvas) for name, canvas in glyphs.items()}
    for glyph in out.values():
        glyph.recalcBounds(None)
    return out


def stroke_folds(build, style, samples=48):
    """Build glyphs with build(style) and list where a stroke is wider than its bend allows.

    Where the path of a stroke bends with a radius smaller than half the stroke's width, the
    inner edge of the stroke folds back on itself, and the outline gets a nick there. Returns
    (glyph name, u0, u1, ratio, (x, y)) per folded stretch: u0..u1 is where it lies along the
    stroke (0 = start, 1 = end), ratio = half width / bend radius at its worst point (x, y).
    """
    import math

    from budapest import drawing
    from budapest.beitie import kit

    calls, target = [], [None]
    real_chain, real_stroke, real_arc = drawing.GlyphCanvas.stroke_cubic_chain, kit.stroke, kit.arc

    def chain(self, segments, v_stem, h_stem=None, **kw):
        calls.append((target[0] if target[0] is not None else id(self), list(segments), v_stem, h_stem, dict(kw)))
        return real_chain(self, segments, v_stem, h_stem, **kw)

    def via(real):
        def wrapper(g, *args, **kw):
            target[0] = id(g)
            try:
                return real(g, *args, **kw)
            finally:
                target[0] = None
        return wrapper

    drawing.GlyphCanvas.stroke_cubic_chain, kit.stroke, kit.arc = chain, via(real_stroke), via(real_arc)
    try:
        glyphs = build(style)
    finally:
        drawing.GlyphCanvas.stroke_cubic_chain, kit.stroke, kit.arc = real_chain, real_stroke, real_arc
    names = {id(canvas): name for name, canvas in glyphs.items()}

    found = []
    for owner, segments, v_stem, h_stem, kw in calls:
        if kw.get("nib_angle_deg") is not None or not segments:
            continue
        h_stem = v_stem if h_stem is None else h_stem
        t_start, t_end = kw.get("taper_start", 1.0), kw.get("taper_end", 1.0)
        span, closed = kw.get("taper_span", 0.22), kw.get("closed", False)
        rows = []  # (point, unit tangent, curvature)
        for si, (p0, p1, p2, p3) in enumerate(segments):
            for k in range(0 if si == 0 else 1, samples + 1):
                t = k / samples
                pt = drawing._eval_cubic(p0, p1, p2, p3, t)
                d1 = drawing._eval_cubic_deriv(p0, p1, p2, p3, t)
                d2 = tuple(6 * (1 - t) * (p2[i] - 2 * p1[i] + p0[i]) + 6 * t * (p3[i] - 2 * p2[i] + p1[i]) for i in (0, 1))
                speed = math.hypot(*d1)
                if speed < 1e-9:
                    continue
                rows.append((pt, (d1[0] / speed, d1[1] / speed), abs(d1[0] * d2[1] - d1[1] * d2[0]) / speed ** 3))
        length = [0.0]
        for a, b in zip(rows, rows[1:]):
            length.append(length[-1] + math.dist(a[0], b[0]))
        total = max(length[-1], 1e-9)
        run = None
        for (pt, tan, curv), s in zip(rows + [(None, None, 0.0)], length + [total]):
            ratio = 0.0
            if pt is not None:
                u, scale = s / total, 1.0
                if not closed:
                    if t_start != 1.0 and u < span:
                        f = u / span
                        scale *= t_start + (1.0 - t_start) * f * f * (3.0 - 2.0 * f)
                    if t_end != 1.0 and u > 1.0 - span:
                        f = (1.0 - u) / span
                        scale *= t_end + (1.0 - t_end) * f * f * (3.0 - 2.0 * f)
                ratio = curv * drawing._half_width_for_tangent(tan[0], tan[1], v_stem, h_stem) * scale
            if ratio > 1.0:
                run = [u, u, ratio, pt] if run is None else [run[0], u, *max((run[2], run[3]), (ratio, pt))]
            elif run is not None:
                found.append((names.get(owner, "?"), round(run[0], 3), round(run[1], 3), round(run[2], 2),
                              (round(run[3][0]), round(run[3][1]))))
                run = None
    return found
