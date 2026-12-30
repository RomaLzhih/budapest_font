#!/usr/bin/env python3
"""Render high-DPI specimen sheets from the compiled Grand Mono .ttf fonts.

Uses Pillow + FreeType + HarfBuzz (raqm) so every glyph, cursive italic,
stylistic set, and programming ligature is verified exactly as real editors
and terminals shape it.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from grandmono.metrics import MEMBERS  # noqa: E402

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
# The constants above are the Budapest member's. configure() points the module
# at another member: its font files, its titles and its palette.
FONT_PREFIX = "GrandMonoBudapest"
OUT_PREFIX = "budapest_"
TITLE = "GRAND MONO BUDAPEST"
SUBTITLE = "Cut with a Round Bit  ·  Looped Handwriting Italic  ·  600 em Fixed-Pitch"
ITALIC_NOTE = "(cursive handwriting italic)"
CELL = MEMBERS["budapest"]["Regular"].advance
LADDER = (13, 15, 17, 20, 25, 30)  # px
TUI_SIZE = 28  # px; the cell is just under 17 px, so Pillow, which starts every glyph on a whole pixel, leaves no gaps

# Read by render_cn_nf_specimen.py too.
THEMES: dict[str, dict] = {
    "prague": {
        "BG_CREAM": (243, 236, 223),     # paper  #f3ecdf
        "CARD_LIGHT": (250, 246, 237),   # card   #faf6ed
        "CARD_DARK": (21, 18, 15),       # ink    #15120f
        "BANNER": (21, 18, 15),
        "ROSE_PINK": (214, 202, 181),    # rule   #d6cab5
        "GOLD_BRASS": (179, 55, 43),     # vermilion #b3372b
        "BURGUNDY": (179, 55, 43),
        "INK_DARK": (43, 37, 30),        # text   #2b251e
        "INK_MUTED": (133, 122, 104),    # secondary text #857a68
        "GRID_LINE": (226, 216, 198),
        "GUIDE_LINE": (214, 202, 181),
        "TITLE": "GRAND MONO PRAGUE",
        "SUBTITLE": "Cut with a Chisel  ·  Written Chancery Italic  ·  600 em Fixed-Pitch",
    },
    "london": {
        "BG_CREAM": (241, 239, 230),     # paper  #f1efe6
        "CARD_LIGHT": (250, 248, 242),   # card   #faf8f2
        "CARD_DARK": (18, 30, 25),       # #121e19
        "BANNER": (21, 53, 40),          # racing green #153528
        "ROSE_PINK": (197, 207, 200),    # rule   #c5cfc8
        "GOLD_BRASS": (172, 136, 82),    # brass  #ac8852
        "BURGUNDY": (24, 66, 49),        # #184231
        "INK_DARK": (23, 32, 28),        # text   #17201c
        "INK_MUTED": (92, 112, 102),     # secondary text #5c7066
        "GRID_LINE": (222, 224, 214),
        "GUIDE_LINE": (197, 207, 200),
        "TITLE": "GRAND MONO LONDON",
        "SUBTITLE": "Oxford Gothic Lancets  ·  Tudor Bastarda Italic  ·  600 em Fixed-Pitch",
        "ITALIC_NOTE": "(bastarda gothic italic)",
    },
    "paris": {
        "BG_CREAM": (247, 239, 236),     # paper  #f7efec
        "CARD_LIGHT": (253, 250, 247),   # card   #fdfaf7
        "CARD_DARK": (31, 19, 25),       # #1f1319
        "BANNER": (28, 20, 23),          # black silk #1c1417
        "ROSE_PINK": (222, 201, 207),    # rule   #dec9cf
        "GOLD_BRASS": (190, 150, 92),    # champagne #be965c
        "BURGUNDY": (115, 26, 48),       # rouge  #731a30
        "INK_DARK": (29, 20, 23),        # text   #1d1417
        "INK_MUTED": (125, 83, 94),      # secondary text #7d535e
        "GRID_LINE": (238, 226, 224),
        "GUIDE_LINE": (222, 201, 207),
        "TITLE": "GRAND MONO PARIS",
        "SUBTITLE": "1900 Art Nouveau Corset Stems  ·  Arched Canopies & Copperplate Italic  ·  600 em Fixed-Pitch",
        "ITALIC_NOTE": "(copperplate italic)",
    },
    "milan": {
        "BG_CREAM": (246, 243, 238),     # travertine #f6f3ee
        "CARD_LIGHT": (253, 251, 248),   # ivory silk #fdfbf8
        "CARD_DARK": (26, 22, 21),       # espresso obsidian #1a1615
        "BANNER": (26, 22, 21),          # runway obsidian #1a1615
        "ROSE_PINK": (220, 210, 198),    # cashmere rule #dcd2c6
        "GOLD_BRASS": (184, 144, 86),    # champagne bronze #b89056
        "BURGUNDY": (139, 44, 59),       # terracotta couture #8b2c3b
        "INK_DARK": (25, 23, 22),        # text #191716
        "INK_MUTED": (108, 101, 93),     # secondary text #6c655d
        "GRID_LINE": (234, 227, 218),
        "GUIDE_LINE": (220, 210, 198),
        "TITLE": "GRAND MONO MILAN",
        "SUBTITLE": "La Scala Silk Ribbon  ·  S-Wave Horizontals & Flowing Italic  ·  600 em Fixed-Pitch",
        "ITALIC_NOTE": "(cancellaresca italic)",
    },
    "copenhagen": {
        "BG_CREAM": (243, 241, 234),     # Nordic parchment #f3f1ea
        "CARD_LIGHT": (252, 250, 247),   # fairy-tale paper #fcfaf7
        "CARD_DARK": (23, 25, 38),       # midnight fjord #171926
        "BANNER": (33, 45, 82),          # Copenhagen twilight indigo #212d52
        "ROSE_PINK": (205, 211, 224),    # frosty rule #cdd3e0
        "GOLD_BRASS": (196, 146, 76),    # Nyhavn amber brass #c4924c
        "BURGUNDY": (41, 56, 107),       # storybook indigo #29386b
        "INK_DARK": (25, 24, 23),        # ink #191817
        "INK_MUTED": (96, 102, 118),     # Nordic slate #606676
        "GRID_LINE": (228, 226, 218),
        "GUIDE_LINE": (205, 211, 224),
        "TITLE": "GRAND MONO COPENHAGEN",
        "SUBTITLE": "Nordic Fairy-Tale Half-Uncial  ·  Andersen Papercut & North Star Dots  ·  600 em Fixed-Pitch",
        "ITALIC_NOTE": "(nordic fairy-tale italic)",
    },
}


def configure(member: str, ttf_dir: Path | None = None, out_dir: Path | None = None) -> None:
    """Select the family member to render, and optionally where its fonts are and where the sheets go."""
    g = globals()
    g["FONT_PREFIX"] = MEMBERS[member]["Regular"].postscript_name.rsplit("-", 1)[0]
    g["OUT_PREFIX"] = f"{member}_"
    g["CELL"] = MEMBERS[member]["Regular"].advance
    g.update(THEMES.get(member, {}))
    if ttf_dir is not None:
        g["TTF_DIR"] = Path(ttf_dir)
    if out_dir is not None:
        g["OUT_DIR"] = Path(out_dir)


def _parse_args(argv: list[str] | None, doc: str) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=doc)
    ap.add_argument("--member", choices=sorted(MEMBERS), default="budapest", help="family member to render (default: budapest)")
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
    dr.text((84, 858), f"abcdefghijklmnopqrstuvwxyz  {ITALIC_NOTE}", fill=BURGUNDY, font=f32["italic"])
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
        ("│  1932   glyphs:  583    │", SYN_PINK),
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


OWN_SHAPES = "Æ æ Œ œ ß ẞ Ð ð Þ þ Ŋ ŋ Ħ ħ Ŧ ŧ £ ¥ ¢ € ¿ ¡"  # what is more than a letter of ASCII with a mark
LANGUAGES = [
    ("Dansk", "Rødgrød på Østergade, Ærø og Århus i æblernes år"),
    ("Íslenska", "Það er gott, sagði Þór. Þetta reddast!"),
    ("Français", "Œuvre, cœur, naïf, « déjà vu », forêt, à Noël"),
    ("Deutsch", "„Große Straße“, GROẞE STRAẞE, ‚schöne Grüße‘"),
    ("English", "Two teas and a scone, please: £7.50 — 20% off?"),
    ("Español", "¿Dónde está el niño? ¡Allí, mañana, pingüino!"),
    ("Português", "Pão, maçã, avó, avô, 1º andar, 2ª porta"),
    ("Română", "Știință, țară și pâine pentru toți"),
    ("Polski", "Zażółć gęślą jaźń"),
    ("Čeština", "Příliš žluťoučký kůň úpěl ďábelské ódy"),
    ("Slovenčina", "Kŕdeľ ďatľov učí mĺkveho koňa žrať kôru"),
    ("Magyar", "Árvíztűrő tükörfúrógép"),
    ("Latviešu", "Glāžšķūņa rūķīši čiepj flīģeļu vākus"),
    ("Lietuvių", "Įlinkdama špaga pragręžė apvalų arbūzą"),
    ("Türkçe", "Pijamalı hasta yağız şoföre çabucak güvendi"),
    ("Malti", "Ħobż biż-żejt u ġbejna"),
    ("Cymraeg", "Mae’r gŵr yn y tŷ ger y dŵr"),
    ("Esperanto", "Eĥoŝanĝo ĉiuĵaŭde"),
    ("Pinyin", "Nǐ hǎo! Lǜsè de chūntiān hěn měi"),
    ("Signs", "5 µm · x² + y³ · ½ ¼ ¾ · 3 ‰ · † ‡ ¶ § · © ® ™"),
]


def render_latin_letters(out_path: Path) -> None:
    """The letters beyond ASCII: in all four styles, in the languages that need them, and one by one."""
    ranges = ((0xA1, 0x24F), (0x1E00, 0x1EFF), (0x2013, 0x203A), (0x20AC, 0x20AC), (0x2122, 0x2122))
    f_grid = load_fonts(44)
    cmap = TTFont(TTF_DIR / f"{FONT_PREFIX}-Regular.ttf", lazy=True).getBestCmap()  # what the font covers, so that nothing is left out
    chars = [chr(c) for a, b in ranges for c in range(a, b + 1) if c in cmap and c not in (0xAD, 0x2015)]

    margin, cols, cell_w, cell_h = 48, 24, 73, 76
    W = margin * 2 + cols * cell_w + 8
    rows = (len(chars) + cols - 1) // cols
    top_styles, top_words = 118, 118 + 40 + 4 * 84 + 30
    top_grid = top_words + 40 + len(LANGUAGES) * 44 + 30
    H = top_grid + 2 * (rows * cell_h + 52) + 24

    img = Image.new("RGB", (W, H), CARD_LIGHT)
    dr = ImageDraw.Draw(img)
    dr.rectangle([0, 0, W, 90], fill=BANNER)
    dr.text((margin, 24), f"{TITLE} — LATIN LETTERS & SIGNS", fill=(252, 242, 232), font=load_fonts(28)["bold"])
    f_head, f_label = load_fonts(20)["bold"], load_fonts(16)["regular"]

    dr.text((margin, top_styles), "LETTERS WITH A SHAPE OF THEIR OWN", fill=BURGUNDY, font=f_head)
    f_big = load_fonts(62)
    for i, (label, key) in enumerate((("Regular", "regular"), ("Bold", "bold"), ("Italic", "italic"), ("Bold Italic", "bold_italic"))):
        y = top_styles + 36 + i * 84
        dr.text((margin, y + 28), label, fill=INK_MUTED, font=f_label)
        dr.text((margin + 128, y), OWN_SHAPES, fill=INK_DARK, font=f_big[key])

    dr.text((margin, top_words), "IN THE LANGUAGES THAT NEED THEM", fill=BURGUNDY, font=f_head)
    f_text = load_fonts(28)
    for i, (language, words) in enumerate(LANGUAGES):
        y = top_words + 40 + i * 44
        dr.text((margin, y + 9), language, fill=INK_MUTED, font=f_label)
        dr.text((margin + 128, y), words, fill=INK_DARK, font=f_text["regular"])
        dr.text((margin + 128 + (W - 2 * margin - 128) // 2 + 10, y), words, fill=BURGUNDY, font=f_text["italic"])

    for i, (title, key) in enumerate((("REGULAR", "regular"), ("ITALIC", "italic"))):
        y0 = top_grid + i * (rows * cell_h + 52)
        dr.text((margin, y0), title, fill=BURGUNDY, font=f_head)
        for n, ch in enumerate(chars):
            r, c = divmod(n, cols)
            x, y = margin + c * cell_w, y0 + 34 + r * cell_h
            dr.rectangle([x, y, x + cell_w - 5, y + cell_h - 5], outline=GRID_LINE, width=1)
            dr.text((x + (cell_w - 5 - f_grid[key].getlength(ch)) / 2, y + 11), ch, fill=INK_DARK, font=f_grid[key])

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(str(out_path))


if __name__ == "__main__":
    _args = _parse_args(None, __doc__)
    configure(_args.member, _args.ttf_dir, _args.out_dir)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    p1 = OUT_DIR / f"{OUT_PREFIX}specimen_overview.png"
    p2 = OUT_DIR / f"{OUT_PREFIX}specimen_code.png"
    p3 = OUT_DIR / f"{OUT_PREFIX}glyph_grid.png"
    p4 = OUT_DIR / f"{OUT_PREFIX}latin_letters.png"
    render_overview(p1)
    render_code_showcase(p2)
    render_glyph_grid(p3)
    render_latin_letters(p4)
    print("Generated:", p1)
    print("Generated:", p2)
    print("Generated:", p3)
    print("Generated:", p4)
