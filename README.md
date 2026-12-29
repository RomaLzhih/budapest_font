# Budapest Mono

A monospaced coding typeface inspired by *The Grand Budapest Hotel* — pairing an **engraved upright** with a **handwritten italic**, strict fixed-pitch metrics at `2000 UPM`, built-in **2:1 Chinese (CJK)** support, **10,380+ Nerd Font v3 icons**, and **35+ OpenType programming ligatures** all inside one unified family.

The family has two members with two characters. They share the grid, the build, QA and the version number, and install side by side under different names:

- **Budapest Mono Plaque** (铭牌): cut with a turning round bit, like the number plate on a hotel door. Even strokes with round ends, round dots, squarish rounds, no serifs, a handwriting italic with loops, Noto Sans CJK SC and AR PL UKai Chinese.
- **Budapest Mono Beitie** (碑帖): cut with a chisel, like an inscription in stone. Thick and thin strokes, wedge serifs, rounds that lean to the left, lozenge dots, an italic written with a broad pen, Source Han Serif SC and LXGW WenKai Chinese. See [Budapest Mono Beitie](#budapest-mono-beitie-碑帖).

![Budapest Mono Plaque Overview](specimen/renders/specimen_overview.png)
![Budapest Mono Plaque Code & Terminal TUI](specimen/renders/specimen_code.png)
![Budapest Mono Plaque Chinese & Nerd Font](specimen/renders/specimen_cn_nf.png)

## Family Files

Each member has 4 styles, and every style includes **English/Central European Latin + 21,890+ Chinese CJK (2:1) + 10,380+ Nerd Font v3 icons + Box Drawing + 35+ Ligatures** by default. **Budapest Mono Plaque** is the round, even member (`Budapest Mono Plaque` in font menus). **Budapest Mono Beitie** is the one with wedges and contrast, with Song (宋体) Chinese in the upright and Kaiti (楷体) Chinese in the italic (`Budapest Mono Beitie` in font menus):

| Style | Weight | Desktop / Terminal (`.ttf`) | Web Lite (`.woff2`) |
|---|---|---|---|
| **Budapest Mono Plaque Regular** *(menu: `Budapest Mono Plaque`)* | 400 | `dist/ttf/BudapestMonoPlaque-Regular.ttf` | `dist/woff2/BudapestMonoPlaque-Regular.woff2` |
| **Budapest Mono Plaque Bold** *(menu: `Budapest Mono Plaque`)* | 700 | `dist/ttf/BudapestMonoPlaque-Bold.ttf` | `dist/woff2/BudapestMonoPlaque-Bold.woff2` |
| **Budapest Mono Plaque Italic** *(Cursive + 楷体; menu: `Budapest Mono Plaque`)* | 400 | `dist/ttf/BudapestMonoPlaque-Italic.ttf` | `dist/woff2/BudapestMonoPlaque-Italic.woff2` |
| **Budapest Mono Plaque Bold Italic** *(Cursive; menu: `Budapest Mono Plaque`)* | 700 | `dist/ttf/BudapestMonoPlaque-BoldItalic.ttf` | `dist/woff2/BudapestMonoPlaque-BoldItalic.woff2` |
| **Budapest Mono Beitie Regular** *(menu: `Budapest Mono Beitie`)* | 400 | `dist/ttf/BudapestMonoBeitie-Regular.ttf` | `dist/woff2/BudapestMonoBeitie-Regular.woff2` |
| **Budapest Mono Beitie Bold** *(menu: `Budapest Mono Beitie`)* | 700 | `dist/ttf/BudapestMonoBeitie-Bold.ttf` | `dist/woff2/BudapestMonoBeitie-Bold.woff2` |
| **Budapest Mono Beitie Italic** *(Cursive + 霞鹜文楷; menu: `Budapest Mono Beitie`)* | 400 | `dist/ttf/BudapestMonoBeitie-Italic.ttf` | `dist/woff2/BudapestMonoBeitie-Italic.woff2` |
| **Budapest Mono Beitie Bold Italic** *(Cursive + 霞鹜文楷; menu: `Budapest Mono Beitie`)* | 700 | `dist/ttf/BudapestMonoBeitie-BoldItalic.ttf` | `dist/woff2/BudapestMonoBeitie-BoldItalic.woff2` |

## Highlights

- **Round-Bit Upright (Plaque):** Letters as a machine cuts them into a number plate: strokes of almost even weight that hold up on standard 1x terminals and 4K/Retina displays, round ends and dots, rounds that lean towards a square, narrow letters widened to match the round ones (`i/l/r/t/f` with `a/g/e/o/n`), a one-story `g`, and unambiguous `0 / O / 1 / l / I`.
- **True Cursive Handwriting Italic + Kaiti (`文鼎楷体`) Chinese:** Cursive English lowercase with looped ascenders, paired with handwritten Kaiti Chinese comments, while upright Regular & Bold use crisp **Noto Sans CJK SC** (`思源黑体`) strictly at **2:1** fullwidth (`2400` CJK = `2 × 1200` Latin).
- **Full Nerd Font v3 Built-In:** 10,380+ official Nerd Font icons (Devicons, Seti-UI, Font Awesome, Codicons, Octicons, Material Design Icons in supplementary plane, Powerline Extra, Weather, IEC Power) centered cleanly inside one cell.
- **HiDPI-Ready Smooth Curves:** Compiled at `2000 UPM`. Letters are drawn from the two edges of every stroke, one cubic from node to node, so curves have few points and no facets; tight `Cu2Qu` (`max_err=0.45`) and TrueType `gasp` symmetric smoothing do the rest.
- **Strict Fixed-Pitch Programming Ligatures (`calt`):**
  `->`, `<-`, `<->`, `=>`, `<=`, `<=>`, `-->`, `<--`, `==>`, `<==`, `~>`, `==`, `===`, `!=`, `!==`, `>=`, `<>`, `|>`, `<|`, `>>`, `<<`, `:=`, `::`, `:::`, `&&`, `||`, `??`, `?.`, `++`, `--`, `**`, `//`, `/*`, `*/`, `<!--`, `..`, `...`, `..=`. Longer runs of one sign (`---`, `///`, `=======`) stay as typed.
- **OpenType Stylistic Sets:**
  - `ss01` / `zero`: Slashed zero (`0`)
  - `ss02`: Art Deco diamond zero (`0`)
  - `ss03`: Two-story spectacle `g`

## Budapest Mono Beitie (碑帖)

**Carved in stone, written in ink.** The upright is drawn as if cut with a chisel; the italic is written with a pen. The Chinese follows the same idea: Song (宋体), the style of woodblock carving, sits with the upright, and Kaiti (楷体), the handwritten style, sits with the italic. *Bei* (碑) is an inscription carved in stone, *tie* (帖) a model of written calligraphy. Cell and line height are Plaque's, so switching members moves no text.

![Budapest Mono Beitie Overview](specimen/renders/beitie_specimen_overview.png)

**Signature forms**

- Triangular wedge serifs with flat feet, chisel-cut flat stroke ends, thick verticals against thin horizontals (`100 / 76` in Regular, where Plaque has `92 / 84`).
- Rounds that lean to the left, as a brush or a broad pen writes them, and hard shoulders where a stroke turns down.
- Lozenge dots everywhere: `i j . , : ; ! ?`, the diaeresis and the dot accent.
- `l` with a flag and a tail to the right, `1` with a nose and a wedge foot, `I` with wedges at top and bottom, so `I l 1 |` never blur together.
- `t` with a slanted cut top, `y` with a straight tail and a flat foot, a two-story `a`, and a two-story spectacle `g` with a wedge for an ear.
- `0` with a lozenge core, a flat-topped `3`, beaked arm ends on `2 5 7 E F L T Z`, a blade tail on `Q`, and legs on `K` and `R` that swell and run out to the right like a brush stroke.
- Punctuation is cut, in the italic too: sharp mitred `< > ^`, a six-cut `*`, wedge quotes, and sharp heads on the ligature arrows.
- The italic lowercase is a chancery hand: slanting flags, thin upstrokes, and heavy downstrokes that leave in a point. Nothing loops; the loops belong to Plaque.
- Box-drawing strokes reach 20 design units past the cell edge, so neighbouring cells overlap and no hairline gaps show between them.

**Stylistic sets.** The feature tags are shared; what they switch to depends on the member.

| Feature | Budapest Mono Plaque | Budapest Mono Beitie |
|---|---|---|
| default `0` | bar zero | lozenge-core zero |
| `ss01` / `zero` | slashed zero | slashed zero |
| `ss02` | Art Deco diamond zero | round-dot zero |
| `ss03` | two-story `g` (default: single-story) | single-story `g` (default: two-story) |

**Made for high-DPI screens.** The wedge serifs and the thin horizontals (76% of the stems in Regular, 65% in Bold) are drawn for displays at 150% scaling or more, such as a 4K panel at 175%. At 100% scaling and 12–13 px the horizontals fall under one pixel and turn grey; **Budapest Mono Plaque** is the better choice there.

**Chinese pairing** (strict 2:1, like Plaque):

| Style | Chinese |
|---|---|
| Regular | Source Han Serif SC SemiBold (思源宋体) |
| Bold | Source Han Serif SC Bold |
| Italic | LXGW WenKai Regular (霞鹜文楷), leaning 5° |
| Bold Italic | LXGW WenKai Medium, leaning 5° |

The four marks WenKai lacks fall back to upright Source Han Serif.

VS Code (`settings.json`):

```json
{
  "editor.fontFamily": "'Budapest Mono Beitie', monospace",
  "editor.fontLigatures": "'calt' 1"
}
```

Open [specimen/beitie.html](specimen/beitie.html) in a browser for the full specimen page, with the family's first design and today's Plaque alongside.

## Installation

### Linux

```bash
mkdir -p ~/.local/share/fonts/budapest-mono
cp dist/ttf/*.ttf ~/.local/share/fonts/budapest-mono/
fc-cache -fv
```

This installs both members. Copy `dist/ttf/BudapestMonoPlaque-*.ttf` or `dist/ttf/BudapestMonoBeitie-*.ttf` to install only one.

### VS Code (`settings.json`)

```json
{
  "editor.fontFamily": "'Budapest Mono Plaque', monospace",
  "editor.fontLigatures": "'calt' 1"
}
```

Enable optional stylistic sets (e.g. slashed zero + two-story `g`):

```json
{
  "editor.fontLigatures": "'calt' 1, 'ss01' 1, 'ss03' 1"
}
```

## Build from Source

Requires Python 3.10+ with `fonttools`, `brotli`, and `pillow` (plus `pytest` and `uharfbuzz` for the tests):

```bash
python3 scripts/build.py                          # Build both members complete (Latin + CJK + NF); needs every donor
python3 scripts/build.py --member beitie          # Build one member: plaque, beitie or all (default)
python3 scripts/build.py --member beitie --lite --out-dir /tmp/bm  # Fast Latin-only build outside dist/ for glyph iteration
python3 scripts/qa.py                             # Run full QA on all 8 fonts (fixed-pitch, symmetry, CJK 2:1, NF, calt, facets)
python3 -m pytest tests                           # Unit tests, plus a glyph/metric regression check of both members
python3 scripts/render_specimen.py                # Render Plaque specimens (--member beitie for Beitie's)
python3 scripts/render_cn_nf_specimen.py          # Render bilingual Chinese + Nerd Font specimen (--member beitie)
```

`--out-dir` writes `<dir>/ttf` and `<dir>/woff2` instead of `dist/`. Without it, `--lite` replaces the complete fonts in `dist/` with Latin-only ones.

A complete build takes its Chinese and icon glyphs from donor fonts, which are never committed. Put them in `donors/` (git-ignored) or in a system or user font folder, or point the environment variables at them. Plaque's donors are listed in [AGENTS.md](AGENTS.md); Budapest Mono Beitie needs these six:

| Donor file | Used for | Environment variable |
|---|---|---|
| `SourceHanSerifSC-SemiBold.otf` | Regular Chinese | `BUDAPEST_SONG_REGULAR` |
| `SourceHanSerifSC-Bold.otf` | Bold Chinese | `BUDAPEST_SONG_BOLD` |
| `LXGWWenKai-Regular.ttf` | Italic Chinese | `BUDAPEST_KAI_REGULAR` |
| `LXGWWenKai-Medium.ttf` | Bold Italic Chinese | `BUDAPEST_KAI_BOLD` |
| `JetBrainsMonoNerdFontMono-Regular.ttf` | Regular and Italic icons | `BUDAPEST_NF_REGULAR` |
| `JetBrainsMonoNerdFontMono-Bold.ttf` | Bold and Bold Italic icons | `BUDAPEST_NF_BOLD` |

Source Han Serif 2.003 comes from [adobe-fonts/source-han-serif](https://github.com/adobe-fonts/source-han-serif) (`OTF/SimplifiedChinese`), LXGW WenKai 1.530 from [lxgw/LxgwWenKai](https://github.com/lxgw/LxgwWenKai/releases), and JetBrainsMono Nerd Font Mono from the [Nerd Fonts](https://github.com/ryanoasis/nerd-fonts/releases) 3.4.0 release. The build prints the file name, version and SHA-256 of every donor it uses.

Open [specimen/index.html](specimen/index.html) in a browser to test live typing and OpenType features.

## Credits & Licensing

- Budapest Mono Plaque Latin, symbols, box drawing, and ligature outlines: Budapest Mono Project.
- Built-in icon and CJK coverage incorporates glyphs from **Nerd Fonts** (MIT / SIL OFL), **Noto Sans CJK SC** (SIL OFL 1.1), and **AR PL UKai CN** (Arphic Public License).
- Budapest Mono Beitie takes its Chinese from **Source Han Serif SC** (思源宋体, SIL OFL 1.1) and **LXGW WenKai** (霞鹜文楷, SIL OFL 1.1), and its icons from **Nerd Fonts** (MIT / SIL OFL).
