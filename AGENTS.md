# AGENTS.md — Budapest Mono Design & Engineering Guide

This repository contains the design and build system for **Budapest Mono**, a coding and terminal typeface inspired by *The Grand Budapest Hotel*. It is designed to provide a clear, fatigue-free reading experience across both HiDPI/4K displays and standard monitors while carrying a refined early-20th-century Central European aesthetic.

---

## 1. Design Vision & Finalized Aesthetic Decisions

All design decisions below were iteratively reviewed and confirmed with the author (including real-terminal testing):

### Single Unified Family (`Budapest Mono`)
- Do **not** split Chinese or Nerd Font support into separate font families.
- The default family **`Budapest Mono`** (`dist/ttf/BudapestMono-{Regular,Bold,Italic,BoldItalic}.ttf`) ships all-in-one with **32,730 glyphs per style**:
  1. **Original Latin & Coding Symbols** (ASCII + Hungarian/Central European Latin + Math/Typographic + Box Drawing + Block Elements + Powerline + 35+ OpenType `calt` programming ligatures).
  2. **Built-in 2:1 Chinese (CJK)** (`21,891` glyphs: Unified Ideographs + fullwidth Simplified Chinese punctuation + Kana):
     - `Regular` → **Noto Sans CJK SC Medium** (matches Latin `v_stem = 98` optical gray)
     - `Bold` → **Noto Sans CJK SC Bold**
     - `Italic` → **AR PL UKai CN (`文鼎楷体`)** with a subtle `-5°` calligraphic lean, echoing the fountain-pen cursive English italic (falls back to Noto Sans CJK SC for rare characters outside UKai)
     - `Bold Italic` → **Noto Sans CJK SC Bold** with `-8°` lean
  3. **Built-in Nerd Font v3 Icons** (`10,381` icons: Devicons, Seti-UI, Font Awesome + Ext, Codicons, Octicons, Pomicons, Weather, Font Logos, Powerline Extra, IEC Power, and Material Design Icons in supplementary Plane 15 `U+F0001–F1AF0` via `cmap` Format 12).
- `dist/woff2/BudapestMono-*.woff2` remains a lightweight Latin-only webfont (~19–24 KB) for the browser playground (`specimen/index.html`).

### Upright Aesthetic: Viennese Engraved Semi-Serif (Option 2)
- Inspired by Central European hotel brass plaques & Viennese Secession typography, disciplined for coding:
  - **Refined coding-safe stroke contrast:** `Regular` `v_stem=98 / h_stem=84` (~86% ratio), `Bold` `134 / 114`, `Italic` `94 / 78` (`thin=58`), `BoldItalic` `128 / 104` (`thin=76`). Never drop horizontal contrast too thin (<75%), or small 12–14px terminals turn faint gray.
  - **Screen-crisp chiseled serifs:** Top-left angled wedge serifs (`b, d, h, i, j, k, l, m, n, p, r, u, 1`) and solid beveled flared feet (`tip_h = 54` in Regular, `66` in Bold — never use subpixel thin tips like `26` that fuzz out on 1x monitors).
  - **Signature letterforms:** Two-story humanist `a`, full-width balanced two-story spectacle `g` (matches `a` width!), graceful curved `R` leg and calligraphic `Q` tail, rounded-dot `0` by default (plus `ss01` slashed zero, `ss02` Art Deco diamond zero, `ss03` single-story `g`).
  - **Generous coding dots:** Punctuation dots (`. , : ; ! ?`) use `r = 64` (Bold `76`), tittles (`i, j`) use `r = 60` (Bold `72`, Italic `56`/`68`), centered cleanly above baseline (`y = 66`).

### Italic Aesthetic: Fountain-Pen Cursive Handwriting
- True cursive lowercase (`a–z` in `italic_lower.py`) with oblique calligraphic nib modulation (`nib_angle_deg = 34°`), single-story `a`, looped tall ascenders (`b, h, k, l`), sweeping descenders (`f, g, j, y`), and upward exit flicks — paired with slanted engraved uppercase & figures (`-11°`) and `AR PL UKai` Chinese calligraphy.

### Strict Monospace & Optical Rhythm Rules (Hard-Won Lessons!)
- **Design space vs Compiled UPM:**
  - All glyph builders author in clean **1000 UPM** coordinates (`advance = 600`, `ascender = 880`, `descender = -240`, `cap_height = 725`, `x_height = 560`).
  - `builder.py` compiles at **`UPM_SCALE = 2` → `2000 UPM`** (`advance = 1200` halfwidth, `2400` fullwidth CJK, `ascender = 1760`, `descender = -480`) for 2× finer HiDPI TrueType curve resolution with exact zero-drift integer scaling.
- **Harmonized width envelope (critical for smooth terminal reading!):**
  - Standard lowercase fills `[58, 542]` (`W ≈ 475–502`); narrow verticals (`i, l, j, t, f, r, I, 1`) are optically widened & centered (`W ≈ 416–440` in design space) so there are **no fake mid-word spaces** and `r` never looks bloated next to `i`.
  - **No overhangs / asymmetric shifts:** Every upright alphanumeric MUST have `LSB >= 30`, `RSB >= 30` (Bold `>= 24`), and `|LSB - RSB| <= 36` (enforced automatically by `scripts/qa.py`).
  - **Balanced `a` vs `g`:** `g` width must stay within `0.85–1.20×` of `a` width (currently `a = 947, g = 958` in 2000 UPM).
- **HiDPI Curve Quality Rules:**
  - Elliptical arcs (`e, c, C, G, B, D, P, R`) use **exact analytical inner/outer cubic arcs** in `drawing.py` (~32–60 pts, zero facets).
  - General stroked curves (`s, S, a, b, d, g, r`, all cursive italic) run **inner-bend bowtie/self-intersection removal** followed by **Philip Schneider least-squares cubic Bézier fitting** (`fit_tol = 0.85`), keeping floating-point precision all the way into `Cu2QuPen(RoundingPen(TTGlyphPen), max_err=0.45)`.
  - `head.flags = 0x0003` (do **not** set bit 3 `force integer ppem`), `gasp = {0xFFFF: 0x000A}` (symmetric grayscale + subpixel smoothing), `OS/2` version `4` with `USE_TYPO_METRICS` (`1 << 7`) and `panose.bProportion = 9`, `post.isFixedPitch = 1`.
- **Programming Ligatures (`calt`):**
  - Always use the **fixed-pitch `LIG` spacer technique** (`advance = 1200`, artwork spanning `[-(N-1)*1200, 1200]`) so `isFixedPitch = 1` and terminal cursor column alignment stay 100% intact.

---

## 2. Repository Structure

```text
budapest_font/
├── AGENTS.md                        # This design & engineering guide
├── README.md                        # User-facing overview & install instructions
├── pyproject.toml                   # Python package metadata (fonttools, brotli)
├── src/budapest/
│   ├── __init__.py                  # Version string (__version__)
│   ├── metrics.py                   # StyleConfig & STYLES (Regular, Bold, Italic, BoldItalic)
│   ├── drawing.py                   # GlyphCanvas, analytical arcs, bowtie cleanup, Schneider cubic fitter
│   ├── features.py                  # OpenType FEA generator (35+ calt ligatures, ss01-ss03, zero)
│   ├── builder.py                   # Core 2000-UPM TrueType & WOFF2 compiler (Cu2Qu, gasp, OS/2, GSUB)
│   ├── merger.py                    # Portable Nerd Font v3 & 2:1 CJK (Noto Sans + UKai) glyph merger
│   └── glyphs/
│       ├── uppercase.py             # Upright A-Z (Viennese Engraved Semi-Serif)
│       ├── lowercase.py             # Upright a-z + g.ss03
│       ├── digits.py                # 0-9 + zero.ss01 (slashed) + zero.ss02 (diamond)
│       ├── punctuation.py           # ASCII punctuation, brackets, quotes, operators, .notdef
│       ├── italic_lower.py          # True fountain-pen cursive lowercase a-z
│       ├── italic_upper.py          # Slanted uppercase, digits, and italic punctuation
│       ├── latin_ext.py             # Central European (Hungarian/Czech/Polish/German/French) & symbols
│       ├── box_drawing.py           # Box Drawing (U+2500-257F), Block Elements (U+2580-259F), Powerline
│       └── ligatures.py             # 35+ multi-cell fixed-pitch ligatures + LIG spacer
├── scripts/
│   ├── build.py                     # Main build CLI (unified full build or --lite for 3s Latin rebuilds)
│   ├── qa.py                        # Automated QA (fixed/dual-pitch, symmetry, CJK 2:1, NF, HarfBuzz calt)
│   ├── render_specimen.py           # Renders specimen_overview.png, specimen_code.png, glyph_grid.png
│   ├── render_cn_nf_specimen.py     # Renders specimen_cn_nf.png (Chinese 2:1 + Kaiti + Nerd Font v3)
│   └── preview_styles.py            # Original 3-style aesthetic comparison generator
├── specimen/
│   ├── index.html                   # Interactive Grand Budapest browser playground (uses dist/woff2/)
│   ├── previews/                    # Early aesthetic & proportion comparison sheets
│   └── renders/                     # Compiled-font visual review PNGs (overview, code, grid, cn_nf, hidpi)
└── dist/
    ├── ttf/                         # Unified BudapestMono-{Regular,Bold,Italic,BoldItalic}.ttf (32,730 glyphs)
    └── woff2/                       # Lightweight Latin webfonts for specimen/index.html
```

---

## 3. Environment Setup on a New Machine

### Python Dependencies (Python 3.10+)
```bash
pip install fonttools brotli pillow
# Optional (only needed for scripts/preview_styles.py):
pip install pycairo
```
> Note: Pillow must have `raqm` / HarfBuzz support enabled (standard on Linux/macOS wheels) for `calt` ligature shaping in `qa.py` and specimen scripts. Check with:
> `python3 -c "from PIL import features; print(features.check('raqm'))"`

### Donor Fonts Required for Full CJK + Nerd Font Builds
`scripts/build.py --lite` needs **zero external fonts** and builds in ~3 seconds.

For a full unified build (`scripts/build.py` without `--lite`), install these open-source donor fonts (automatically discovered by `src/budapest/merger.py` via known paths + `fc-match`):

- **Ubuntu / Debian:**
  ```bash
  sudo apt install fonts-noto-cjk fonts-arphic-ukai
  # Install JetBrainsMono Nerd Font Mono (or Symbols Nerd Font Mono) into ~/.local/share/fonts/
  ```
- **Arch Linux:**
  ```bash
  sudo pacman -S noto-fonts-cjk ttf-arphic-ukai ttf-jetbrains-mono-nerd
  ```
- **macOS (Homebrew):**
  ```bash
  brew install --cask font-noto-sans-cjk-sc font-jetbrains-mono-nerd-font
  # Optional Kaiti italic donor: place ukai.ttc in ~/Library/Fonts/ (falls back to Noto if absent)
  ```
- **Custom Path Overrides (works on any OS):**
  ```bash
  export BUDAPEST_NF_REGULAR=/path/to/JetBrainsMonoNerdFontMono-Regular.ttf
  export BUDAPEST_NF_BOLD=/path/to/JetBrainsMonoNerdFontMono-Bold.ttf
  export BUDAPEST_NOTO_MEDIUM=/path/to/NotoSansCJK-Medium.ttc
  export BUDAPEST_NOTO_BOLD=/path/to/NotoSansCJK-Bold.ttc
  export BUDAPEST_UKAI=/path/to/ukai.ttc
  ```

---

## 4. Development, Build & QA Workflow

### Fast Iteration Loop (Latin / Ligatures / Metrics — ~3 seconds)
When tuning glyph outlines, weights, kerning/sidebearings, or ligatures, always iterate with `--lite` first:
```bash
python3 scripts/build.py --lite
python3 scripts/qa.py
python3 scripts/render_specimen.py
```

### Full Unified Production Build (Latin + 2:1 CJK + Nerd Font v3)
Single-process takes ~3.5 minutes; run all 4 styles in parallel (~60–75 seconds on multi-core CPUs):
```bash
python3 scripts/build.py --styles Regular &
python3 scripts/build.py --styles Bold &
python3 scripts/build.py --styles Italic &
python3 scripts/build.py --styles BoldItalic &
wait

python3 scripts/qa.py
python3 scripts/render_specimen.py
python3 scripts/render_cn_nf_specimen.py
```

### Local Terminal Installation (Linux)
```bash
mkdir -p ~/.local/share/fonts/budapest-mono
cp dist/ttf/*.ttf ~/.local/share/fonts/budapest-mono/
fc-cache -fv
# Restart your terminal emulator to reload the updated TTFs
```

---

## 5. Checklist for Future AI Agents Modifying This Font

1. **Always run `python3 scripts/qa.py` after any change.** It enforces:
   - `post.isFixedPitch == 1` & `OS/2.panose.bProportion == 9`
   - Strict `1200` (halfwidth) / `2400` (fullwidth CJK) advance widths
   - Symmetric sidebearings & zero cell-edge collisions across all 62 upright alphanumerics
   - Balanced `a` vs `g` visual width
   - Live HarfBuzz `calt` ligature substitution & width preservation
   - Nerd Font BMP + Plane-15 (`U+F02A2`) coverage & CJK `2:1` shaping ratio
2. **Always visually inspect rendered PNGs after outline edits:**
   - Check `specimen/renders/glyph_grid.png` (individual shapes & alignment)
   - Check `specimen/renders/specimen_code.png` (13–30px real coding legibility & seamless box drawing)
   - Check `specimen/renders/specimen_cn_nf.png` (Chinese 2:1 grid, Kaiti italic, Nerd Font icons)
   - If modifying `drawing.py` or curved glyphs, render a 280px zoom test (`specimen/renders/hidpi_curves_zoom.png`) to confirm zero facets, bowties, or seam cracks.
3. **Never overwrite native Budapest Mono Powerline/Box-Drawing glyphs during merging** — `inject_nerd_font` skips codepoints already present in `cmap` so native full-cell `[-480, 1760]` Powerline triangles and pills stay gap-free.
4. **Bump `__version__` in `src/budapest/__init__.py`** when cutting a new release.
