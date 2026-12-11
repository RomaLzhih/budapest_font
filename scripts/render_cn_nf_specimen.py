#!/usr/bin/env python3
"""Render Chinese (CJK 2:1) + Nerd Font v3 specimen & run extended QA."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from budapest.metrics import MEMBERS  # noqa: E402

TTF_DIR = ROOT / "dist" / "ttf"
OUT_DIR = ROOT / "specimen" / "renders"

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

# --- family members -------------------------------------------------------
# The constants above are the Plaque member's. configure() points the module
# at another member: its font files, its titles and (for Beitie) its palette.
FONT_PREFIX = "BudapestMonoPlaque"
OUT_PREFIX = ""
TITLE = "BUDAPEST MONO PLAQUE"
SUBTITLE = "默认内置中英文严格 2:1 等宽（思源黑体正体 + 文鼎楷体斜体）· 10,380+ Nerd Font v3 图标"
CARD1_TITLE = "01 · 四字重中英混排对比（正体黑体 · 斜体楷书）"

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
    "SUBTITLE": "默认内置中英文严格 2:1 等宽（思源宋体正体 + 霞鹜文楷斜体）· 10,380+ Nerd Font v3 图标",
    "CARD1_TITLE": "01 · 四字重中英混排对比（正体宋体 · 斜体楷书）",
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


def run_extended_qa() -> None:
    print("=== Running Extended NF + CN QA ===")
    for variant_dir, prefix, expect_cjk in [
        (NF_DIR, "BudapestMonoNF", False),
        (CN_DIR, "BudapestMonoCN", True),
    ]:
        for style in ("Regular", "Bold", "Italic", "BoldItalic"):
            p = variant_dir / f"{prefix}-{style}.ttf"
            assert p.exists(), f"Missing {p}"
            ft = TTFont(str(p))
            cm = ft.getBestCmap()
            hmtx = ft["hmtx"]

            # 1. Verify Nerd Font icons across BMP & Supplementary Plane (Format 12)
            for cp, label in [
                (0xE73C, "Devicons Python"),
                (0xE7A8, "Devicons Rust"),
                (0xF07B, "FontAwesome Folder"),
                (0xF17C, "FontAwesome Linux"),
                (0xF02A2, "MaterialDesign Git (plane 15)"),
            ]:
                assert cp in cm, f"{p.name}: missing {label} U+{cp:04X}"
                assert hmtx[cm[cp]][0] == 1200, f"{p.name}: NF icon {label} adv != 1200"

            # 2. Verify calt ligatures preserved
            pil = ImageFont.truetype(str(p), 32)
            assert abs(pil.getlength("->") - pil.getlength("ab")) < 0.5, f"{p.name}: calt -> broken"
            assert abs(pil.getlength("===") - pil.getlength("abc")) < 0.5, f"{p.name}: calt === broken"

            # 3. Verify strict 2:1 CJK ratio if CN variant
            if expect_cjk:
                for ch in "布达佩斯大饭店编程字体，。！？":
                    cp = ord(ch)
                    assert cp in cm, f"{p.name}: missing CJK '{ch}' U+{cp:04X}"
                    assert hmtx[cm[cp]][0] == 2400, f"{p.name}: CJK '{ch}' adv != 2400"
                w_lat = pil.getlength("1234567890")
                w_cjk = pil.getlength("布达佩斯大")
                assert abs(w_lat - w_cjk) < 1.0, f"{p.name}: 2:1 mismatch lat={w_lat} cjk={w_cjk}"

            print(f"[PASS] {p.name:34s} | glyphs={len(ft.getGlyphOrder()):5d} | NF+calt{'+CJK(2:1)' if expect_cjk else ''} OK")
            ft.close()


def render_cn_nf_specimen(out_path: Path) -> None:
    def lf(sz: int) -> dict[str, ImageFont.FreeTypeFont]:
        return {
            "regular": ImageFont.truetype(str(TTF_DIR / f"{FONT_PREFIX}-Regular.ttf"), sz),
            "bold": ImageFont.truetype(str(TTF_DIR / f"{FONT_PREFIX}-Bold.ttf"), sz),
            "italic": ImageFont.truetype(str(TTF_DIR / f"{FONT_PREFIX}-Italic.ttf"), sz),
            "bold_italic": ImageFont.truetype(str(TTF_DIR / f"{FONT_PREFIX}-BoldItalic.ttf"), sz),
        }

    W, H = 1920, 1740
    img = Image.new("RGB", (W, H), BG_CREAM)
    dr = ImageDraw.Draw(img)

    # Banner
    dr.rectangle([0, 0, W, 146], fill=BANNER)
    dr.rectangle([0, 146, W, 154], fill=GOLD_BRASS)
    dr.text((64, 24), TITLE, fill=(252, 242, 232), font=lf(52)["bold"])
    dr.text(
        (64, 92),
        SUBTITLE,
        fill=ROSE_PINK,
        font=lf(24)["italic"],
    )

    f_sec = lf(22)["bold"]
    f_lbl = lf(18)["regular"]
    f34 = lf(34)

    # Card 1: 4 Styles Bilingual Showcase
    dr.rounded_rectangle([52, 182, W - 52, 620], radius=14, fill=CARD_LIGHT, outline=ROSE_PINK, width=2)
    dr.text((84, 202), CARD1_TITLE, fill=BURGUNDY, font=f_sec)
    rows = [
        ("Regular", f34["regular"], "Grand Budapest 布达佩斯大饭店 — 0123456789 编程字体"),
        ("Bold", f34["bold"], "Grand Budapest 布达佩斯大饭店 — 0123456789 编程字体"),
        ("Italic 楷体", f34["italic"], "Grand Budapest 布达佩斯大饭店 — 0123456789 手写斜体"),
        ("Bold Italic", f34["bold_italic"], "Grand Budapest 布达佩斯大饭店 — 0123456789 粗体斜体"),
    ]
    y = 252
    for label, ft, sample in rows:
        dr.text((84, y + 8), label, fill=INK_MUTED, font=f_lbl)
        dr.text((280, y), sample, fill=INK_DARK, font=ft)
        y += 88

    # Card 2: Strict 2:1 Monospace Alignment Proof + Nerd Font Icons
    dr.rounded_rectangle([52, 646, W - 52, 1080], radius=14, fill=CARD_LIGHT, outline=ROSE_PINK, width=2)
    dr.text((84, 666), "02 · 严格 2:1 等宽网格验证 & NERD FONT v3 图标集", fill=BURGUNDY, font=f_sec)

    f30 = lf(30)
    align_lines = [
        "|1234567890123456789012345678901234567890|",
        "|布达佩斯大饭店编程字体严格二比一等宽对齐|",
        "|fn main() -> 中文注释 && 100% 像素级对齐|",
        "|标点测试：，。！？；：“”（）【】《》——… |",
    ]
    y = 712
    for ln in align_lines:
        dr.text((84, y), ln, fill=INK_DARK, font=f30["regular"])
        y += 46

    # Nerd Font icon gallery (BMP + Plane 15 Material Design Icons)
    nf_row1 = "Dev/Lang:  \ue7a8 Rust  \ue73c Python  \ue628 TS  \ue627 Go  \ue61e C  \ue796 JS  \ue7ba Lua  \ue62b Vim"
    nf_row2 = "UI/Git:    \uf07b dir  \uf15b file  \ue725 git  \uf17c linux  \uf308 docker  \ue795 term  \uf013 cfg  \uf00c ok  \uf071 warn"
    nf_row3 = "MD Icons:  \U000f02a2 git  \U000f0320 py  \U000f1617 rust  \U000f0668 box  \U000f018d term  \U000f0770 folder  \U000f0493 gear"
    dr.text((84, 916), nf_row1, fill=BURGUNDY, font=f30["regular"])
    dr.text((84, 968), nf_row2, fill=INK_DARK, font=f30["regular"])
    dr.text((84, 1020), nf_row3, fill=GOLD_BRASS, font=f30["regular"])

    # Card 3: Realistic Dark Terminal / Neovim Bilingual + Nerd Font Mockup
    dr.rounded_rectangle([52, 1108, W - 52, H - 40], radius=14, fill=CARD_DARK, outline=GOLD_BRASS, width=2)
    f26 = lf(26)
    # Top Neovim bufferline mockup with Nerd Font icons!
    dr.text((84, 1134), " \ue7a8 concierge.rs  │  \ue73c mendl_box.py  │  \uf07b docs/布达佩斯.md        \ue725 main  \uf00c 0 err ", fill=SYN_GOLD, font=f26["bold"])
    dr.line([(84, 1176), (W - 84, 1176)], fill=(90, 66, 94), width=2)

    code_lines: list[list[tuple[str, str, tuple[int, int, int]]]] = [
        [("// 布达佩斯大饭店礼宾系统 — 楷体中文注释与英文手写斜体和谐统一", "italic", SYN_COMMENT)],
        [("pub fn ", "bold", SYN_PINK), ("assign_room", "bold", SYN_CREAM), ("(guest: ", "regular", SYN_CREAM), ("&str", "italic", SYN_BLUE), (", id: ", "regular", SYN_CREAM), ("u16", "italic", SYN_BLUE), (") -> ", "regular", SYN_GOLD), ("Result<&str>", "regular", SYN_MINT), (" {", "regular", SYN_CREAM)],
        [("    let ", "italic", SYN_PINK), ("vip := ", "regular", SYN_CREAM), ("id >= ", "regular", SYN_GOLD), ("01 ", "regular", SYN_MINT), ("&& ", "regular", SYN_GOLD), ("id !== ", "regular", SYN_GOLD), ("1932", "regular", SYN_MINT), ("; ", "regular", SYN_CREAM), ("// 检查贵宾房号", "italic", SYN_COMMENT)],
        [("    match ", "bold", SYN_PINK), ("(id, vip) {", "regular", SYN_CREAM)],
        [("        (0..=10, ", "regular", SYN_MINT), ("true", "bold_italic", SYN_PINK), (") => ", "regular", SYN_GOLD), ('Ok("欢迎入住布达佩斯顶层套房！")', "regular", SYN_MINT), (",", "regular", SYN_CREAM)],
        [("        _ => ", "regular", SYN_GOLD), ('Ok("已为您准备 Mendl 甜点礼盒。")', "regular", SYN_MINT), (",", "regular", SYN_CREAM)],
        [("    }", "regular", SYN_CREAM)],
        [("}", "regular", SYN_CREAM)],
        [("", "regular", SYN_CREAM)],
        [("╭─────────────────────────────────────────────────────────────╮", "regular", SYN_GOLD)],
        [("│ \uf17c Linux  \ue725 main  \ue7a8 budapest  │ 英文 1200 · 中文 2400 (2:1) │", "regular", SYN_CREAM)],
        [("╰─────────────────────────────────────────────────────────────╯", "regular", SYN_GOLD)],
    ]
    y = 1198
    for ln, parts in enumerate(code_lines, start=1):
        dr.text((84, y), f"{ln:2d}", fill=(110, 88, 118), font=f26["regular"])
        x = 142
        for text, st, col in parts:
            ft = f26[st]
            dr.text((x, y), text, fill=col, font=ft)
            x += int(round(ft.getlength(text)))
        y += 40

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(str(out_path))
    print("Generated:", out_path)


if __name__ == "__main__":
    _args = _parse_args(None, __doc__)
    configure(_args.member, _args.ttf_dir, _args.out_dir)
    render_cn_nf_specimen(OUT_DIR / f"{OUT_PREFIX}specimen_cn_nf.png")
