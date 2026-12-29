#!/usr/bin/env python3
"""Render high-DPI specimen sheets from the compiled Budapest Mono .ttf fonts.

Uses Pillow + FreeType + HarfBuzz (raqm) so every glyph, cursive italic,
stylistic set, and programming ligature is verified exactly as real editors
and terminals shape it.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from budapest.metrics import MEMBERS  # noqa: E402

TTF_DIR = ROOT / "dist" / "ttf"
OUT_DIR = ROOT / "specimen" / "renders"

# Grand Budapest Hotel palette (RGB 0..255)
BG_CREAM    = (249, 241, 235)
CARD_LIGHT  = (255, 252, 249)
CARD_DARK   = (37, 26, 39)
ROSE_PINK   = (229, 160, 170)
GOLD_BRASS  = (196, 150, 71)
BURGUNDY    = (112, 35, 56)
INK_DARK    = (44, 30, 42)
INK_MUTED   = (120, 92, 108)
SYN_CREAM   = (246, 238, 230)
SYN_PINK    = (243, 173, 185)
SYN_GOLD    = (241, 200, 116)
SYN_MINT    = (162, 218, 199)
SYN_COMMENT = (185, 157, 190)
SYN_BLUE    = (166, 198, 235)
BANNER      = BURGUNDY
GRID_LINE   = (235, 222, 218)
GUIDE_LINE  = (235, 210, 215)

# --- family members -------------------------------------------------------
# The constants above are the Plaque member's. configure() points the module
# at another member: its font files, its titles and (for Beitie) its palette.
FONT_PREFIX = "BudapestMonoPlaque"
OUT_PREFIX = ""
TITLE = "BUDAPEST MONO PLAQUE"
SUBTITLE = "Engraved Calling Card  ·  Fountain-Pen Cursive Italic  ·  660 em Fixed-Pitch"
CELL = MEMBERS["plaque"]["Regular"].advance
LADDER = (13, 15, 17, 20, 24, 28)  # px; in a 660 cell the line at 30 px is wider than the card
TUI_SIZE = 27.25  # px; the cell is just under 18 px, so Pillow, which starts every glyph on a whole pixel, leaves no gaps

BEITIE_THEME = {
    "BG_CREAM": (243, 236, 223),     # paper  #f3ecdf
    "CARD_LIGHT": (250, 246, 237),   # card   #faf6ed
    "CARD_DARK": (21, 18, 15),       # ink    #15120f
    "BANNER": (21, 18, 15),
    "ROSE_PINK": (214, 202, 181),    # rule   #d6cab5
    "GOLD_BRASS": (179, 55, 43),     # vermilion #b3372b
    "BURGUNDY": (179, 55, 43),
    "INK_DARK": (43, 37, 30),        # text   #2b251e
    "INK_MUTED": (133, 122, 104),    # secondary text #857a68
    "TITLE": "BUDAPEST MONO BEITIE",
    "SUBTITLE": "Carved Roman  ·  Written Cursive Italic  ·  600 em Fixed-Pitch",
    "CELL": MEMBERS["beitie"]["Regular"].advance,
    "LADDER": (13, 15, 17, 20, 25, 30),
    "TUI_SIZE": 28,
    "GRID_LINE": (226, 216, 198),
    "GUIDE_LINE": (214, 202, 181),
}


def configure(member: str, ttf_dir: Path | None = None, out_dir: Path | None = None) -> None:
    """Select the family member to render, and optionally where its fonts are and where the sheets go."""
    g = globals()
    g["FONT_PREFIX"] = MEMBERS[member]["Regular"].postscript_name.rsplit("-", 1)[0]
    g["OUT_PREFIX"] = "" if member == "plaque" else f"{member}_"
    if member == "beitie":
        g.update(BEITIE_THEME)
    if ttf_dir is not None:
        g["TTF_DIR"] = Path(ttf_dir)
    if out_dir is not None:
        g["OUT_DIR"] = Path(out_dir)


def _parse_args(argv: list[str] | None, doc: str) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=doc)
    ap.add_argument("--member", choices=sorted(MEMBERS), default="plaque", help="family member to render (default: plaque)")
    ap.add_argument("--ttf-dir", type=Path, default=None, help="folder with the member's .ttf files (default: dist/ttf)")
    ap.add_argument("--out-dir", type=Path, default=None, help="folder for the PNG sheets (default: specimen/renders)")
    return ap.parse_args(argv)


def load_fonts(size: float) -> dict[str, ImageFont.FreeTypeFont]:
    return {
        "regular": ImageFont.truetype(str(TTF_DIR / f"{FONT_PREFIX}-Regular.ttf"), size),
        "bold": ImageFont.truetype(str(TTF_DIR / f"{FONT_PREFIX}-Bold.ttf"), size),
        "italic": ImageFont.truetype(str(TTF_DIR / f"{FONT_PREFIX}-Italic.ttf"), size),
        "bold_italic": ImageFont.truetype(str(TTF_DIR / f"{FONT_PREFIX}-BoldItalic.ttf"), size),
    }


def render_overview(out_path: Path) -> None:
    W, H = 1920, 1880
    img = Image.new("RGB", (W, H), BG_CREAM)
    dr = ImageDraw.Draw(img)

    # Header banner
    dr.rectangle([0, 0, W, 150], fill=BANNER)
    dr.rectangle([0, 150, W, 158], fill=GOLD_BRASS)

    f_title = load_fonts(56)["bold"]
    f_sub = load_fonts(26)["italic"]
    dr.text((64, 24), TITLE, fill=(252, 242, 232), font=f_title)
    dr.text(
        (64, 96),
        SUBTITLE,
        fill=ROSE_PINK,
        font=f_sub,
    )

    f_sec = load_fonts(22)["bold"]
    f_lbl = load_fonts(18)["regular"]
    f38 = load_fonts(38)
    f32 = load_fonts(32)

    # Card 1: Four Styles Showcase
    dr.rounded_rectangle([52, 186, W - 52, 650], radius=14, fill=CARD_LIGHT, outline=ROSE_PINK, width=2)
    dr.text((84, 206), "01 · FOUR CORE STYLES", fill=BURGUNDY, font=f_sec)

    rows = [
        ("Regular", f38["regular"], "The Grand Budapest Hotel — 0123456789  {a, g, l, I}"),
        ("Bold", f38["bold"], "The Grand Budapest Hotel — 0123456789  {a, g, l, I}"),
        ("Italic (Cursive)", f38["italic"], "The Grand Budapest Hotel — 0123456789  {a, g, l, I}"),
        ("Bold Italic", f38["bold_italic"], "The Grand Budapest Hotel — 0123456789  {a, g, l, I}"),
    ]
    y = 256
    for label, font, sample in rows:
        dr.text((84, y + 10), label, fill=INK_MUTED, font=f_lbl)
        dr.text((310, y), sample, fill=INK_DARK, font=font)
        y += 94

    # Card 2: Full Alphabet, Figures & Central European Diacritics
    dr.rounded_rectangle([52, 678, W - 52, 1140], radius=14, fill=CARD_LIGHT, outline=ROSE_PINK, width=2)
    dr.text((84, 698), "02 · FULL CHARACTER SET & CENTRAL EUROPEAN LATIN", fill=BURGUNDY, font=f_sec)

    dr.text((84, 744), "ABCDEFGHIJKLMNOPQRSTUVWXYZ  0123456789", fill=INK_DARK, font=f32["regular"])
    dr.text((84, 798), "abcdefghijklmnopqrstuvwxyz  !@#$%^&*()_+-=[]{}|;:',.<>/?~`", fill=INK_DARK, font=f32["regular"])
    dr.text((84, 858), "abcdefghijklmnopqrstuvwxyz  (cursive handwriting italic)", fill=BURGUNDY, font=f32["italic"])
    dr.text((84, 916), "ÁÉÍÓÖŐÚÜŰ áéíóöőúüű  ČĎĚŇŘŠŤŮŽ čďěňřšťůž  ÄÖÜß € — … ≠ ≤ ≥ λ π", fill=INK_DARK, font=f32["regular"])

    # Stylistic Sets row (Pillow/HarfBuzz expects 'ss01=1' syntax)
    dr.text((84, 984), "Stylistic Sets:", fill=INK_MUTED, font=f_lbl)
    dr.text((280, 976), "Default: 0000  gggg", fill=INK_DARK, font=f32["regular"])
    dr.text((730, 976), "ss01: 0000", fill=BURGUNDY, font=f32["regular"], features=["ss01=1"])
    dr.text((1000, 976), "ss02: 0000", fill=GOLD_BRASS, font=f32["regular"], features=["ss02=1"])
    dr.text((1280, 976), "ss03: gggg", fill=BURGUNDY, font=f32["regular"], features=["ss03=1"])

    # Monospace alignment stress test (a vs g vs i vs m vs 0!)
    dr.text((84, 1044), "Monospace Alignment:", fill=INK_MUTED, font=f_lbl)
    dr.text((340, 1036), "aaaaaaaaaa  gggggggggg  iiiiiiiiii  mmmmmmmmmm", fill=INK_DARK, font=f32["regular"])
    dr.text((340, 1082), "0123456789  0123456789  0123456789  0123456789", fill=INK_MUTED, font=f32["regular"])

    # Card 3: Programming Ligatures (live HarfBuzz shaping!)
    dr.rounded_rectangle([52, 1168, W - 52, 1830], radius=14, fill=CARD_DARK, outline=GOLD_BRASS, width=2)
    dr.text((84, 1192), "03 · PROGRAMMING LIGATURES (OpenType calt — Live HarfBuzz Shaping)", fill=SYN_GOLD, font=f_sec)

    f44 = load_fonts(44)
    liga_lines = [
        ("Arrows:      ", "->  <-  <->  =>  <=  <=>  -->  <--  ==>  <==  ~>"),
        ("Equality:    ", "==  ===  !=  !==  <=  >=  <>  :=  ::  :::"),
        ("Pipes/Shift: ", "|>  <|  >>  <<  &&  ||  ??  ?.  ++  --  **"),
        ("Comments:    ", "//  /*  */  <!--  ..  ...  ..="),
        ("Bold Ligas:  ", "->  =>  ===  !==  <=>  |>  :=  ::  <!--  !="),
    ]
    y = 1260
    for idx, (lbl, seq) in enumerate(liga_lines):
        dr.text((84, y + 6), lbl, fill=SYN_COMMENT, font=f32["italic"])
        ft = f44["bold"] if idx == 4 else f44["regular"]
        col = SYN_PINK if idx == 4 else SYN_CREAM
        dr.text((360, y), seq, fill=col, font=ft)
        y += 108

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(str(out_path))


def render_code_showcase(out_path: Path) -> None:
    W, H = 1920, 1520
    img = Image.new("RGB", (W, H), BG_CREAM)
    dr = ImageDraw.Draw(img)

    # Header
    dr.rectangle([0, 0, W, 110], fill=BANNER)
    dr.rectangle([0, 110, W, 116], fill=GOLD_BRASS)
    dr.text((56, 26), f"{TITLE} — REAL CODE, TERMINAL TUI & MULTI-SIZE LEGIBILITY", fill=(252, 242, 232), font=load_fonts(36)["bold"])

    # Left dark editor pane (Rust + TypeScript mixing upright, bold & cursive italic)
    dr.rounded_rectangle([48, 144, 1150, 1080], radius=14, fill=CARD_DARK, outline=GOLD_BRASS, width=2)
    f26 = load_fonts(26)
    code_lines: list[list[tuple[str, str, tuple[int, int, int]]]] = [
        [("// Grand Budapest Concierge Ledger — Zubrowka, 1932", "italic", SYN_COMMENT)],
        [("pub ", "bold", SYN_PINK), ("struct ", "bold", SYN_PINK), ("GuestRoom", "bold", SYN_GOLD), (" {", "regular", SYN_CREAM)],
        [("    number", "regular", SYN_CREAM), (": ", "regular", SYN_GOLD), ("u16", "italic", SYN_BLUE), (",", "regular", SYN_CREAM)],
        [("    guest", "regular", SYN_CREAM), (": ", "regular", SYN_GOLD), ("&'static str", "italic", SYN_BLUE), (",", "regular", SYN_CREAM)],
        [("}", "regular", SYN_CREAM)],
        [("", "regular", SYN_CREAM)],
        [("/* Check reservation priority & Mendl's pastry box */", "italic", SYN_COMMENT)],
        [("pub fn ", "bold", SYN_PINK), ("assign_suite", "bold", SYN_CREAM), ("(id: ", "regular", SYN_CREAM), ("usize", "italic", SYN_BLUE), (") -> ", "regular", SYN_GOLD), ("Result<bool>", "regular", SYN_MINT), (" {", "regular", SYN_CREAM)],
        [("    let ", "italic", SYN_PINK), ("vip := ", "regular", SYN_CREAM), ("id >= ", "regular", SYN_GOLD), ("01 ", "regular", SYN_MINT), ("&& ", "regular", SYN_GOLD), ("id !== ", "regular", SYN_GOLD), ("1932", "regular", SYN_MINT), (";", "regular", SYN_CREAM)],
        [("    match ", "bold", SYN_PINK), ("(id, vip) {", "regular", SYN_CREAM)],
        [("        (0..=10, ", "regular", SYN_MINT), ("true", "bold_italic", SYN_PINK), (") => ", "regular", SYN_GOLD), ("Ok(true)", "regular", SYN_MINT), (",", "regular", SYN_CREAM)],
        [("        _ => ", "regular", SYN_GOLD), ("lobby::dispatch", "regular", SYN_CREAM), ("(id) |> ", "regular", SYN_GOLD), ("verify", "regular", SYN_BLUE), (",", "regular", SYN_CREAM)],
        [("    }", "regular", SYN_CREAM)],
        [("}", "regular", SYN_CREAM)],
        [("", "regular", SYN_CREAM)],
        [("// Hungarian greeting & ligature showcase", "italic", SYN_COMMENT)],
        [("const ", "italic", SYN_PINK), ("greeting = ", "regular", SYN_CREAM), ('"Üdvözöljük a Grand Budapestben!"', "regular", SYN_MINT), (";", "regular", SYN_CREAM)],
        [("const ", "italic", SYN_PINK), ("ok = (a !== b) && (x <= y) && (p?.q ?? 0);", "regular", SYN_CREAM)],
    ]

    y = 176
    for ln, parts in enumerate(code_lines, start=1):
        dr.text((70, y), f"{ln:2d}", fill=(110, 88, 118), font=f26["regular"])
        x = 132
        for text, st, col in parts:
            ft = f26[st]
            dr.text((x, y), text, fill=col, font=ft)
            x += int(round(ft.getlength(text)))
        y += 48

    # Right pane: Terminal Box Drawing + Block Elements + Powerline mockup!
    dr.rounded_rectangle([1180, 144, W - 48, 1080], radius=14, fill=CARD_DARK, outline=GOLD_BRASS, width=2)
    f_tui = load_fonts(TUI_SIZE)
    tui_lines = [
        ("╭───────────────────────────╮", SYN_GOLD),
        ("│  GRAND BUDAPEST TERMINAL  │", SYN_CREAM),
        ("├───────────────────────────┤", SYN_GOLD),
        ("│  main   build   [PASS]  │", SYN_MINT),
        ("│  1932   glyphs:  458    │", SYN_PINK),
        (f"│  {CELL}    fixed-pitch OK  │", SYN_BLUE),
        ("├───┬───────────────┬───────┤", SYN_GOLD),
        ("│ # │ Style         │ Wt    │", SYN_CREAM),
        ("├───┼───────────────┼───────┤", SYN_GOLD),
        ("│ 1 │ Regular       │ 400   │", SYN_CREAM),
        ("│ 2 │ Bold          │ 700   │", SYN_CREAM),
        ("│ 3 │ Cursive Ital  │ 400i  │", SYN_PINK),
        ("│ 4 │ Bold Italic   │ 700i  │", SYN_PINK),
        ("╰───┴───────────────┴───────╯", SYN_GOLD),
        ("", SYN_CREAM),
        ("╔═══════════════════════════╗", ROSE_PINK),
        ("║ CPU ██████████▓▒░  82%    ║", SYN_MINT),
        ("║ MEM ███████▌       54%    ║", SYN_GOLD),
        ("╚═══════════════════════════╝", ROSE_PINK),
    ]
    y = 180
    for line, col in tui_lines:
        dr.text((1216, y), line, fill=col, font=f_tui["regular"])
        # Exact line-height = 1.12 * font_size so box drawing tiles seamlessly!
        y += int(round(TUI_SIZE * 1.12))
    # Also draw Powerline pill demo below
    dr.text((1216, y + 36), "", fill=BURGUNDY, font=f_tui["regular"])
    pw = int(round(f_tui["regular"].getlength("")))
    tag = "  budapest "
    tw = int(round(f_tui["regular"].getlength(tag)))
    dr.rectangle([1216 + pw, y + 36, 1216 + pw + tw, y + 36 + int(round(TUI_SIZE * 1.12))], fill=BURGUNDY)
    dr.text((1216 + pw, y + 36), tag, fill=SYN_CREAM, font=f_tui["bold"])
    dr.text((1216 + pw + tw, y + 36), "", fill=BURGUNDY, font=f_tui["regular"])

    # Bottom card: Multi-size legibility ladder
    dr.rounded_rectangle([48, 1108, W - 48, H - 36], radius=14, fill=CARD_LIGHT, outline=ROSE_PINK, width=2)
    dr.text((80, 1126), "SCREEN LEGIBILITY LADDER — Standard & HiDPI Coding Sizes", fill=BURGUNDY, font=load_fonts(20)["bold"])

    sample_u = "fn guest(id: 01) -> Result<bool> { if age != 0 => [a, g, l, I] }  "
    sample_i = "// mendl's pastry box"
    y = 1172
    for sz in LADDER:
        fs = load_fonts(sz)
        dr.text((80, y + 2), f"{sz:2d}px", fill=INK_MUTED, font=load_fonts(16)["bold"])
        dr.text((150, y), sample_u, fill=INK_DARK, font=fs["regular"])
        u_w = int(round(fs["regular"].getlength(sample_u)))
        dr.text((150 + u_w, y), sample_i, fill=BURGUNDY, font=fs["italic"])
        y += int(sz * 1.65) + 16

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(str(out_path))


def render_glyph_grid(out_path: Path) -> None:
    """Render every printable ASCII glyph in Regular & Italic with metric guides."""
    chars = [chr(c) for c in range(33, 127)]
    cols = 16
    cell_w, cell_h = 110, 140
    margin = 48
    rows_per_style = (len(chars) + cols - 1) // cols
    W = margin * 2 + cols * cell_w
    H = 140 + rows_per_style * cell_h * 2 + 80

    img = Image.new("RGB", (W, H), CARD_LIGHT)
    dr = ImageDraw.Draw(img)

    dr.rectangle([0, 0, W, 90], fill=BANNER)
    dr.text((margin, 24), f"{TITLE} — FULL ASCII GLYPH AUDIT (REGULAR TOP · CURSIVE ITALIC BOTTOM)", fill=(252, 242, 232), font=load_fonts(28)["bold"])

    f_reg = load_fonts(64)["regular"]
    f_ita = load_fonts(64)["italic"]
    f_tiny = load_fonts(14)["regular"]

    for style_idx, (title, font, y_off) in enumerate([
        ("REGULAR", f_reg, 110),
        ("CURSIVE ITALIC", f_ita, 140 + rows_per_style * cell_h + 20),
    ]):
        dr.text((margin, y_off), title, fill=BURGUNDY, font=load_fonts(20)["bold"])
        gy0 = y_off + 30
        for idx, ch in enumerate(chars):
            r, c = divmod(idx, cols)
            x0 = margin + c * cell_w
            y0 = gy0 + r * cell_h
            dr.rectangle([x0, y0, x0 + cell_w - 6, y0 + cell_h - 6], outline=GRID_LINE, width=1)
            # Baseline guide
            base_y = y0 + 96
            dr.line([(x0 + 4, base_y), (x0 + cell_w - 10, base_y)], fill=GUIDE_LINE, width=1)
            # Draw glyph centered in cell
            dr.text((x0 + 34, y0 + 28), ch, fill=INK_DARK, font=font)
            dr.text((x0 + 6, y0 + cell_h - 24), f"U+{ord(ch):04X}", fill=INK_MUTED, font=f_tiny)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(str(out_path))


if __name__ == "__main__":
    _args = _parse_args(None, __doc__)
    configure(_args.member, _args.ttf_dir, _args.out_dir)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    p1 = OUT_DIR / f"{OUT_PREFIX}specimen_overview.png"
    p2 = OUT_DIR / f"{OUT_PREFIX}specimen_code.png"
    p3 = OUT_DIR / f"{OUT_PREFIX}glyph_grid.png"
    render_overview(p1)
    render_code_showcase(p2)
    render_glyph_grid(p3)
    print("Generated:", p1)
    print("Generated:", p2)
    print("Generated:", p3)
