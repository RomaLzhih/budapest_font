# Budapest Mono

A monospaced coding typeface inspired by *The Grand Budapest Hotel* — pairing a **Viennese Engraved Semi-Serif** upright architecture with a **fountain-pen cursive handwriting italic**, strict `2000 UPM / 1200-unit` fixed-pitch metrics, built-in **2:1 Chinese (CJK)** support, **10,380+ Nerd Font v3 icons**, and **35+ OpenType programming ligatures** all inside one unified family.

![Budapest Mono Overview](specimen/renders/specimen_overview.png)
![Budapest Mono Code & Terminal TUI](specimen/renders/specimen_code.png)
![Budapest Mono Chinese & Nerd Font](specimen/renders/specimen_cn_nf.png)

## Family Files

All 4 styles include **English/Central European Latin + 21,890+ Chinese CJK (2:1) + 10,380+ Nerd Font v3 icons + Box Drawing + 35+ Ligatures** by default:

| Style | Weight | Desktop / Terminal (`.ttf`) | Web Lite (`.woff2`) |
|---|---|---|---|
| **Budapest Mono Regular** | 400 | `dist/ttf/BudapestMono-Regular.ttf` | `dist/woff2/BudapestMono-Regular.woff2` |
| **Budapest Mono Bold** | 700 | `dist/ttf/BudapestMono-Bold.ttf` | `dist/woff2/BudapestMono-Bold.woff2` |
| **Budapest Mono Italic** *(Cursive + 楷体)* | 400 | `dist/ttf/BudapestMono-Italic.ttf` | `dist/woff2/BudapestMono-Italic.woff2` |
| **Budapest Mono Bold Italic** *(Cursive)* | 700 | `dist/ttf/BudapestMono-BoldItalic.ttf` | `dist/woff2/BudapestMono-BoldItalic.woff2` |

## Highlights

- **Viennese Engraved Semi-Serif Upright:** Balanced stroke contrast tuned for both standard 1x terminals and 4K/Retina displays, chiseled wedge serifs, harmonized glyph width envelope (`i/l/r/t/f` balanced with `a/g/e/o/n`), generous coding punctuation dots (`. , : ; ! ? i j`), and unambiguous `0 / O / 1 / l / I`.
- **True Cursive Handwriting Italic + Kaiti (`文鼎楷体`) Chinese:** Fountain-pen cursive English lowercase paired with handwritten Kaiti Chinese comments, while upright Regular & Bold use crisp **Noto Sans CJK SC** (`思源黑体`) strictly at **2:1** fullwidth (`2400` CJK = `2 × 1200` Latin).
- **Full Nerd Font v3 Built-In:** 10,380+ official Nerd Font icons (Devicons, Seti-UI, Font Awesome, Codicons, Octicons, Material Design Icons in supplementary plane, Powerline Extra, Weather, IEC Power) centered cleanly inside 1200-unit cells.
- **HiDPI-Ready Smooth Curves:** Compiled at `2000 UPM` using analytical elliptical arcs, inner-bend bowtie cleanup, Philip Schneider least-squares cubic fitting, tight `Cu2Qu` (`max_err=0.45`), and TrueType `gasp` symmetric smoothing.
- **Strict Fixed-Pitch Programming Ligatures (`calt`):**
  `->`, `<-`, `<->`, `=>`, `<=`, `<=>`, `-->`, `<--`, `==>`, `<==`, `~>`, `==`, `===`, `!=`, `!==`, `>=`, `<>`, `|>`, `<|`, `>>`, `<<`, `:=`, `::`, `:::`, `&&`, `||`, `??`, `?.`, `++`, `--`, `**`, `//`, `/*`, `*/`, `<!--`, `..`, `...`, `..=`
- **OpenType Stylistic Sets:**
  - `ss01` / `zero`: Slashed zero (`0`)
  - `ss02`: Art Deco diamond-dot zero (`0`)
  - `ss03`: Single-story open-hook `g`

## Installation

### Linux

```bash
mkdir -p ~/.local/share/fonts/budapest-mono
cp dist/ttf/*.ttf ~/.local/share/fonts/budapest-mono/
fc-cache -fv
```

### VS Code (`settings.json`)

```json
{
  "editor.fontFamily": "'Budapest Mono', monospace",
  "editor.fontLigatures": "'calt' 1"
}
```

Enable optional stylistic sets (e.g. slashed zero + single-story `g`):

```json
{
  "editor.fontLigatures": "'calt' 1, 'ss01' 1, 'ss03' 1"
}
```

## Build from Source

Requires Python 3.10+ with `fonttools`, `brotli`, and `pillow`:

```bash
python3 scripts/build.py                 # Build complete Budapest Mono (Latin + CJK + NF)
python3 scripts/build.py --lite          # Fast Latin-only build for glyph iteration
python3 scripts/qa.py                    # Run full QA (fixed-pitch, symmetry, CJK 2:1, NF, calt)
python3 scripts/render_specimen.py       # Render core specimens
python3 scripts/render_cn_nf_specimen.py # Render bilingual Chinese + Nerd Font specimen
```

Open [specimen/index.html](specimen/index.html) in a browser to test live typing and OpenType features.

## Credits & Licensing

- Original Budapest Mono Latin, symbols, box drawing, and ligature outlines: Budapest Mono Project.
- Built-in icon and CJK coverage incorporates glyphs from **Nerd Fonts** (MIT / SIL OFL), **Noto Sans CJK SC** (SIL OFL 1.1), and **AR PL UKai CN** (Arphic Public License).
