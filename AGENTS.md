# AGENTS.md — Budapest Mono Design & Engineering Guide

This repository contains the design and build system for **Budapest Mono**, a coding and terminal typeface inspired by *The Grand Budapest Hotel*. It is designed to provide a clear, fatigue-free reading experience across both HiDPI/4K displays and standard monitors while carrying a refined early-20th-century Central European aesthetic.

---

## 1. Design Vision & Finalized Aesthetic Decisions

All design decisions below were iteratively reviewed and confirmed with the author (including real-terminal testing), except where a section says otherwise:

### Single Unified Family, Two Members (`Budapest Mono Plaque` + `Budapest Mono Beitie`)
- The family has **two members**, each with four styles (Regular, Bold, Italic, Bold Italic), and every style of each member ships all-in-one (Latin + 2:1 CJK + Nerd Font icons):
  - **`Budapest Mono Plaque`** (铭牌): cut with a turning round bit, like the number plate on a hotel door, with a handwriting italic that loops; `dist/ttf/BudapestMonoPlaque-*.ttf`.
  - **`Budapest Mono Beitie`** (碑帖): cut with a chisel, like an inscription in stone, with an italic written with a broad pen; `dist/ttf/BudapestMonoBeitie-*.ttf`.
  - Both members share this repository, the build, QA, the docs and one `__version__`.
  - **Both cells are 600 / 1000 em wide** and the line height is the same, so switching members moves no text. The cell is still a value of the style: never write 600 (or 1200 compiled) into code, read `StyleConfig.advance`. Plaque was 660 wide for one evening (commit `274b5a8`), and everything shared can handle cells of different widths since.
- Do **not** split Chinese or Nerd Font support into separate font families. This rule is about CJK and icons, and it holds for both members.
- **The two members must keep different font names.** Editors and terminals pick a font only by name + weight + slant, and the two members have exactly the same weights and slants. If they shared name ID 1, or if a typographic family (name ID 16) grouped all eight fonts, matchers such as fontconfig could not tell them apart, and a terminal set to `Budapest Mono Plaque` could get Beitie. So name ID 1 is `Budapest Mono Plaque` vs `Budapest Mono Beitie` (PostScript `BudapestMonoPlaque-*` vs `BudapestMonoBeitie-*`), and neither sets a shared name ID 16. "One family" lives in the name prefix, the repository, the build, the docs and the version, the way Monaspace Neon and Argon are one family.
- **`Budapest Mono Plaque`** (`dist/ttf/BudapestMonoPlaque-{Regular,Bold,Italic,BoldItalic}.ttf`) ships all-in-one with **32,730 glyphs per style**:
  1. **Original Latin & Coding Symbols** (ASCII + Hungarian/Central European Latin + Math/Typographic + Box Drawing + Block Elements + Powerline + 35+ OpenType `calt` programming ligatures).
  2. **Built-in 2:1 Chinese (CJK)** (`21,891` glyphs: Unified Ideographs + fullwidth Simplified Chinese punctuation + Kana):
     - `Regular` → **Noto Sans CJK SC Medium** (matches the optical gray of the Latin, `v_stem = 92`)
     - `Bold` → **Noto Sans CJK SC Bold**
     - `Italic` → **AR PL UKai CN (`文鼎楷体`)** with a subtle `-5°` calligraphic lean, echoing the handwriting of the English italic (falls back to Noto Sans CJK SC for rare characters outside UKai)
     - `Bold Italic` → **Noto Sans CJK SC Bold** with `-8°` lean
     - Scaled 2.04 (Noto) and 2.10 (UKai) and centred in the 2400 cell, as in the first design. UKai sits low in its em: from a scale of 2.14 on, characters leave the line.
  3. **Built-in Nerd Font v3 Icons** (`10,381` icons: Devicons, Seti-UI, Font Awesome + Ext, Codicons, Octicons, Pomicons, Weather, Font Logos, Powerline Extra, IEC Power, and Material Design Icons in supplementary Plane 15 `U+F0001–F1AF0` via `cmap` Format 12). They grow with the cell (`s.advance / 600`), so icons that join their neighbours, such as progress bars, still reach both edges.
- `dist/woff2/BudapestMonoPlaque-*.woff2` remains a lightweight Latin-only webfont (~18–20 KB) for the browser playground (`specimen/index.html`).
- **`Budapest Mono Beitie`** ships the same way with **32,746 glyphs per style**. The 16 extra glyphs are CJK `U+9FF0–9FFF`, which Source Han Serif has and Noto Sans CJK does not. Its Latin-only webfonts `dist/woff2/BudapestMonoBeitie-*.woff2` (~15–16 KB) serve `specimen/beitie.html`, which loads Chinese from the TTFs through `unicode-range`.

### Two Tools, Two Characters
Both members were redrawn on 2026-12-28, because the author wants each to have a character of its own. They chose from mock-ups of their terminal at 13 pt: the proposals for Beitie and for the upright of Plaque, and for the italic of Plaque a handwriting with loops instead of the plainer one that was proposed. **They have seen the new letters only in those mock-ups so far.**

| | Plaque | Beitie |
|---|---|---|
| Tool | a round bit that turns | a chisel; in the italic a broad pen |
| Strokes | almost even: level ones have 86–91% of the upright ones | thick and thin: 65–80% |
| Ends | half circles | wedges, beaks and flat slanting cuts |
| Rounds | lean towards a square | lean to the left, thin at eleven and five o'clock |
| Dots | round | lozenges |
| `g` and `0` | one-story; an upright bar | two-story; a lozenge |
| Italic lowercase | one even stroke, loops on `b h k l` | thin up and heavy down, flags and points, no loops |
| Chinese | Noto Sans, UKai | Source Han Serif, LXGW WenKai |

**Keep them apart.** Before you change a letter of one member, look at the same letter of the other. Arrows, math and box drawing come from shared modules and differ only in weight, dots and stroke ends.

Values below are design units (1000 UPM); pairs such as 60 / 50 are Regular / Bold.

### Plaque (铭牌): a Turning Round Bit
Glyphs live in `src/budapest/plaque/`.

- **The idea:** letters as a machine cuts them into the number plate of a hotel room. One bit draws every stroke, so there are no serifs, level and upright strokes are almost equally thick, strokes end in half circles, rounds lean towards a square, and arms run out level.
- **Weights** (`PLAQUE_STYLES` in `metrics.py`):

  | Style | `v_stem` | `h_stem` |
  |---|---|---|
  | Regular | 92 | 84 |
  | Bold | 130 | 112 |
  | Italic | 89 | 81 |
  | Bold Italic | 126 | 108 |

- **Heights:** capitals and figures 692, x-height 538, ascenders 770, descenders −205, overshoot 10.
- **Coding-safe contrast:** level strokes keep at least 75% of the upright ones (`tests/test_members.py`). In letters and figures they also stay at 1.75 px or more at 24.58 px per em, the author's 4K terminal; now they are 1.89 px or more. `tests/test_letters.py` measures that on renderings of both members.
- **Rounds:** squareness 1.30 (`SQUARE` in `plaque/kit.py`; 1.0 is an ellipse), 1.24 in the cursive.
- **Edges:** stems stand 60 / 50 from the edge of the cell and rounds 46 / 38, those of the capitals 54 / 44 and 44 / 36. Capitals are 1.04 (upright strokes) and 1.03 (level ones) times as heavy as the lowercase.
- **Stroke ends are rounded last.** The recipes cut every stroke flat. `soften` in `plaque/bit.py` then gives each free end a half circle as wide as the stroke, and each outer corner an arc of the bit's radius, `v_stem / 2`. Inner corners stay sharp, and so does a corner that another stroke covers. Two things follow:
  - a stroke that runs into another one must end inside it, or its round end shows (the slash of `ss01` did that);
  - a shape smaller than the bit comes out as a dot. The lozenge of `ss02` is therefore rounded with a finer bit of 20 units first.
- **Dots are round:** 62 / 78 is the radius on `i j`; `GlyphCanvas.dot_oval` draws the others 0.94 r × 1.04 r.
- **Signature forms. Never "normalize" them:**
  - `g` is one-story by default, two-story as `ss03` (upright only); `y` is a `u` with the tail of the `g`; `a` stays two-story;
  - `i j l` have an arm to the left at the head, `i l t` turn on the line and run out to the right. These arms fill the cell of a narrow letter in place of serifs;
  - `0` has an upright bar; `ss01` / `zero` give the slashed zero, `ss02` the lozenge zero;
  - `R K k` have straight legs, `Q` a stub of a tail that crosses the bowl;
  - `*` is one six-armed star.
- **Two earlier designs.** *The first design*, a semi-serif with narrower letters, gave way on 2026-12-28 to *the calling card* (commits `274b5a8` to `27bb0c7`): flat-cut strokes with a needle-fine spur at every corner. The author picked it from three proposals (brass plaque 600, calling card 660, signboard 720). At 660 it proved too wide in their own terminals, and mock-ups of kitty and Ghostty at 13 pt settled it at 600 the same day.
- **Show mock-ups before changing the cell, the weights or the look.** Draw them with the real cells: a terminal rounds the cell to whole pixels. At 13 pt on the author's Mac (26 px per em) 600 is 16 px in kitty and Ghostty; 660 is 18 px in kitty, which rounds up, and 17 px in Ghostty, which rounds to the nearest.

### Plaque Italic: Handwriting with Loops
- The lowercase is written (`Quill` in `plaque/italic.py`): `b h k l` loop over at the top, `a` and `g` are one-story, `f g j y` sweep to the left below the line, and strokes enter from the left and leave with an upward flick. It goes with the slanted upright capitals and figures and with `AR PL UKai` Chinese calligraphy.
- **Keep the loops.** The author chose them over plain ascenders. A loop leaves its stem at y = 486, turns over at 794 and comes down as the stem. If it closes at text size, open it wider; do not drop it. `tests/test_plaque_glyphs.py` looks for the white inside.
- **One bit draws the italic too,** so an upstroke is almost as thick as a stem (0.94 / 0.82 of `v_stem`). It is thinner only where room is short: in the Italic 57 units in the arches of `m` (1.40 px in the author's terminal), 68 in the loops (1.67 px) and 71 in `w` (1.75 px).
- Where a stroke starts or runs out, `Quill._cut` cuts it square to its direction, so that the bit leaves a clean half circle. Cut level or upright, such ends turned into knobs.
- **Both italics share one skeleton,** `glyphs/cursive.py`: `build_lowercase` says what the letters are made of, and a *hand* (`Quill` here, `Reed` in `beitie/italic.py`) decides how a stem starts, turns and ends. Everything is drawn upright and sheared by −11° at the end. That takes about a tenth off an upstroke, which the hands add beforehand.

### Beitie (碑帖): a Chisel, and a Broad Pen
Carved upright, written italic: the upright is cut like an inscription, the italic is written with a pen, and the Chinese pairs the same way (Song with the upright, Kaiti with the italic). `specimen/beitie.html` shows the look. The design spec of the first version, `docs/superpowers/specs/2026-12-10-beitie-mono-design.md`, still explains the idea; its shapes and numbers are out of date since the redraw. Glyphs live in `src/budapest/beitie/`.

- **Weights** (`BEITIE_STYLES` in `metrics.py`):

  | Style | `v_stem` | `h_stem` | `thin_stem` (upstrokes of the italic) |
  |---|---|---|---|
  | Regular | 100 | 76 | 58 (not used) |
  | Bold | 138 | 90 | 76 (not used) |
  | Italic | 92 | 74 | 57 |
  | Bold Italic | 126 | 84 | 74 |

- **Heights:** capitals and figures 700, x-height 538, ascenders 800, descenders −212, overshoot 12.
- **Thin strokes are sized for the terminal (2026-12-11).** The Regular and Italic `h_stem` were 62 and 60. The author then reported that English text looked frayed (毛躁) in the terminal. The cause, measured:
  - Ghostty at 10 pt on the author's screen (3840×2160, scale 1.5, text scaling 1.23) renders at 24.58 px per em, with grayscale antialiasing and light hinting (FreeType fits vertically only and does not round stroke widths).
  - A 62-unit stroke is then 1.5 px: one solid row of pixels and one half-lit row, the worst case. Ghostty's default text blending behaves like blending in gamma space, so on a dark theme the half-lit row gives about 29% of the light. Thin strokes looked dim and uneven next to the stems (never the problem).
  - Ruled out by measurement: hinting, overlapping contours, the wedge serifs and the joins.
  - The fix, kept in the redraw: `h_stem` 76 and 74, so level bars (0.98 × `h_stem`) are 1.83 px there (Italic 1.78). Rising diagonals are 0.76 × `v_stem`, 1.87 px (Bold 0.66, 2.24 px).
  - `tests/test_letters.py` keeps the level strokes of every style at 1.75 px or more at 24.58 px per em. Do not thin them again.
- **Wedges and edges** (`Chisel` in `beitie/kit.py`): stems stand 86 / 72 from the edge of the cell, and their wedges reach 52 / 40 further out; rounds 50 / 40. A wedge is 74 / 84 high at the stem and 27 / 32 thick at its tip; on the long arms of narrow letters the tip is 1.25 times as thick. The head of a stem is cut at a slope of 0.17 and runs out into a flag that reaches 54 / 42. Capitals: stems 82 / 68, rounds 44 / 36, strokes 1.04 (upright) and 1.02 (level) times as heavy.
- **Rounds lean to the left:** their inside is turned by 30 / 24 across and 26 / 22 up, so they are thin at eleven and five o'clock, the way a brush or a broad pen held at an angle writes them.
- **Hard shoulders:** where a level stroke turns down (`n h m r a`), the outside leans towards a square (squareness 1.20) and the inside is round. A curve leaves its stem at 0.84 × `h_stem`.
- **Dots are lozenges:** half-diagonals 66 × 74 / 80 × 88 on `i j`. Under the `CARVED` pen style `GlyphCanvas.dot_oval` draws every other dot of radius r as a lozenge 1.16 r × 1.30 r.
- **Signature forms. Never "normalize" them:**
  - `l` has a flag at the head and a tail to the right; `i` stands on a foot with a wedge on each side; `1` has a nose and such a foot; `I` has wedges at top and bottom.
  - `t` has a slanting cut on top; `y` has a straight tail that ends on a flat foot.
  - `g` is a two-story spectacle `g` with a wedge for an ear (`ss03`: one-story); `a` stays two-story.
  - `0` has a lozenge core; `ss01` / `zero` give the slashed zero and `ss02` the round-dot zero. In Plaque the default is a bar and `ss02` the lozenge; the UI names of `ss02` and `ss03` follow the member (`features.py`).
  - `3` is flat-topped; the arms of `E F L T Z 2 5 7` carry beaks; `4` stands on a foot.
  - The tail of `Q` and the legs of `K R k` swell and run out to the right in a thin tip, like the last stroke of a character (捺).
  - `ß` is a long s whose two bowls meet the stem at its waist.
  - Punctuation is cut, in the italic too: flat stroke ends, sharp mitred `< > ^`, a six-cut `*`, wedge quotes, a one-cut grave. Ligature arrows have sharp mitred heads and flat-cut shafts.
- **Italic lowercase** (`Reed` in `beitie/italic.py`): a chancery hand. A stem starts with a slanting flag and leaves in a point; an arch leaves its stem low and thin and turns down hard; free ends are slanting cuts. Nothing loops: loops belong to Plaque.
- **Chinese pairing** (`inject_cjk_beitie` in `merger.py`): Regular takes Source Han Serif SC SemiBold and Bold takes Source Han Serif SC Bold, scaled 2.04, centred in the 2400 cell, `dy = 640 − 382 × 2.04` (the Noto placement of the first design). Italic takes LXGW WenKai Regular and Bold Italic takes LXGW WenKai Medium, scaled 2.06, leaning 5°, glyph centre at y = 628. The four code points WenKai lacks (`U+302E U+302F U+3031 U+3032`) fall back to upright Source Han Serif. No Han ideograph may leave its 2400 × [−480, 1760] box.
- **Box-drawing bleed:** every point on a cell edge (x = 0 or 600, y = descender or ascender) of `U+2500–259F` moves 20 units outwards (`bleed_box` in `beitie/extras.py`) so neighbouring cells overlap without hairline gaps. Diagonals `U+2571–2573` and shades `U+2591–2593` are left alone. Beitie only.
- **Deliberate. Do not "fix":**
  - contrast: level strokes have 76% of the upright ones in the Regular, 80% in the Italic, and 65% and 67% in the Bold styles, below Plaque's 75% floor;
  - wedge tips of 27 / 32 units, far thinner than any stroke;
  - lozenge dots instead of round ones;
  - body widths: rounds are 496–505 (Bold 516–520) wide, serifed letters up to 540 (548), and narrow letters fill the cell with wedges and tails.
  The price: at 100% scaling and 12–13 px the level strokes are still under a pixel (0.97 px at 13 px) and the wedge tips are far thinner, so they turn grey. Beitie targets screens at 150% scaling or more.
- **Still binding for Beitie:** fixed pitch; the sidebearing rule (upright alphanumerics `LSB, RSB >= 30`, Bold `>= 24`, `|LSB - RSB| <= 36`), met by reshaping or moving glyphs, never by loosening thresholds; no fake mid-word spaces: `i l t f r I 1`, wedges and tails included, stay at least 380 wide, `j` at least 340; printable ASCII of the upright inside `[0, 1200]`; no polyline facets.

### Rules for Both Members
- **Italic capitals and figures** are the upright ones slanted, so they overhang the cell: at worst 28 left and 48 right in Beitie Italic, 32 and 52 in its Bold Italic (Plaque 6 and 25, 12 and 32). The author decided this needs no limit; `qa.py` prints the worst values and never fails on them.
- **Stroke machinery.**
  - Letters are drawn with `edges.py`: a stroke is given by its two edges, and `Cutter` (Plaque), `Chisel` (Beitie) and the two hands add the strokes and numbers of their member. `clipping.py` cuts outlines exactly, so curves stay cubic.
  - Symbols, accents, ligatures and box drawing (`glyphs/`) are drawn with the primitives of `drawing.py`. A member changes those only through its pen style: `CARVED` for Beitie (lozenge dots, butt caps, mitred joins), `ENGRAVED` for Plaque (butt caps, mitred joins; `soften` rounds them afterwards).
  - Both members draw the marks that need a shape of their own in their `punctuation.py` and `extras.py`.
  - A change to shared code that moves one point of either member fails `tests/test_original_unchanged.py`.
- Both members store hmtx `lsb = xMin` of the compiled outline for every glyph, keeping `head.flags = 0x0003` (bit 1 set).

### Strict Monospace & Optical Rhythm Rules (Hard-Won Lessons!)
- **Design space vs Compiled UPM:**
  - All glyph builders author in clean **1000 UPM** coordinates (`advance = 600`, `ascender = 880`, `descender = -240`; `x_height = 538`; `cap_height` 692 in Plaque and 700 in Beitie).
  - `builder.py` compiles at **`UPM_SCALE = 2` → `2000 UPM`** (`1200` halfwidth and `2400` fullwidth CJK, `ascender = 1760`, `descender = -480`) for 2× finer HiDPI TrueType curve resolution with exact zero-drift integer scaling.
  - The modules both members share (`glyphs/`) were drawn for a 600 cell and stretch their wide symbols by `k = s.advance / 600`. New symbols there must do the same.
- **Harmonized width envelope (critical for smooth terminal reading!):**
  - In Plaque `a e g n o` are 480–508 wide (Bold 500–524), `m` and `w` 503–512 (513–528); narrow letters (`i, l, t, f, r, I, 1`) are widened with level arms to 385–417 (399–424) and centred, so there are **no fake mid-word spaces**; they may not fall below 380. `j` is 313 (336), as its hook and flag both point left. *(Beitie has its own widths, see its rules. The sidebearing rule below applies to both members.)*
  - **The italics too:** `i l t` are at least 298 wide there and leave at most 180 empty on either side (`tests/test_letters.py`). In the first draft Beitie's `l` was 248 wide and stood on the left, and "alikes" read as "al ikes". Lengthen the stroke that comes in and the tail (`reach` in `glyphs/cursive.py`), and mind where the stem stands (`L_LEFT`).
  - **No overhangs / asymmetric shifts:** Every upright alphanumeric MUST have `LSB >= 30`, `RSB >= 30` (Bold `>= 24`), and `|LSB - RSB| <= 36` (enforced automatically by `scripts/qa.py`).
  - **Balanced `a` vs `g`:** `g` width must stay within `0.85–1.20×` of `a` width (Plaque: `a = 982, g = 986` in 2000 UPM).
- **HiDPI Curve Quality Rules:**
  - **A stem and the curve it turns into are ONE outline.** Two outlines that only just meet come apart on screen: the fonts carry no bytecode, so FreeType's auto-hinter (Ghostty, Pillow) moves every edge by itself. The first Bold `n` and `h` of the calling card had an arch and a stem overlapping by 1 unit and showed a light line across the shoulder at 56 px. Where a stroke does grow out of a stem, start it well inside (`root` in `edges.py`: 44 units). `tests/test_letters.py` renders the letters at risk and looks for such lines. The `5` had the same fault as a small tooth, seen only from about 200 px up: enlarge a glyph after redrawing it.
  - **After changing a width, compare every curve with the one before.** A curve whose ends move closer while its directions stay bends back or turns in a single spot. From 660 to 600 the entry of the italic `x` got a wave, the counters of the bold italic `a b d g p q` ran to a point, and the last stroke of `w` stuck out of its foot. Give the turn more room or a steeper direction.
  - **Letters are drawn from their two edges** (`edges.py`), each a chain of single cubics between nodes (x, y, direction): nothing is offset, sampled or fitted. `inner_square` bends the inner edge of a turn so that the stroke keeps its thickness half way round. The next two rules are about the strokes of `drawing.py`, which draw the symbols.
  - Elliptical arcs (`stroke_arc`, `ring`) use **exact analytical inner/outer cubic arcs** (zero facets).
  - General stroked curves (`stroke_cubic_chain`) run **inner-bend bowtie/self-intersection removal** followed by **Philip Schneider least-squares cubic Bézier fitting** (`samples_per_seg = 32`, `fit_tol = 0.45`), keeping floating-point precision all the way into `Cu2QuPen(RoundingPen(TTGlyphPen), max_err=0.45)`.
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
├── docs/superpowers/                # Design spec and implementation plan of the first Beitie
├── donors/                          # Donor fonts for complete builds (git-ignored: never commit donor fonts)
├── src/budapest/
│   ├── __init__.py                  # Version string (__version__)
│   ├── metrics.py                   # StyleConfig, PLAQUE_STYLES (STYLES), BEITIE_STYLES and MEMBERS: cell, heights, weights
│   ├── edges.py                     # Strokes drawn from their two edges: what the letters of both members are made of
│   ├── clipping.py                  # Exact cuts through outlines, and where an outline crosses a level
│   ├── drawing.py                   # GlyphCanvas, analytical arcs, bowtie cleanup, Schneider cubic fitter, PenStyle
│   ├── features.py                  # OpenType FEA generator (35+ calt ligatures, ss01-ss03, zero)
│   ├── builder.py                   # Core 2000-UPM TrueType & WOFF2 compiler (Cu2Qu, gasp, OS/2, GSUB)
│   ├── merger.py                    # Portable Nerd Font v3 & 2:1 CJK merger (Noto Sans + UKai; Source Han Serif + WenKai), donor lookup
│   ├── plaque/                      # Budapest Mono Plaque: a turning round bit, handwriting italic with loops
│   │   ├── kit.py                   # Cutter: the numbers of each style, arms, rounds, arches, bowls
│   │   ├── bit.py                   # soften: rounds stroke ends and outer corners of every glyph, last of all
│   │   ├── lowercase.py             # Upright a-z, dotless i, two-story g.ss03
│   │   ├── uppercase.py             # Upright A-Z
│   │   ├── digits.py                # 0-9, zero.ss01 (slashed), zero.ss02 (lozenge)
│   │   ├── punctuation.py           # ASCII punctuation that differs from the shared one
│   │   ├── italic.py                # Quill: the hand of the looped cursive; slanted capitals and figures
│   │   ├── extras.py                # Marks of the accented letters, sharp s, pi
│   │   └── assemble.py              # Puts together every glyph of one Plaque style
│   ├── beitie/                      # Budapest Mono Beitie: a chisel, italic of a broad pen
│   │   ├── kit.py                   # Chisel: the numbers of each style, wedges, flags, leaning rounds, shoulders, beaks
│   │   ├── lowercase.py             # Upright a-z, dotless i, one-story g.ss03
│   │   ├── uppercase.py             # Upright A-Z
│   │   ├── digits.py                # 0-9, zero.ss01 (slashed), zero.ss02 (round dot)
│   │   ├── punctuation.py           # ASCII punctuation that differs from the shared one
│   │   ├── italic.py                # Reed: the hand of the chancery italic; slanted capitals and figures
│   │   ├── extras.py                # Sharp s, pi, box-drawing bleed
│   │   └── assemble.py              # Puts together every glyph of one Beitie style
│   └── glyphs/                      # Shared by both members
│       ├── cursive.py               # Skeleton of both italics: build_lowercase, Hand, the slant
│       ├── punctuation.py           # ASCII punctuation, brackets, quotes, operators, .notdef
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
├── tests/                           # pytest: rules of the letters of both members, stroke tools, ligatures, QA checks, CLI, merger, outline regression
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
- `edges.py`, `glyphs/`, the pen styles (`PenStyle` in `drawing.py`) and stroke groups (`GlyphCanvas.strokes`) serve both members. After touching any of them, render and look at the specimens of **both**.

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
   - If modifying `edges.py`, `drawing.py` or curved glyphs, render a 280px zoom test (`specimen/renders/hidpi_curves_zoom.png`) to confirm zero facets, bowties, or seam cracks.
   - For Beitie the same sheets carry a `beitie_` prefix: `beitie_glyph_grid.png`, `beitie_specimen_overview.png`, `beitie_specimen_code.png`, `beitie_specimen_cn_nf.png`, and `beitie_hidpi_curves_zoom.png` (`scripts/render_zoom.py --member beitie`). Compare them with `specimen/beitie.html`: the signature forms must all still be there.
3. **Never overwrite native Budapest Mono Powerline/Box-Drawing glyphs during merging** — `inject_nerd_font` skips codepoints already present in `cmap` so native full-cell `[-480, 1760]` Powerline triangles and pills stay gap-free.
4. **Bump `__version__` in `src/budapest/__init__.py`** when cutting a new release. Both members share it.
5. **Never commit donor fonts.** They live in `donors/` (git-ignored) or wherever the environment variables point.
