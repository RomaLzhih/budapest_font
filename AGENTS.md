# AGENTS.md — Budapest Mono Design & Engineering Guide

This repository contains the design and build system for **Budapest Mono**, a coding and terminal typeface inspired by *The Grand Budapest Hotel*. It is designed to provide a clear, fatigue-free reading experience across both HiDPI/4K displays and standard monitors while carrying a refined early-20th-century Central European aesthetic.

---

## 1. Design Vision & Finalized Aesthetic Decisions

All design decisions below were iteratively reviewed and confirmed with the author (including real-terminal testing), except where a section says otherwise:

### Single Unified Family, Two Members (`Budapest Mono Plaque` + `Budapest Mono Beitie`)
- The family has **two members**, each with four styles (Regular, Bold, Italic, Bold Italic), and every style of each member ships all-in-one (Latin + 2:1 CJK + Nerd Font icons):
  - **`Budapest Mono Plaque`** (铭牌): an engraved calling card with a cursive italic, `dist/ttf/BudapestMonoPlaque-*.ttf`. Redrawn from scratch on 2026-12-28; what it was before, a semi-serif with narrower letters, is called *the first design* below. Everything in this section outside the Beitie subsection describes Plaque.
  - **`Budapest Mono Beitie`** (碑帖): carved roman, written italic, `dist/ttf/BudapestMonoBeitie-*.ttf`. See *Budapest Mono Beitie (碑帖) Design Rules* below.
  - Both members share this repository, the build, QA, the docs and one `__version__`.
  - **Both cells are 600 / 1000 em wide** and the line height is the same, so switching members moves no text. The cell is still a value of the style: never write 600 (or 1200 compiled) into code, read `StyleConfig.advance`. Plaque was 660 wide for one evening (commit `274b5a8`), and everything shared can handle cells of different widths since.
- Do **not** split Chinese or Nerd Font support into separate font families. This rule is about CJK and icons, and it holds for both members.
- **The two members must keep different font names.** Editors and terminals pick a font only by name + weight + slant, and the two members have exactly the same weights and slants. If they shared name ID 1, or if a typographic family (name ID 16) grouped all eight fonts, matchers such as fontconfig could not tell them apart, and a terminal set to `Budapest Mono Plaque` could get Beitie. So name ID 1 is `Budapest Mono Plaque` vs `Budapest Mono Beitie` (PostScript `BudapestMonoPlaque-*` vs `BudapestMonoBeitie-*`), and neither sets a shared name ID 16. "One family" lives in the name prefix, the repository, the build, the docs and the version, the way Monaspace Neon and Argon are one family.
- **`Budapest Mono Plaque`** (`dist/ttf/BudapestMonoPlaque-{Regular,Bold,Italic,BoldItalic}.ttf`) ships all-in-one with **32,730 glyphs per style**:
  1. **Original Latin & Coding Symbols** (ASCII + Hungarian/Central European Latin + Math/Typographic + Box Drawing + Block Elements + Powerline + 35+ OpenType `calt` programming ligatures).
  2. **Built-in 2:1 Chinese (CJK)** (`21,891` glyphs: Unified Ideographs + fullwidth Simplified Chinese punctuation + Kana):
     - `Regular` → **Noto Sans CJK SC Medium** (matches the optical gray of the Latin, `v_stem = 92`)
     - `Bold` → **Noto Sans CJK SC Bold**
     - `Italic` → **AR PL UKai CN (`文鼎楷体`)** with a subtle `-5°` calligraphic lean, echoing the fountain-pen cursive English italic (falls back to Noto Sans CJK SC for rare characters outside UKai)
     - `Bold Italic` → **Noto Sans CJK SC Bold** with `-8°` lean
     - Scaled 2.04 (Noto) and 2.10 (UKai) and centred in the 2400 cell, as in the first design. UKai sits low in its em: from a scale of 2.14 on, characters leave the line.
  3. **Built-in Nerd Font v3 Icons** (`10,381` icons: Devicons, Seti-UI, Font Awesome + Ext, Codicons, Octicons, Pomicons, Weather, Font Logos, Powerline Extra, IEC Power, and Material Design Icons in supplementary Plane 15 `U+F0001–F1AF0` via `cmap` Format 12). They grow with the cell (`s.advance / 600`), so icons that join their neighbours, such as progress bars, still reach both edges.
- `dist/woff2/BudapestMonoPlaque-*.woff2` remains a lightweight Latin-only webfont (~16 KB) for the browser playground (`specimen/index.html`).
- **`Budapest Mono Beitie`** ships the same way with **32,746 glyphs per style**. The 16 extra glyphs are CJK `U+9FF0–9FFF`, which Source Han Serif has and Noto Sans CJK does not. Its Latin-only webfonts `dist/woff2/BudapestMonoBeitie-*.woff2` (~18–24 KB) serve `specimen/beitie.html`, which loads Chinese from the TTFs through `unicode-range`.

### Upright Aesthetic: Engraved Calling Card (名片)
The author chose this design on 2026-12-28 from three proposals (brass plaque 600, calling card 660, signboard 720). At 660 it proved too wide in their own terminals; mock-ups of kitty and Ghostty at 13 pt settled it at 600 the same day. **They have seen the 600 version only in those mock-ups so far.** Glyphs live in `src/budapest/plaque/`; values below are design units (1000 UPM).

A terminal rounds the cell to whole pixels. At 13 pt on the author's Mac (26 px per em) 600 is 16 px in kitty and Ghostty; 660 is 18 px in kitty, which rounds up, and 17 px in Ghostty, which rounds to the nearest. Before changing the cell or the weights, show them mock-ups with the real cells.

- **The idea:** lettering cut into a copper plate for a visiting card. Strokes of almost even weight, rounds that lean towards a square, and a needle-fine spur at every corner where a stroke ends.
- **Weights** (`PLAQUE_STYLES` in `metrics.py`):

  | Style | `v_stem` | `h_stem` | `thin_stem` (upstrokes of the cursive) |
  |---|---|---|---|
  | Regular | 92 | 84 | 70 (not used) |
  | Bold | 130 | 112 | 90 (not used) |
  | Italic | 89 | 81 | 72 |
  | Bold Italic | 126 | 108 | 90 |

- **Heights:** capitals and figures 700, x-height 530, ascenders 774, descenders −205, overshoot 12.
- **Coding-safe contrast:** level strokes keep at least 75% of the upright ones (now 86–91%), and the bars of letters and figures stay at 1.75 px or more at 24.58 px per em, the author's 4K terminal. `tests/test_members.py` holds both. The upstrokes of the cursive are 1.77 px there, thinner where room is short: 1.70 in the loops of `b h k l`, 1.63 in `w`, 1.45 in the arches of `m`.
- **Rounds:** squareness 1.19 (`SQUARE` in `plaque/kit.py`; 1.0 is an ellipse), 1.12 in the cursive.
- **Spurs** reach 16 out of a corner, 13 at the end of a curve, 11 on `m w M W`. That is 0.4 px in the terminal on purpose: at text sizes they only sharpen the corners, from about 40 px up they are the character of the face. Do not thicken them into serifs.
- **Slabs:** flat feet as thick as a level stroke fill the cell of `i j l r 1 I`.
- **Dots are square** (`.` `:` `i` `ä` …): under the `ENGRAVED` pen style `GlyphCanvas.dot_oval` draws a dot of radius r as a block 1.80 r wide and 1.64 r high, leaning 11° in the italic.
- **Signature forms. Never "normalize" them:**
  - `g` is one-story by default, two-story as `ss03` (upright only); `a` stays two-story;
  - `0` has an upright bar; `ss01` / `zero` give the slashed zero, `ss02` the lozenge zero;
  - `R` has a straight leg, `Q` a stub of a tail that crosses the bowl;
  - stroke ends are cut flat, `< > ^` and the ligature arrows are mitred, `*` is one six-armed star.

### Italic Aesthetic: Fountain-Pen Cursive Handwriting
- True cursive lowercase (`plaque/italic.py`): single-story `a`, looped tall ascenders (`b, h, k, l`), sweeping descenders (`f, g, j, y`), strokes that enter from the left and leave with an upward flick, paired with the slanted upright capitals and figures and `AR PL UKai` Chinese calligraphy.
- It was redrawn with the upright, on the same graver, with flat cuts and spurs. The first cursive (`glyphs/italic_lower.py`, now drawn by Beitie only) could not be stretched when the letters grew wider: its loops closed to pinholes and its joins opened.
- Everything is drawn upright and sheared by −11° at the end. The slant takes 9% off an upstroke, which `Quill` adds beforehand.

### Budapest Mono Beitie (碑帖) Design Rules
Carved roman, written italic: the upright is cut like an inscription, the italic is written with a pen, and the Chinese pairs the same way (Song with the upright, Kaiti with the italic). The author approved the look from a specimen page; `specimen/beitie.html` is its successor and the reference for the look. Design spec: `docs/superpowers/specs/2026-12-10-beitie-mono-design.md`. Glyphs live in `src/budapest/beitie/`; values below are design units (1000 UPM).

- **Weights** (`_BEITIE_WEIGHTS` in `metrics.py`):

  | Style | `v_stem` | `h_stem` | `thin_stem` |
  |---|---|---|---|
  | Regular | 96 | 76 | 58 |
  | Bold | 132 | 88 | 76 |
  | Italic | 92 | 74 | 57 |
  | Bold Italic | 126 | 84 | 74 |

- **Thin strokes are sized for the terminal (2026-12-11).** The Regular and Italic `h_stem` were 62 and 60. The author then reported that English text looked frayed (毛躁) in the terminal. The cause, measured:
  - Ghostty at 10 pt on the author's screen (3840×2160, scale 1.5, text scaling 1.23) renders at 24.58 px per em, with grayscale antialiasing and light hinting (FreeType fits vertically only and does not round stroke widths).
  - A 62-unit stroke is then 1.5 px: one solid row of pixels and one half-lit row, the worst case. Ghostty's default text blending behaves like blending in gamma space, so on a dark theme the half-lit row gives about 29% of the light. Thin strokes looked dim and uneven next to the stems (2.36 px, never the problem).
  - Ruled out by measurement: hinting, overlapping contours, the wedge serifs and the join thinning (0.58).
  - The fix: `h_stem` 76 and 74, so thin bars are 1.83 px there (Italic 1.78). The thin diagonals that do not follow `h_stem` went up with it in the non-bold styles: `w` 0.60 → 0.68 × `v_stem`, `x` 0.70 → 0.78, the arm of `k` 0.80 → 0.86, `W` 0.64 → 0.70. Bold and Bold Italic were already at 2 px or more and did not change, and the cursive italic lowercase (drawn with `thin_stem`) did not change either.
  - `tests/test_members.py` keeps the thin bars of every style at 1.75 px or more at 24.58 px per em. Do not thin them again.
  - These values come from rendering measurements. The author has not reviewed them in the terminal yet.
- **Upright geometry** (Regular / Bold, `Proportions` in `beitie/kit.py`): lowercase stems' outer edges at x = 98 / 80, lowercase rounds at 76 / 60; capital stems at 82 / 66, capital rounds at 60 / 46. Wedge serifs reach out 56 / 44, stand 64 / 74 high and end in a tip 16 / 20 thick; the head flags of narrow letters reach 58 / 46; a capital stem at the cell edge takes a shorter outer serif (0.9 × reach). Blade arms are 0.64 × `v_stem` at the root and 0.38 × `v_stem` at the end; thin bars are 0.98 × `h_stem`. Arches and bowls thin to 0.58 where they join a stem. Bold keeps only 0.45 of the Regular's flare at stroke ends.
- **Dots:** the `i`/`j` dots are lozenges with half-diagonals 66 × 74 (Bold 80 × 88). Under the `CARVED` pen style every other round dot of radius r (punctuation, diaeresis, dot accent) is drawn by `GlyphCanvas.dot_oval` as a lozenge 1.16r × 1.30r.
- **Signature forms. Never "normalize" them:**
  - `l` has a right tail and a blade flag; `1` has a nose and a blade base; `I` has two-sided blades top and bottom.
  - `t` has a slanted cut top; `y` has a straight tail and a flat foot.
  - `g` is a two-story spectacle `g` with a flat blade ear (`ss03`: single-story); `a` stays two-story.
  - `0` has a lozenge core; `ss01` / `zero` give the slashed zero and `ss02` the round-dot zero. In Plaque the default is a bar and `ss02` the lozenge; the UI names of `ss02` and `ss03` follow the member (`features.py`).
  - `3` is flat-topped; the arm ends of `7 2 E F T Z L` carry a beak.
  - `Q` has a blade tail; `R` and `K` have straight legs with wedge feet.
  - Upright punctuation: flat-cut stroke ends, sharp mitred `< > ^`, a six-cut `*`, wedge quotes, a one-cut grave; ligature arrows have sharp mitred heads and flat-cut shafts.
  - `ß` is a long s with the hook of the `f`, whose two bowls meet the stem at its waist; `ı` and the accented `i` letters are built on the Beitie dotless `i`.
  - Italic lowercase keeps the cursive of the first design (`glyphs/italic_lower.py`), with lozenge dots, and the ascender loops of `b h k l` become an entry beak and a straight stem. Italic punctuation stays round.
- **Chinese pairing** (`inject_cjk_beitie` in `merger.py`): Regular takes Source Han Serif SC SemiBold and Bold takes Source Han Serif SC Bold, scaled 2.04, centred in the 2400 cell, `dy = 640 − 382 × 2.04` (the Noto placement of the first design). Italic takes LXGW WenKai Regular and Bold Italic takes LXGW WenKai Medium, scaled 2.06, leaning 5°, glyph centre at y = 628. The four code points WenKai lacks (`U+302E U+302F U+3031 U+3032`) fall back to upright Source Han Serif. No Han ideograph may leave its 2400 × [−480, 1760] box.
- **Box-drawing bleed:** every point on a cell edge (x = 0 or 600, y = descender or ascender) of `U+2500–259F` moves 20 units outwards (`bleed_box` in `beitie/extras.py`) so neighbouring cells overlap without hairline gaps. Diagonals `U+2571–2573` and shades `U+2591–2593` are left alone. Beitie only.
- **Deliberate. Do not "fix":**
  - contrast of the Bold styles, about 67% (88/132, 84/126), below Plaque's 75% floor. The Regular and Italic had about 65% (62/96) until 2026-12-11 and now run about 79% (76/96, 74/92): see the thin-stroke rule above;
  - wedge tips 16 thick (Bold 20), far thinner than the `tip_h = 54` of the first design;
  - lozenge dots instead of round ones;
  - body widths: rounds are narrower (`o` ≈ 448), serifed letters wider (`n` ≈ 518), and narrow letters fill the cell with blades and tails. What remains of the first design's rule is its purpose, no fake mid-word spaces: `i l t f r I 1`, blades and tails included, stay at least 380 wide, `j` at least 340.
  The price: at 100% scaling and 12–13 px the thin horizontals are still under a pixel (76 units is 0.97 px at 13 px) and the wedge tips are far thinner, so they turn grey. Beitie targets screens at 150% scaling or more.
- **Still binding for Beitie:** fixed pitch; the sidebearing rule (upright alphanumerics `LSB, RSB >= 30`, Bold `>= 24`, `|LSB - RSB| <= 36`), met by reshaping or moving glyphs, never by loosening thresholds; printable ASCII of the upright inside `[0, 1200]`; no polyline facets.
- **Italic capitals and figures** are the upright ones slanted, as in Plaque, so they overhang the cell: worst cases Italic 29 left / 49 right, Bold Italic 35.5 / 55.5 (Plaque 26 / 46 and 34 / 54). The author decided this needs no limit; `qa.py` prints the worst values and never fails on them.
- **Stroke machinery:** `drawing.py` is shared by both members, which change it only through pen styles. Beitie uses `CARVED` for the upright (lozenge dots, butt caps, mitred joins) and `CARVED_ITALIC` (lozenge dots), Plaque `ENGRAVED` and `ENGRAVED_ITALIC` (square dots, butt caps, mitred joins). `beitie/kit.py` trims stroke ends flat and clips outlines exactly, so curves stay cubic. A change to shared code that moves one point of either member fails `tests/test_original_unchanged.py`.
- Both members store hmtx `lsb = xMin` of the compiled outline for every glyph, keeping `head.flags = 0x0003` (bit 1 set).

### Strict Monospace & Optical Rhythm Rules (Hard-Won Lessons!)
- **Design space vs Compiled UPM:**
  - All glyph builders author in clean **1000 UPM** coordinates (`advance = 600`, `ascender = 880`, `descender = -240`; Plaque `cap_height = 700`, `x_height = 530`; Beitie `725`, `560`).
  - `builder.py` compiles at **`UPM_SCALE = 2` → `2000 UPM`** (`1200` halfwidth and `2400` fullwidth CJK, `ascender = 1760`, `descender = -480`) for 2× finer HiDPI TrueType curve resolution with exact zero-drift integer scaling.
  - The modules both members share (`glyphs/`) were drawn for a 600 cell and stretch their wide symbols by `k = s.advance / 600`. New symbols there must do the same.
- **Harmonized width envelope (critical for smooth terminal reading!):**
  - In Plaque `a e g n o` are 507–512 wide (Bold 524–532), `m` and `w` 534–538 (550); narrow letters (`i, l, t, f, r, I, 1`) are widened with slabs and bars to 400–436 (407–434) and centred, so there are **no fake mid-word spaces**; they may not fall below 380. `j` is 304 (327), as its hook and flag both point left. *(Beitie has its own widths, see its rules. The sidebearing rule below applies to both members.)*
  - **No overhangs / asymmetric shifts:** Every upright alphanumeric MUST have `LSB >= 30`, `RSB >= 30` (Bold `>= 24`), and `|LSB - RSB| <= 36` (enforced automatically by `scripts/qa.py`).
  - **Balanced `a` vs `g`:** `g` width must stay within `0.85–1.20×` of `a` width (Plaque: `a = 1014, g = 1018` in 2000 UPM).
- **HiDPI Curve Quality Rules:**
  - **A stem and the curve it turns into are ONE outline.** Two outlines that only just meet come apart on screen: the fonts carry no bytecode, so FreeType's auto-hinter (Ghostty, Pillow) moves every edge by itself. The first Bold `n` and `h` of the calling card had an arch and a stem overlapping by 1 unit and showed a light line across the shoulder at 56 px. Where a stroke does grow out of a stem, start it well inside (`root` in `plaque/kit.py`: 44 units). `tests/test_plaque_glyphs.py` renders the letters at risk and looks for such lines. The `5` had the same fault as a small tooth, seen only from about 200 px up: enlarge a glyph after redrawing it.
  - **After changing a width, compare every curve with the one before.** A curve whose ends move closer while its directions stay bends back or turns in a single spot. From 660 to 600 the entry of the italic `x` got a wave, the counters of the bold italic `a b d g p q` ran to a point, and the last stroke of `w` stuck out of its foot. Give the turn more room or a steeper direction.
  - Plaque draws a stroke from its two edges, each a chain of single cubics (`plaque/kit.py`): nothing is offset, sampled or fitted. The next two rules are about the shared `drawing.py` and Beitie.
  - Elliptical arcs (`e, c, C, G, B, D, P, R`) use **exact analytical inner/outer cubic arcs** in `drawing.py` (~32–60 pts, zero facets).
  - General stroked curves (`s, S, a, b, d, g, r`, all cursive italic) run **inner-bend bowtie/self-intersection removal** followed by **Philip Schneider least-squares cubic Bézier fitting** (`samples_per_seg = 32`, `fit_tol = 0.45`), keeping floating-point precision all the way into `Cu2QuPen(RoundingPen(TTGlyphPen), max_err=0.45)`.
  - `head.flags = 0x0003` (do **not** set bit 3 `force integer ppem`), `gasp = {0xFFFF: 0x000A}` (symmetric grayscale + subpixel smoothing), `OS/2` version `4` with `USE_TYPO_METRICS` (`1 << 7`) and `panose.bProportion = 9`, `post.isFixedPitch = 1`.
- **Programming Ligatures (`calt`):**
  - Always use the **fixed-pitch `LIG` spacer technique** (one cell wide, with the artwork of an N-character ligature reaching back over the N − 1 cells before it) so `isFixedPitch = 1` and terminal cursor column alignment stay 100% intact.
  - **No sign may vanish.** A run longer than its ligature (`---` in a diff, `///`, `=======`) stays as typed. Every position of a run needs its own `ignore sub`: once a glyph is `LIG`, those after it no longer see the run. The rule of the last glyph comes first, or `<---` loses a hyphen. Both were wrong until 2026-12-28, unnoticed because the tests shaped each ligature only by itself; `tests/test_ligatures.py` now reads back every word of two to four signs.

---

## 2. Repository Structure

```text
budapest_font/
├── AGENTS.md                        # This design & engineering guide
├── README.md                        # User-facing overview & install instructions
├── pyproject.toml                   # Python package metadata (fonttools, brotli)
├── docs/superpowers/                # Beitie design spec and implementation plan
├── donors/                          # Donor fonts for complete builds (git-ignored: never commit donor fonts)
├── src/budapest/
│   ├── __init__.py                  # Version string (__version__)
│   ├── metrics.py                   # StyleConfig, PLAQUE_STYLES (STYLES), BEITIE_STYLES and MEMBERS: cell, heights, weights
│   ├── drawing.py                   # GlyphCanvas, analytical arcs, bowtie cleanup, Schneider cubic fitter, PenStyle
│   ├── features.py                  # OpenType FEA generator (35+ calt ligatures, ss01-ss03, zero)
│   ├── builder.py                   # Core 2000-UPM TrueType & WOFF2 compiler (Cu2Qu, gasp, OS/2, GSUB)
│   ├── merger.py                    # Portable Nerd Font v3 & 2:1 CJK merger (Noto Sans + UKai; Source Han Serif + WenKai), donor lookup
│   ├── plaque/                      # Budapest Mono Plaque: engraved calling card, cursive italic
│   │   ├── kit.py                   # Graver: edges, spurs, slabs, stems, bowls, arches, and the numbers of each style
│   │   ├── lowercase.py             # Upright a-z, dotless i, two-story g.ss03
│   │   ├── uppercase.py             # Upright A-Z
│   │   ├── digits.py                # 0-9, zero.ss01 (slashed), zero.ss02 (lozenge)
│   │   ├── punctuation.py           # ASCII punctuation that differs from the shared one
│   │   ├── italic.py                # Quill: cursive a-z; slanted capitals and figures
│   │   ├── extras.py                # Caron, ring, cedilla, ogonek letters, sharp s, section, pi, <= >= ~> && ??
│   │   └── assemble.py              # Puts together every glyph of one Plaque style
│   ├── beitie/                      # Budapest Mono Beitie: carved upright, written italic
│   │   ├── kit.py                   # Carving kit: wedges, blades, exact cuts, flat-trimmed strokes, lozenges, Proportions
│   │   ├── lowercase.py             # Upright a-z, dotless i, g.ss03
│   │   ├── uppercase.py             # Upright A-Z
│   │   ├── digits.py                # 0-9, zero.ss01 (slashed), zero.ss02 (round dot)
│   │   ├── punctuation.py           # Cut ASCII punctuation, fitted inside the cell
│   │   ├── italic.py                # Italic: the first design's cursive with straightened b/h/k/l
│   │   ├── extras.py                # Sharp s, box-drawing bleed
│   │   └── assemble.py              # Puts together every glyph of one Beitie style
│   └── glyphs/                      # Shared by both members, except italic_lower.py
│       ├── punctuation.py           # ASCII punctuation, brackets, quotes, operators, .notdef
│       ├── italic_lower.py          # The first design's cursive lowercase a-z (Beitie only)
│       ├── latin_ext.py             # Central European (Hungarian/Czech/Polish/German/French) & symbols
│       ├── box_drawing.py           # Box Drawing (U+2500-257F), Block Elements (U+2580-259F), Powerline
│       └── ligatures.py             # 35+ multi-cell fixed-pitch ligatures + LIG spacer
├── scripts/
│   ├── build.py                     # Main build CLI (unified full build or --lite for 3s Latin rebuilds)
│   ├── qa.py                        # Automated QA (fixed/dual-pitch, symmetry, CJK 2:1, NF, HarfBuzz calt)
│   ├── render_specimen.py           # Renders specimen_overview.png, specimen_code.png, glyph_grid.png
│   ├── render_cn_nf_specimen.py     # Renders specimen_cn_nf.png (Chinese 2:1 + Kaiti + Nerd Font v3)
│   ├── render_zoom.py               # Large proof lines; --member beitie renders beitie_hidpi_curves_zoom.png
│   └── preview_styles.py            # Original 3-style aesthetic comparison generator
├── specimen/
│   ├── index.html                   # Interactive Grand Budapest browser playground (uses dist/woff2/)
│   ├── beitie.html                  # Budapest Mono Beitie specimen page (Latin from dist/woff2/, Chinese from dist/ttf/)
│   ├── fonts/                       # The first design's Regular, which beitie.html compares Beitie with
│   ├── previews/                    # Early aesthetic & proportion comparison sheets
│   └── renders/                     # Compiled-font visual review PNGs (overview, code, grid, cn_nf, hidpi; beitie_* for Beitie)
├── tests/                           # pytest: glyph rules of both members, kit, ligatures, QA checks, CLI, merger, outline regression
└── dist/
    ├── ttf/                         # Unified BudapestMonoPlaque-*.ttf (32,730 glyphs) and BudapestMonoBeitie-*.ttf (32,746)
    └── woff2/                       # Lightweight Latin webfonts for specimen/index.html and specimen/beitie.html
```

---

## 3. Environment Setup on a New Machine

### Python Dependencies (Python 3.10+)
```bash
pip install fonttools brotli pillow
pip install pytest uharfbuzz   # for the test suite (python3 -m pytest tests)
# Optional (only needed for scripts/preview_styles.py):
pip install pycairo
```
> Note: Pillow must have `raqm` / HarfBuzz support enabled (standard on Linux/macOS wheels) for `calt` ligature shaping in `qa.py` and specimen scripts. Check with:
> `python3 -c "from PIL import features; print(features.check('raqm'))"`
>
> **Windows:** Pillow's wheels enable raqm only when a fribidi DLL is on `PATH`. FontForge for Windows ships one: put `C:\Program Files\FontForgeBuilds\bin` on `PATH` before running `qa.py` or the specimen scripts (`qa.py` prints this hint when raqm is missing). Keep the Python packages in a repository-local `.venv` (git-ignored).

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

#### Donors of Budapest Mono Beitie
`src/budapest/merger.py` looks for each Beitie donor in its environment variable first, then in `donors/` (git-ignored; donor fonts are never committed), the Windows per-user and system font folders, `~/.local/share/fonts` and `~/Library/Fonts`. The build log prints the file name, version and SHA-256 of every donor it uses.

| File | Version | Environment variable |
|---|---|---|
| `SourceHanSerifSC-SemiBold.otf` | 2.003 | `BUDAPEST_SONG_REGULAR` |
| `SourceHanSerifSC-Bold.otf` | 2.003 | `BUDAPEST_SONG_BOLD` |
| `LXGWWenKai-Regular.ttf` | 1.530 | `BUDAPEST_KAI_REGULAR` |
| `LXGWWenKai-Medium.ttf` | 1.530 | `BUDAPEST_KAI_BOLD` |
| `JetBrainsMonoNerdFontMono-Regular.ttf` | Nerd Fonts 3.4.0 | `BUDAPEST_NF_REGULAR` |
| `JetBrainsMonoNerdFontMono-Bold.ttf` | Nerd Fonts 3.4.0 | `BUDAPEST_NF_BOLD` |

Downloads: `https://github.com/adobe-fonts/source-han-serif/raw/release/OTF/SimplifiedChinese/<file>` and `https://github.com/lxgw/LxgwWenKai/releases/download/v1.530/<file>`; the Nerd Font comes from the Nerd Fonts v3.4.0 release (`JetBrainsMono.zip`).

All nine environment variables: Beitie `BUDAPEST_SONG_REGULAR`, `BUDAPEST_SONG_BOLD`, `BUDAPEST_KAI_REGULAR`, `BUDAPEST_KAI_BOLD`; both members `BUDAPEST_NF_REGULAR`, `BUDAPEST_NF_BOLD`; Plaque `BUDAPEST_NOTO_MEDIUM`, `BUDAPEST_NOTO_BOLD`, `BUDAPEST_UKAI`.

A complete `python3 scripts/build.py` (`--member all`, the default) checks the donors of both members before writing anything and stops if one is missing; build a single member with `--member plaque` or `--member beitie`. UKai stays optional for the Plaque member: without it, its Italic takes the Chinese from Noto Sans CJK SC. A font that `fc-match` offers only as a fallback for a family it does not have never counts as a donor.

---

## 4. Development, Build & QA Workflow

### Fast Iteration Loop (Latin / Ligatures / Metrics — seconds)
When tuning glyph outlines, weights, kerning/sidebearings, or ligatures, iterate on one member with a Latin-only build written **outside the repository**:
```bash
python3 scripts/build.py --member beitie --lite --out-dir /tmp/bm      # or --member plaque
python3 scripts/qa.py --member beitie --ttf-dir /tmp/bm/ttf
python3 scripts/render_specimen.py --member beitie --ttf-dir /tmp/bm/ttf --out-dir /tmp/bm
python3 -m pytest tests
```
> `--lite` without `--out-dir` writes into `dist/` and replaces the complete all-in-one fonts there with Latin-only ones. If that happens, rebuild them complete before committing.

- **Run `python3 -m pytest tests` after every change.** `tests/test_original_unchanged.py` builds each member from the sources of its commit in `BASELINE_REFS` and from the working tree and requires every non-`name` table (all outlines, metrics, cmap, GSUB, OS/2, etc.) to match identically. After an intended change to a member, commit it, then name that commit in `BASELINE_REFS` in a second commit; the test fails in between.
- Pen-style switches (`PenStyle` in `drawing.py`) and stroke groups (`GlyphCanvas.strokes`) are read by glyph modules both members share. After touching either, render and look at the specimens of **both** members.

### Full Unified Production Build (Latin + 2:1 CJK + Nerd Font v3)
Without `--member` each command builds that style of both members; add `--member plaque` or `--member beitie` for one. A single process takes a few minutes per member; run all 4 styles in parallel (~60–75 seconds on multi-core CPUs):
```bash
python3 scripts/build.py --styles Regular &
python3 scripts/build.py --styles Bold &
python3 scripts/build.py --styles Italic &
python3 scripts/build.py --styles BoldItalic &
wait

python3 scripts/qa.py                                  # all 8 fonts; --member to narrow
python3 -m pytest tests
python3 scripts/render_specimen.py --member beitie     # Beitie sheets: specimen/renders/beitie_*.png
python3 scripts/render_cn_nf_specimen.py --member beitie
python3 scripts/render_zoom.py --member beitie
python3 scripts/render_zoom.py --member plaque --out specimen/renders/hidpi_curves_zoom.png
```
The render scripts default to Plaque. The tracked sheets of both members can come out with different bytes on another machine, so re-render and commit a member's sheets only when that member changed.

**Reproducible builds.** A complete build of unchanged sources reproduces the committed TTF byte for byte, except the timestamps and checksum in `head`. Checked on 2026-12-11 for Beitie Bold with Python 3.14, fontTools 4.61.1 and no `uharfbuzz` in the build environment. When `uharfbuzz` is installed, fontTools packs `GSUB` in a different order (same content), so build releases without it. Rebuild only the styles whose sources changed, and when in doubt rebuild an unchanged style and compare it with the committed file. Donor glyphs with more than one contour carry `OVERLAP_SIMPLE`, like the native ones (`_copy_glyph_to_tt` in `merger.py`): FreeType oversamples flagged glyphs, so a build that drops the flag changes the pixels of about 30,000 Chinese and icon glyphs.

### Local Terminal Installation (Linux)
```bash
mkdir -p ~/.local/share/fonts/budapest-mono
cp dist/ttf/*.ttf ~/.local/share/fonts/budapest-mono/
fc-cache -fv
# Restart your terminal emulator to reload the updated TTFs
```
A running terminal keeps the installed font files mapped. To update them, copy each file to a temporary name in the same folder and `mv` it over the old one. Do not overwrite the files in place.

---

## 5. Checklist for Future AI Agents Modifying This Font

1. **Always run `python3 scripts/qa.py` and `python3 -m pytest tests` after any change.** `qa.py` audits both members (all 8 fonts; `--member` and `--ttf-dir` narrow it) and enforces:
   - `post.isFixedPitch == 1` & `OS/2.panose.bProportion == 9`
   - Strict advance widths of one cell, or two for fullwidth CJK: `1200` / `2400` in both members
   - Symmetric sidebearings & zero cell-edge collisions across all 62 upright alphanumerics
   - Balanced `a` vs `g` visual width
   - Live HarfBuzz `calt` ligature substitution & width preservation, and runs longer than a ligature (`---`, `====`) drawn as typed
   - Nerd Font BMP + Plane-15 (`U+F02A2`) coverage & CJK `2:1` shaping ratio
   - No polyline facets (curves flattened into runs of short straight segments), both members
   - Upright: every printable ASCII glyph inside its cell, both members
   - Han ideographs inside their double cell and the line, both members
   - Italic styles: the worst overhang of slanted capitals and figures is printed, never failed
2. **Always visually inspect rendered PNGs after outline edits:**
   - Check `specimen/renders/glyph_grid.png` (individual shapes & alignment)
   - Check `specimen/renders/specimen_code.png` (13–30px real coding legibility & seamless box drawing)
   - Check `specimen/renders/specimen_cn_nf.png` (Chinese 2:1 grid, Kaiti italic, Nerd Font icons)
   - If modifying `drawing.py` or curved glyphs, render a 280px zoom test (`specimen/renders/hidpi_curves_zoom.png`) to confirm zero facets, bowties, or seam cracks.
   - For Beitie the same sheets carry a `beitie_` prefix: `beitie_glyph_grid.png`, `beitie_specimen_overview.png`, `beitie_specimen_code.png`, `beitie_specimen_cn_nf.png`, and `beitie_hidpi_curves_zoom.png` (`scripts/render_zoom.py --member beitie`). Compare them with `specimen/beitie.html`: the signature forms must all still be there.
3. **Never overwrite native Budapest Mono Powerline/Box-Drawing glyphs during merging** — `inject_nerd_font` skips codepoints already present in `cmap` so native full-cell `[-480, 1760]` Powerline triangles and pills stay gap-free.
4. **Bump `__version__` in `src/budapest/__init__.py`** when cutting a new release. Both members share it.
5. **Never commit donor fonts.** They live in `donors/` (git-ignored) or wherever the environment variables point.
