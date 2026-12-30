# AGENTS.md — Grand Mono Design & Engineering Guide

This repository contains the design and build system for **Grand Mono**, a family of coding and terminal typefaces inspired by *The Grand Budapest Hotel*. It is designed to provide a clear, fatigue-free reading experience across both HiDPI/4K displays and standard monitors while carrying a refined early-20th-century Central European aesthetic.

---

## 1. Design Vision & Finalized Aesthetic Decisions

All design decisions below were iteratively reviewed and confirmed with the author (including real-terminal testing), except where a section says otherwise:

### Single Unified Family, Four Members (`Grand Mono Budapest`, `Prague`, `London`, `Paris`)
- The family has **four members**, each with four styles (Regular, Bold, Italic, Bold Italic), and every style of each member ships all-in-one (Latin + 2:1 CJK + Nerd Font icons):
  - **`Grand Mono Budapest`** (布达佩斯): cut with a turning round bit, like the number plate on a hotel door, with a handwriting italic that loops; `dist/ttf/GrandMonoBudapest-*.ttf`.
  - **`Grand Mono Prague`** (布拉格): cut with a chisel, like an inscription in stone, with an italic written with a broad pen; `dist/ttf/GrandMonoPrague-*.ttf`.
  - **`Grand Mono London`** (伦敦): Oxford Gothic upright and Tudor Bastarda italic — Westminster pointed lancet arches, broken-arch shoulders, 38° diamond broad-nib cuts, and a pointed-almond gothic cursive italic without loops; `dist/ttf/GrandMonoLondon-*.ttf`.
  - **`Grand Mono Paris`** (巴黎): 1900 Art Nouveau / Belle Époque upright and Copperplate italic — corset-waisted stems flaring into concave floral serifs, Paris Métro arched canopies, Eiffel-tower `A`, high-waisted blossom ovals and pearls, paired with a double-loop copperplate italic; `dist/ttf/GrandMonoParis-*.ttf`.
  - All members share this repository, the build, QA, the docs and one `__version__`.
  - **Every cell is 600 / 1000 em wide** and the line height is the same, so switching members moves no text. The cell is still a value of the style: never write 600 (or 1200 compiled) into code, read `StyleConfig.advance`. Budapest was 660 wide for one evening (commit `274b5a8`), and everything shared can handle cells of different widths since.
- Do **not** split Chinese or Nerd Font support into separate font families. This rule is about CJK and icons, and it holds for every member.
- **Each member is named after the city its style brings to mind** (the author's idea, 2026-12-28). London and Paris joined on 2026-12-29; a fifth one would be `Grand Mono` + city. Until 2026-12-28 the family was Budapest Mono, with the members Plaque (铭牌, now Budapest) and Beitie (碑帖, now Prague). Earlier commits, `docs/superpowers/` and `specimen/previews/` use the old names.
- **One family, four font names.** Editors and terminals pick a font only by name + weight + slant, and all members have the same weights, upright and italic. So each has a name ID 1 of its own, such as `Grand Mono Budapest` and `Grand Mono Prague` (PostScript `GrandMonoBudapest-*` and `GrandMonoPrague-*`). "One family" lives in the name prefix, the repository, the build, the docs and the version, the way Monaspace Neon and Argon are one family.
- **Do not group them with a typographic family** (name ID 16 `Grand Mono`), not even with WWS names (ID 21 and 22) beside it. Tried on 2026-12-28: macOS 27 and fontconfig then still find each member by its own name, but kitty 0.42.1 on macOS knows only the family `Grand Mono`. There `family="Grand Mono Prague"` falls back to Menlo, and `font_family Grand Mono Prague` takes its Bold and Italic from Budapest.
- **`Grand Mono Budapest`** (`dist/ttf/GrandMonoBudapest-{Regular,Bold,Italic,BoldItalic}.ttf`) ships all-in-one with **32,730 glyphs per style**:
  1. **Original Latin & Coding Symbols** (ASCII + Hungarian/Central European Latin + Math/Typographic + Box Drawing + Block Elements + Powerline + 35+ OpenType `calt` programming ligatures).
  2. **Built-in 2:1 Chinese (CJK)** (`21,891` glyphs: Unified Ideographs + fullwidth Simplified Chinese punctuation + Kana):
     - `Regular` → **Noto Sans CJK SC Medium** (matches the optical gray of the Latin, `v_stem = 92`)
     - `Bold` → **Noto Sans CJK SC Bold**
     - `Italic` → **AR PL UKai CN (`文鼎楷体`)** with a subtle `-5°` calligraphic lean, echoing the handwriting of the English italic (falls back to Noto Sans CJK SC for rare characters outside UKai)
     - `Bold Italic` → **Noto Sans CJK SC Bold** with `-8°` lean
     - Scaled 2.04 (Noto) and 2.10 (UKai) and centred in the 2400 cell, as in the first design. UKai sits low in its em: from a scale of 2.14 on, characters leave the line.
  3. **Built-in Nerd Font v3 Icons** (`10,381` icons: Devicons, Seti-UI, Font Awesome + Ext, Codicons, Octicons, Pomicons, Weather, Font Logos, Powerline Extra, IEC Power, and Material Design Icons in supplementary Plane 15 `U+F0001–F1AF0` via `cmap` Format 12). They grow with the cell (`s.advance / 600`), so icons that join their neighbours, such as progress bars, still reach both edges.
- `dist/woff2/GrandMonoBudapest-*.woff2` remains a lightweight Latin-only webfont (~18–20 KB) for the browser playground (`specimen/index.html`).
- **`Grand Mono Prague`** ships the same way with **32,746 glyphs per style**. The 16 extra glyphs are CJK `U+9FF0–9FFF`, which Source Han Serif has and Noto Sans CJK does not. Its Latin-only webfonts `dist/woff2/GrandMonoPrague-*.woff2` (~15–16 KB) serve `specimen/prague.html`, which loads Chinese from the TTFs through `unicode-range`.
- **`Grand Mono London`** and **`Grand Mono Paris`** ship the way Prague does: **32,746 glyphs per style** from the same donors, plus Latin-only webfonts (~13–19 KB). They have no specimen page of their own.

### Four Tools, Four Characters
Every member is to have a character of its own: that is the author's wish.
- **Budapest and Prague** were redrawn for it on 2026-12-28. The author chose from mock-ups of their terminal at 13 pt: the proposals for Prague and for the upright of Budapest, and for the italic of Budapest a handwriting with loops instead of the plainer one that was proposed.
- **London and Paris** followed on 2026-12-29 from two keywords of the author, 英伦绅士 (a British gentleman) and 法式贵妇 (a French lady). The author freed them from the rules of the older two: 「新的字体可以完全不 follow 现在的规则，你可以尽情设计，只要符合关键词就行。」 After comparing mock-ups at 13 pt, the author found the first bracketed-slab London too close to Paris and Prague, and chose **Oxford Gothic upright + Tudor Bastarda italic** for London and **1900 Art Nouveau / Belle Époque upright + Copperplate italic** for Paris on the same 600-unit cell so all four cities stand apart at a glance. The same day the author had both refined for sharp screens and easier reading: 「不要改变现在的字形和设计」. **Their forms are settled: refine them, do not redraw them.** What the refinement did is under *Clean borders* and *Optical spacing* below.

| | Budapest | Prague | London | Paris |
|---|---|---|---|---|
| Tool | a round bit that turns | a chisel; in the italic a broad pen | gothic broad nib (lancet stone upright; Bastarda quill italic) | Belle Époque wrought-iron / brush-flare graver; in the italic a pointed pen |
| Level strokes, of the upright ones | 86–91% | 65–80% | 54–61% | 34–38% |
| Ends | half circles | wedges, beaks and flat slanting cuts | 38° beveled diamond spurs, gothic facets | flared concave floral serifs, arched canopies, pearls |
| Rounds | lean towards a square | lean to the left, thin at eleven and five o'clock | pointed Westminster lancet octagons; pointed almonds in the italic | high-waisted Parisian blossom ovals (belly at 53.5%) |
| Dots | round | lozenges | 4-corner gothic diamonds | round |
| `g` and `0` | one-story; an upright bar | two-story; a lozenge | two-story lancet `g`; tall vertical diamond spire | two-story swan-neck `g` with pearl ear; a 4-point concave star |
| Italic lowercase | one even stroke, loops on `b h k l` | thin up and heavy down, flags and points, no loops | pointed-almond bowls, broken arches, Tudor spire finials, dagger `f`, scythe `g`, no loops | hairlines up and heavy down, loops on `b h k l` above and `g j y z` below, pearls |
| The italic leans | 11° | 11° | 12° | 15° |
| Chinese | Noto Sans, UKai | Source Han Serif, LXGW WenKai | as Prague | as Prague, the Kaiti leans 7° |

**Keep them apart.** Before you change a letter of one member, look at the same letter of the others. Arrows, math and box drawing come from shared modules and differ only in weight, dots and stroke ends.

Values below are design units (1000 UPM); pairs such as 60 / 50 are Regular / Bold.

### Budapest: a Turning Round Bit
Glyphs live in `src/grandmono/budapest/`.

- **The idea:** letters as a machine cuts them into the number plate of a hotel room. One bit draws every stroke, so there are no serifs, level and upright strokes are almost equally thick, strokes end in half circles, rounds lean towards a square, and arms run out level.
- **Weights** (`BUDAPEST_STYLES` in `metrics.py`):

  | Style | `v_stem` | `h_stem` |
  |---|---|---|
  | Regular | 92 | 84 |
  | Bold | 130 | 112 |
  | Italic | 89 | 81 |
  | Bold Italic | 126 | 108 |

- **Heights:** capitals and figures 692, x-height 538, ascenders 770, descenders −205, overshoot 10.
- **Coding-safe contrast:** level strokes keep at least 75% of the upright ones (`tests/test_members.py`). In letters and figures they also stay at 1.75 px or more at 24.58 px per em, the author's 4K terminal; now they are 1.89 px or more. `tests/test_letters.py` measures that on renderings of every member (`THINNEST` holds the floors).
- **Rounds:** squareness 1.30 (`SQUARE` in `budapest/kit.py`; 1.0 is an ellipse), 1.24 in the cursive.
- **Edges:** stems stand 60 / 50 from the edge of the cell and rounds 46 / 38, those of the capitals 54 / 44 and 44 / 36. Capitals are 1.04 (upright strokes) and 1.03 (level ones) times as heavy as the lowercase.
- **Stroke ends are rounded last.** The recipes cut every stroke flat. `soften` in `budapest/bit.py` then gives each free end a half circle as wide as the stroke, and each outer corner an arc of the bit's radius, `v_stem / 2`. Inner corners stay sharp, and so does a corner that another stroke covers. Two things follow:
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

### Budapest Italic: Handwriting with Loops
- The lowercase is written (`Quill` in `budapest/italic.py`): `b h k l` loop over at the top, `a` and `g` are one-story, `f g j y` sweep to the left below the line, and strokes enter from the left and leave with an upward flick. It goes with the slanted upright capitals and figures and with `AR PL UKai` Chinese calligraphy.
- **Keep the loops.** The author chose them over plain ascenders. A loop leaves its stem at y = 486, turns over at 794 and comes down as the stem. If it closes at text size, open it wider; do not drop it. `tests/test_budapest_glyphs.py` looks for the white inside.
- **One bit draws the italic too,** so an upstroke is almost as thick as a stem (0.94 / 0.82 of `v_stem`). It is thinner only where room is short: in the Italic 57 units in the arches of `m` (1.40 px in the author's terminal), 68 in the loops (1.67 px) and 71 in `w` (1.75 px).
- Where a stroke starts or runs out, `Quill._cut` cuts it square to its direction, so that the bit leaves a clean half circle. Cut level or upright, such ends turned into knobs.
- **The italics of Budapest and Prague share one skeleton,** `glyphs/cursive.py`: `build_lowercase` says what the letters are made of, and a *hand* (`Quill` here, `Reed` in `prague/italic.py`) decides how a stem starts, turns and ends. Everything is drawn upright and sheared by −11° at the end. That takes about a tenth off an upstroke, which the hands add beforehand.

### Prague: a Chisel, and a Broad Pen
Carved upright, written italic: the upright is cut like an inscription, the italic is written with a pen, and the Chinese pairs the same way (Song with the upright, Kaiti with the italic). `specimen/prague.html` shows the look. The design spec of the first version, `docs/superpowers/specs/2026-12-10-beitie-mono-design.md`, still explains the idea; its names, shapes and numbers are out of date. Glyphs live in `src/grandmono/prague/`.

- **Weights** (`PRAGUE_STYLES` in `metrics.py`):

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
- **Wedges and edges** (`Chisel` in `prague/kit.py`): stems stand 86 / 72 from the edge of the cell, and their wedges reach 52 / 40 further out; rounds 50 / 40. A wedge is 74 / 84 high at the stem and 27 / 32 thick at its tip; on the long arms of narrow letters the tip is 1.25 times as thick. The head of a stem is cut at a slope of 0.17 and runs out into a flag that reaches 54 / 42. Capitals: stems 82 / 68, rounds 44 / 36, strokes 1.04 (upright) and 1.02 (level) times as heavy.
- **Rounds lean to the left:** their inside is turned by 30 / 24 across and 26 / 22 up, so they are thin at eleven and five o'clock, the way a brush or a broad pen held at an angle writes them.
- **Hard shoulders:** where a level stroke turns down (`n h m r a`), the outside leans towards a square (squareness 1.20) and the inside is round. A curve leaves its stem at 0.84 × `h_stem`.
- **Dots are lozenges:** half-diagonals 66 × 74 / 80 × 88 on `i j`. Under the `CARVED` pen style `GlyphCanvas.dot_oval` draws every other dot of radius r as a lozenge 1.16 r × 1.30 r.
- **Signature forms. Never "normalize" them:**
  - `l` has a flag at the head and a tail to the right; `i` stands on a foot with a wedge on each side; `1` has a nose and such a foot; `I` has wedges at top and bottom.
  - `t` has a slanting cut on top; `y` has a straight tail that ends on a flat foot.
  - `g` is a two-story spectacle `g` with a wedge for an ear (`ss03`: one-story); `a` stays two-story.
  - `0` has a lozenge core; `ss01` / `zero` give the slashed zero and `ss02` the round-dot zero. In Budapest the default is a bar and `ss02` the lozenge; the UI names of `ss02` and `ss03` follow the member (`features.py`).
  - `3` is flat-topped; the arms of `E F L T Z 2 5 7` carry beaks; `4` stands on a foot.
  - The tail of `Q` and the legs of `K R k` swell and run out to the right in a thin tip, like the last stroke of a character (捺).
  - `ß` is a long s whose two bowls meet the stem at its waist.
  - Punctuation is cut, in the italic too: flat stroke ends, sharp mitred `< > ^`, a six-cut `*`, wedge quotes, a one-cut grave. Ligature arrows have sharp mitred heads and flat-cut shafts.
- **Italic lowercase** (`Reed` in `prague/italic.py`): a chancery hand. A stem starts with a slanting flag and leaves in a point; an arch leaves its stem low and thin and turns down hard; free ends are slanting cuts. Nothing loops: loops belong to Budapest and Paris.
- **Chinese pairing** (`inject_cjk_serif` in `merger.py`, for London and Paris too): Regular takes Source Han Serif SC SemiBold and Bold takes Source Han Serif SC Bold, scaled 2.04, centred in the 2400 cell, `dy = 640 − 382 × 2.04` (the Noto placement of the first design). Italic takes LXGW WenKai Regular and Bold Italic takes LXGW WenKai Medium, scaled 2.06, leaning 5°, glyph centre at y = 628. The four code points WenKai lacks (`U+302E U+302F U+3031 U+3032`) fall back to upright Source Han Serif. No Han ideograph may leave its 2400 × [−480, 1760] box.
- **Box-drawing bleed:** every point on a cell edge (x = 0 or 600, y = descender or ascender) of `U+2500–259F` moves 20 units outwards (`BLEED` in `glyphs/box_drawing.py`) so neighbouring cells overlap without hairline gaps. Diagonals `U+2571–2573` and shades `U+2591–2593` are left alone. London and Paris do the same, Budapest does not.
- **Deliberate. Do not "fix":**
  - contrast: level strokes have 76% of the upright ones in the Regular, 80% in the Italic, and 65% and 67% in the Bold styles, below Budapest's 75% floor;
  - wedge tips of 27 / 32 units, far thinner than any stroke;
  - lozenge dots instead of round ones;
  - body widths: rounds are 496–505 (Bold 516–520) wide, serifed letters up to 540 (548), and narrow letters fill the cell with wedges and tails.
  The price: at 100% scaling and 12–13 px the level strokes are still under a pixel (0.97 px at 13 px) and the wedge tips are far thinner, so they turn grey. Prague targets screens at 150% scaling or more.
- **Still binding for Prague:** fixed pitch; the sidebearing rule (upright alphanumerics `LSB, RSB >= 30`, Bold `>= 24`, `|LSB - RSB| <= 36`), met by reshaping or moving glyphs, never by loosening thresholds; no fake mid-word spaces: `i l t f r I 1`, wedges and tails included, stay at least 380 wide, `j` at least 340; printable ASCII of the upright inside `[0, 1200]`; no polyline facets.

### London: Oxford Gothic and Tudor Bastarda
Glyphs live in `src/grandmono/london/`. `Lancet` in `kit.py` holds the upright gothic primitives, `Bastarda` in `italic.py` those of the calligraphic italic.

- **The idea:** Westminster Abbey stained-glass lancets, Oxford stone crests, and Tudor Bastarda parchment calligraphy distilled into a razor-clean, 100%-readable 600-unit coding typeface.
- **Weights** (`LONDON_STYLES` in `metrics.py`):

  | Style | `v_stem` | `h_stem` | `thin_stem` |
  |---|---|---|---|
  | Regular | 108 | 64 | 54 |
  | Bold | 144 | 78 | 66 |
  | Italic | 98 | 60 | 50 |
  | Bold Italic | 134 | 74 | 62 |

- **Heights:** capitals and figures 731, x-height 538, ascenders 808, descenders −231, overshoot 14. At 26 px per em (13 pt on the author's Mac) that is 19, 14, 21 and 6 px: whole pixels, as in Paris. Do not round these numbers to nicer ones (they were 724, 542, 804 and −210 at first, and capitals and descenders ended between two rows).
- **Edges and spurs:** upright pillars stand 82 / 70 from the edge of the cell, lancet rounds 44 / 34. Pillars are cut at 38° with broad-nib diamond spurs (`nib = 52 / 48`). Dots on `i j . , : ; ! ?`, `ellipsis` and accented marks are 4-corner gothic diamonds; those in text reach 64 × 77 / 74 × 88 from their middle (`stud` in `london/kit.py`), as smaller ones faded at 13 pt.
- **Signature forms. Never "normalize" them:**
  - `o b d p q c e a g O C G Q D B P R 0 6 8 9` are Westminster pointed lancet octagons/arches (straight flanks + peaked gothic roofs and floors);
  - `n h m u` have broken-arch diagonal gothic shoulders;
  - `e` has a slanted rising blackletter crossbar; `A` has a peaked gothic crossbar;
  - `g` is a two-story lancet `g` with a diamond ear; `ss03` gives the single-story lancet `g`;
  - `0` holds a tall vertical gothic diamond spire; `ss01` / `zero` give the slashed zero, `ss02` a round dot;
  - `Q` has a sharp dagger tail, `E F L T Z z 2 7` carry diamond spurs, `*` is a six-ray diamond star, quotes are tapered gothic wedges.
- **Italic (`Bastarda` in `london/italic.py`, −12°):** a purpose-built Tudor Bastarda gothic cursive — NOT a sheared upright. Bowls (`o a b d p q c e g`) are curved pointed almonds (vesica piscis) snapping into sharp apexes; `n h m u` spring with taut thin rising diagonals into heavy downstrokes and 42° upward flicks; `b h k l d` carry swept Tudor spire finials without loops; `f` descends into a tapered dagger tail; `a` is single-story almond, `g` ends in a gothic scythe, `v w` carry inward gothic beaks, and `z` sweeps in a calligraphic wave.
- **Deliberate. Do not "fix":** level strokes have 59% of the upright ones (54% in Bold, 61% in Italic, 55% in Bold Italic). At 24.58 px per em the thinnest hold at 1.45–1.84 px; the floor of the test is 1.30 px.

### Paris: 1900 Art Nouveau and Copperplate
Glyphs live in `src/grandmono/paris/`. `Atelier` in `kit.py` holds the Art Nouveau upright primitives (`corset_stem`, `arched_bar`, `blossom_ring`, `nouveau_arch`, `nouveau_bowl`, `pearl_join`), and `Copperplate` in `italic.py` holds the double-loop cursive italic.

- **The idea:** 1900 Paris Belle Époque / Art Nouveau (Guimard Métro ironwork, salon posters, couture silhouette) distilled into a legible 600-unit coding font. Heavy corset-waisted stems pinch gracefully in the middle and flare smoothly into concave floral serifs; canopies and crossbars arch upward; rounds carry a chic high waistline; free stroke ends bloom into tangent-matched pearls.
- **Weights** (`PARIS_STYLES` in `metrics.py`):

  | Style | `v_stem` | `h_stem` | `thin_stem` |
  |---|---|---|---|
  | Regular | 116 | 44 | 40 |
  | Bold | 152 | 52 | 46 |
  | Italic | 104 | 40 | 38 |
  | Bold Italic | 138 | 48 | 44 |

- **Heights:** capitals and figures 731, x-height 500, ascenders 846, descenders −231, overshoot 12. At 26 px per em (13 pt on the author's Mac) that is 19, 13, 22 and 6 px: whole pixels, keeping tops and baselines crisp and kitty at exact `ch = 35`. Do not round these numbers to nicer ones.
- **Edges, flares, pearls:** stems stand 90 / 76 from the edge of the cell, corset waist pinches 14% / 11% per side, concave floral serifs flare 52 / 44 outward, rounds sit at 50 / 38. Pearls have a radius of 56 / 66 (joined at exact circle tangents via `pearl_join`), round dots 60 / 72.
- **Operators and arrows are heavier than the crossbars,** 60 / 72 (`sturdy` in `paris/punctuation.py`): long arrows stay bright on dark themes.
- **Signature forms. Never "normalize" them:**
  - corset-waisted vertical pillars flaring smoothly into concave floral serifs on `n h m u b d p q i l r k B D E F H I J K L P R T 1 4`;
  - Eiffel-tower curved `A` with arched crossbar and planted feet; Paris Métro arched canopies on `T E F H L Z 2 4 5 7` and arched crossbars on `e f t z`. The crest of a canopy lies at the overshoot, 743 or 512, so that all of them top out in the same row of pixels;
  - high-waisted blossom ovals (belly at 53.5% height) on `o b d p q c e g O C G Q D B P R 0 6 8 9`;
  - `g` is a two-story swan-neck `g` with a pearl earring (`ss03` gives the single-story blossom `g` with pearl hook, which the italic always uses);
  - `a c f j r y C G J K S E F L T 2 3 5 6 7 9 ?` carry pearls (tangent-matched via `pearl_join` on curved strokes);
  - the legs of `K k R` swing out into a tail of silk, and that of `Q` is a ribbon;
  - `0` holds a star of four concave points; `ss01` / `zero` give the slashed zero, `ss02` a pearl. `*` is the same star;
  - quotes are drops, round brackets are crescents.
- **Italic:** copperplate at −15°, written with a pointed pen that draws a hairline on its way up and a heavy stroke on its way down. `b h k l` loop above and `g j y z` below the line, `c f r s v w x` carry pearls. Capitals and figures inherit the Art Nouveau upright shapes narrowed to 93% before leaning, so they don't reach far into the next cell.
- **Deliberate. Do not "fix":** high contrast (`h_stem / v_stem` 34–38%, holding at `>= 0.90 px` at 24.58 px per em). Paris is made for 2x/HiDPI screens; at 100% scaling choose Budapest.

### Rules for All Members
- **Italic capitals and figures** are the upright ones slanted, so they overhang the cell: at worst 28 left and 48 right in Prague Italic, 32 and 52 in its Bold Italic (Budapest 6 and 25, 12 and 32; London 14 and 33, 19 and 39; Paris 42 and 46, 47.5 and 51.5). The author decided this needs no limit; `qa.py` prints the worst values and never fails on them.
- **No accent may rise above the ascender line (880).** macOS sets the lines of a font a fifth further apart as soon as its `À` does. In the first draft of Paris it did, and at 13 pt kitty had rows of 42 px where the other members have 35. `CEILING` in `glyphs/marks.py` holds the marks of London and Paris at 876, and `qa.py` fails if an `À` is too high.
- **Stroke machinery.**
  - The letters of Budapest and Prague are drawn with `edges.py`: a stroke is given by its two edges, and `Cutter` (Budapest), `Chisel` (Prague) and the two hands add the strokes and numbers of their member. `clipping.py` cuts outlines exactly, so curves stay cubic.
  - The letters of London and Paris are drawn with `nodes.py`, the way one draws in a font editor: `contour` closes a list of nodes into one outline, `beside` gives the other edge of a hairline, `ribbon` draws a stroke along its middle line, `joined` follows one edge up to where it meets another. `glyphs/marks.py` draws their accents, quotes and brackets.
  - **Clean borders.** The letters of London and Paris are put together from strokes that run into each other. `weld.py` melts these into the border of the ink before a font is compiled (`WELDED` in `builder.py`): one outline around the ink, one around every white, each curve cut exactly where another stroke takes over. Where outlines overlap, an edge comes out too dark, and the flag for overlaps makes FreeType sample the whole glyph more coarsely.
  - **Two strokes that miss each other by a few units leave a step,** and at high resolution a step shows as dirt. The first London had 190 to 310 of them in every style and the first Paris 100 to 160, and an ear, a link and a pearl of `g` that floated beside their bowl. Let a stroke start well inside the one it grows out of, or end both edges in one corner (`meet` and `joined` in `nodes.py`). `tests/test_weld.py` finds straight edges under 10 units between two corners, and checks that welding changes no ink.
  - **Optical spacing.** `settle` in `spacing.py` measures the white on both sides of every letter of London and Paris and moves the letter up to 10 units towards the wider one: `c k r F L P` and other letters that are open on one side looked as if they stood too far left. It comes last, so draw letters centred by their outermost points as before. Accented letters move with their base; capitals and figures of the italic stay.
  - Symbols, accents, ligatures and box drawing (`glyphs/`) are drawn with the primitives of `drawing.py`. A member changes those only through its pen style: `CARVED` for Prague (lozenge dots, butt caps, mitred joins), `ENGRAVED` for Budapest (butt caps, mitred joins; `soften` rounds them afterwards). London and Paris hand it a dot of their own (`stud`, `bead`).
  - Every member draws the marks that need a shape of their own in its `punctuation.py` (Budapest and Prague in `extras.py` too).
  - A change to shared code that moves one point of a member with a baseline fails `tests/test_original_unchanged.py`.
- All members store hmtx `lsb = xMin` of the compiled outline for every glyph, keeping `head.flags = 0x0003` (bit 1 set).

### Strict Monospace & Optical Rhythm Rules (Hard-Won Lessons!)
- **Design space vs Compiled UPM:**
  - All glyph builders author in clean **1000 UPM** coordinates (`advance = 600`, `ascender = 880`, `descender = -240`). The x-height is 538 (Budapest, Prague, London) or 500 (Paris); capitals are 692 (Budapest), 700 (Prague) or 731 (London, Paris) high.
  - `builder.py` compiles at **`UPM_SCALE = 2` → `2000 UPM`** (`1200` halfwidth and `2400` fullwidth CJK, `ascender = 1760`, `descender = -480`) for 2× finer HiDPI TrueType curve resolution with exact zero-drift integer scaling.
  - The modules all members share (`glyphs/`) were drawn for a 600 cell and stretch their wide symbols by `k = s.advance / 600`. New symbols there must do the same.
- **Harmonized width envelope (critical for smooth terminal reading!):**
  - In Budapest `a e g n o` are 480–508 wide (Bold 500–524), `m` and `w` 503–512 (513–528); narrow letters (`i, l, t, f, r, I, 1`) are widened with level arms to 385–417 (399–424) and centred, so there are **no fake mid-word spaces**; they may not fall below 380. `j` is 313 (336), as its hook and flag both point left. *(The other members have widths of their own: see the rules of Prague; in London `a e g n o` are 512–523 (532–541) and `i l t` 404–411 (408–436), in Paris 500–524 (524–536) and 390–416 (412–426). The sidebearing rule below applies to every member.)*
  - **The italics too:** `i l t` are at least 298 wide there and leave at most 180 empty on either side (`tests/test_letters.py`). In the first draft Prague's `l` was 248 wide and stood on the left, and "alikes" read as "al ikes". Lengthen the stroke that comes in and the tail (`reach` in `glyphs/cursive.py`), and mind where the stem stands (`L_LEFT`).
  - **No overhangs / asymmetric shifts:** Every upright alphanumeric MUST have `LSB >= 30`, `RSB >= 30` (Bold `>= 24`), and `|LSB - RSB| <= 36` (enforced automatically by `scripts/qa.py`).
  - **Balanced `a` vs `g`:** `g` width must stay within `0.85–1.20×` of `a` width (Budapest: `a = 982, g = 986` in 2000 UPM).
- **HiDPI Curve Quality Rules:**
  - **A stem and the curve it turns into are ONE outline.** Two outlines that only just meet come apart on screen: the fonts carry no bytecode, so FreeType's auto-hinter (Ghostty, Pillow) moves every edge by itself. The first Bold `n` and `h` of the calling card had an arch and a stem overlapping by 1 unit and showed a light line across the shoulder at 56 px. Where a stroke does grow out of a stem, start it well inside (`root` in `edges.py`: 44 units). `tests/test_letters.py` renders the letters at risk and looks for such lines. The `5` had the same fault as a small tooth, seen only from about 200 px up: enlarge a glyph after redrawing it.
  - **After changing a width, compare every curve with the one before.** A curve whose ends move closer while its directions stay bends back or turns in a single spot. From 660 to 600 the entry of the italic `x` got a wave, the counters of the bold italic `a b d g p q` ran to a point, and the last stroke of `w` stuck out of its foot. Give the turn more room or a steeper direction.
  - **A curve turns evenly only if its chord lies half way between the directions at its two ends.** If not, the whole turn falls into one spot, and large sizes show an elbow although every node is smooth. The arches of London and Paris had that until 2026-12-29. Three cures: let the curve start more steeply, move the highest point of the arch further over, or give the tight end the longer handle (`k` as a pair in `nodes.py`). To find such spots, list the smooth joints whose radius is more than three times as large on one side as on the other.
  - **Letters are drawn from their two edges** (`edges.py`; London and Paris: node by node, `nodes.py`), each a chain of single cubics between nodes (x, y, direction): nothing is offset, sampled or fitted. `inner_square` bends the inner edge of a turn so that the stroke keeps its thickness half way round. The next two rules are about the strokes of `drawing.py`, which draw the symbols.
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
├── docs/superpowers/                # Design spec and plan of the first Beitie, now Prague; first design of London and Paris, and their refinement
├── donors/                          # Donor fonts for complete builds (git-ignored: never commit donor fonts)
├── src/grandmono/
│   ├── __init__.py                  # Version string (__version__)
│   ├── metrics.py                   # StyleConfig, the styles of each member and MEMBERS: cell, heights, weights
│   ├── edges.py                     # Strokes drawn from their two edges: what the letters of Budapest and Prague are made of
│   ├── nodes.py                     # Outlines drawn node by node, hairlines, ribbons: what those of London and Paris are made of
│   ├── clipping.py                  # Exact cuts through outlines, and where an outline crosses a level
│   ├── weld.py                      # Melts the overlapping strokes of London and Paris into the border of the ink
│   ├── spacing.py                   # Moves the letters of London and Paris to where the white on both sides looks alike
│   ├── drawing.py                   # GlyphCanvas, analytical arcs, bowtie cleanup, Schneider cubic fitter, PenStyle
│   ├── features.py                  # OpenType FEA generator (35+ calt ligatures, ss01-ss03, zero)
│   ├── builder.py                   # Core 2000-UPM TrueType & WOFF2 compiler (Cu2Qu, gasp, OS/2, GSUB)
│   ├── merger.py                    # Portable Nerd Font v3 & 2:1 CJK merger (Noto Sans + UKai; Source Han Serif + WenKai), donor lookup
│   ├── budapest/                    # Grand Mono Budapest: a turning round bit, handwriting italic with loops
│   │   ├── kit.py                   # Cutter: the numbers of each style, arms, rounds, arches, bowls
│   │   ├── bit.py                   # soften: rounds stroke ends and outer corners of every glyph, last of all
│   │   ├── lowercase.py             # Upright a-z, dotless i, two-story g.ss03
│   │   ├── uppercase.py             # Upright A-Z
│   │   ├── digits.py                # 0-9, zero.ss01 (slashed), zero.ss02 (lozenge)
│   │   ├── punctuation.py           # ASCII punctuation that differs from the shared one
│   │   ├── italic.py                # Quill: the hand of the looped cursive; slanted capitals and figures
│   │   ├── extras.py                # Marks of the accented letters, sharp s, pi
│   │   └── assemble.py              # Puts together every glyph of one Budapest style
│   ├── prague/                      # Grand Mono Prague: a chisel, italic of a broad pen
│   │   ├── kit.py                   # Chisel: the numbers of each style, wedges, flags, leaning rounds, shoulders, beaks
│   │   ├── lowercase.py             # Upright a-z, dotless i, one-story g.ss03
│   │   ├── uppercase.py             # Upright A-Z
│   │   ├── digits.py                # 0-9, zero.ss01 (slashed), zero.ss02 (round dot)
│   │   ├── punctuation.py           # ASCII punctuation that differs from the shared one
│   │   ├── italic.py                # Reed: the hand of the chancery italic; slanted capitals and figures
│   │   ├── extras.py                # Sharp s, pi
│   │   └── assemble.py              # Puts together every glyph of one Prague style
│   ├── london/                      # Grand Mono London: Oxford Gothic upright + Tudor Bastarda italic
│   │   ├── kit.py                   # Lancet: Westminster lancets, broken arches, 38° pillars & diamond spurs
│   │   ├── lowercase.py             # Upright a-z, dotless i, two-story lancet g and single-story g.ss03
│   │   ├── uppercase.py             # Upright A-Z
│   │   ├── digits.py                # 0-9 with diamond spire 0, zero.ss01 (slashed), zero.ss02 (round dot)
│   │   ├── punctuation.py           # Gothic punctuation, sharp s, pi, diamond marks and symbols of its own
│   │   ├── italic.py                # Bastarda: pointed-almond gothic cursive (-12°); slanted capitals and figures
│   │   └── assemble.py              # Puts together every glyph of one London style
│   ├── paris/                       # Grand Mono Paris: 1900 Art Nouveau upright + copperplate italic with loops
│   │   ├── kit.py                   # Atelier: corset stems, arched canopies, blossom ovals, tangent pearls, stars & copperplate helpers
│   │   ├── lowercase.py             # Upright a-z, dotless i, one-story g.ss03
│   │   ├── uppercase.py             # Upright A-Z
│   │   ├── digits.py                # 0-9 with a star in the zero, zero.ss01 (slashed), zero.ss02 (pearl)
│   │   ├── punctuation.py           # ASCII punctuation, sharp s, pi, marks and symbols of its own; sturdy operators
│   │   ├── italic.py                # Copperplate: loops, pearls, hairlines; slanted capitals and figures
│   │   └── assemble.py              # Puts together every glyph of one Paris style
│   └── glyphs/                      # Shared by all members, unless it says otherwise
│       ├── cursive.py               # Skeleton of the italics of Budapest and Prague: build_lowercase, Hand; the slant of every member
│       ├── marks.py                 # Accents, quotes, brackets and tildes of London and Paris; CEILING
│       ├── punctuation.py           # ASCII punctuation, brackets, quotes, operators, .notdef
│       ├── latin_ext.py             # Central European (Hungarian/Czech/Polish/German/French) & symbols
│       ├── box_drawing.py           # Box Drawing (U+2500-257F), Block Elements (U+2580-259F), Powerline; BLEED
│       └── ligatures.py             # 35+ multi-cell fixed-pitch ligatures + LIG spacer
├── scripts/
│   ├── build.py                     # Main build CLI (unified full build or --lite for 3s Latin rebuilds)
│   ├── qa.py                        # Automated QA (fixed/dual-pitch, symmetry, CJK 2:1, NF, HarfBuzz calt)
│   ├── render_specimen.py           # Renders <member>_specimen_overview.png, _specimen_code.png and _glyph_grid.png
│   ├── render_cn_nf_specimen.py     # Renders <member>_specimen_cn_nf.png (Chinese 2:1 + Kaiti + Nerd Font v3)
│   ├── render_zoom.py               # Large proof lines; with --member <member>_hidpi_curves_zoom.png
│   └── preview_styles.py            # Original 3-style aesthetic comparison generator
├── specimen/
│   ├── index.html                   # Grand Mono Budapest browser playground (uses dist/woff2/)
│   ├── prague.html                  # Grand Mono Prague specimen page (Latin from dist/woff2/, Chinese from dist/ttf/)
│   ├── fonts/                       # The first design's Regular, which prague.html compares Prague with
│   ├── previews/                    # Early aesthetic & proportion comparison sheets
│   └── renders/                     # Compiled-font visual review PNGs (overview, code, grid, cn_nf, hidpi of each member)
├── tests/                           # pytest: rules of the letters of every member, what makes each one itself, drawing tools, ligatures, QA checks, CLI, merger, outline regression
└── dist/
    ├── ttf/                         # Unified GrandMonoBudapest-*.ttf (32,730 glyphs), and Prague, London and Paris (32,746 each)
    └── woff2/                       # Lightweight Latin webfonts, for specimen/index.html, specimen/prague.html and other pages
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

For a full unified build (`scripts/build.py` without `--lite`), install these open-source donor fonts (automatically discovered by `src/grandmono/merger.py` via known paths + `fc-match`):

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
  export GRANDMONO_NF_REGULAR=/path/to/JetBrainsMonoNerdFontMono-Regular.ttf
  export GRANDMONO_NF_BOLD=/path/to/JetBrainsMonoNerdFontMono-Bold.ttf
  export GRANDMONO_NOTO_MEDIUM=/path/to/NotoSansCJK-Medium.ttc
  export GRANDMONO_NOTO_BOLD=/path/to/NotoSansCJK-Bold.ttc
  export GRANDMONO_UKAI=/path/to/ukai.ttc
  ```

#### Donors of Prague, London and Paris
The three members with serifs take their glyphs from the same six files (`SERIF_DONORS`). `src/grandmono/merger.py` looks for each one in its environment variable first, then in `donors/` (git-ignored; donor fonts are never committed), the Windows per-user and system font folders, `~/.local/share/fonts` and `~/Library/Fonts`. The build log prints the file name, version and SHA-256 of every donor it uses.

| File | Version | Environment variable |
|---|---|---|
| `SourceHanSerifSC-SemiBold.otf` | 2.003 | `GRANDMONO_SONG_REGULAR` |
| `SourceHanSerifSC-Bold.otf` | 2.003 | `GRANDMONO_SONG_BOLD` |
| `LXGWWenKai-Regular.ttf` | 1.530 | `GRANDMONO_KAI_REGULAR` |
| `LXGWWenKai-Medium.ttf` | 1.530 | `GRANDMONO_KAI_BOLD` |
| `JetBrainsMonoNerdFontMono-Regular.ttf` | Nerd Fonts 3.4.0 | `GRANDMONO_NF_REGULAR` |
| `JetBrainsMonoNerdFontMono-Bold.ttf` | Nerd Fonts 3.4.0 | `GRANDMONO_NF_BOLD` |

Downloads: `https://github.com/adobe-fonts/source-han-serif/raw/release/OTF/SimplifiedChinese/<file>` and `https://github.com/lxgw/LxgwWenKai/releases/download/v1.530/<file>`; the Nerd Font comes from the Nerd Fonts v3.4.0 release (`JetBrainsMono.zip`).

All nine environment variables: Prague, London and Paris `GRANDMONO_SONG_REGULAR`, `GRANDMONO_SONG_BOLD`, `GRANDMONO_KAI_REGULAR`, `GRANDMONO_KAI_BOLD`; every member `GRANDMONO_NF_REGULAR`, `GRANDMONO_NF_BOLD`; Budapest `GRANDMONO_NOTO_MEDIUM`, `GRANDMONO_NOTO_BOLD`, `GRANDMONO_UKAI`. Until 2026-12-28 they began with `BUDAPEST_`; the old names are no longer read.

A complete `python3 scripts/build.py` (`--member all`, the default) checks the donors of all members before writing anything and stops if one is missing; build a single member with, for example, `--member budapest`. UKai stays optional for the Budapest member: without it, its Italic takes the Chinese from Noto Sans CJK SC. A font that `fc-match` offers only as a fallback for a family it does not have never counts as a donor.

---

## 4. Development, Build & QA Workflow

### Fast Iteration Loop (Latin / Ligatures / Metrics — seconds)
When tuning glyph outlines, weights, kerning/sidebearings, or ligatures, iterate on one member with a Latin-only build written **outside the repository**:
```bash
python3 scripts/build.py --member prague --lite --out-dir /tmp/gm      # or budapest, london, paris
python3 scripts/qa.py --member prague --ttf-dir /tmp/gm/ttf
python3 scripts/render_specimen.py --member prague --ttf-dir /tmp/gm/ttf --out-dir /tmp/gm
python3 -m pytest tests
```
> `--lite` without `--out-dir` writes into `dist/` and replaces the complete all-in-one fonts there with Latin-only ones. If that happens, rebuild them complete before committing.

- **Run `python3 -m pytest tests` after every change.** `tests/test_original_unchanged.py` builds each member from the sources of its commit in `BASELINE_REFS` and from the working tree and requires every non-`name` table (all outlines, metrics, cmap, GSUB, OS/2, etc.) to match identically. After an intended change to a member, commit it, then name that commit in `BASELINE_REFS` in a second commit; the test fails in between.
- A new member has no baseline until its first commit: add that commit to `BASELINE_REFS` in the next one.
- `drawing.py` with its pen styles (`PenStyle`) and stroke groups (`GlyphCanvas.strokes`), `edges.py`, `clipping.py` and `glyphs/` serve all members, `nodes.py`, `weld.py`, `spacing.py` and `glyphs/marks.py` only London and Paris, `build_lowercase` in `glyphs/cursive.py` only Budapest and Prague. After touching any of them, render and look at the specimens of **every member it serves**.

### Full Unified Production Build (Latin + 2:1 CJK + Nerd Font v3)
Without `--member` a command builds that style of every member, one after the other; a single process takes a few minutes per member. The four styles of a member side by side take 20 to 40 seconds:
```bash
for m in budapest prague london paris; do
  for k in Regular Bold Italic BoldItalic; do python3 scripts/build.py --member $m --styles $k & done
  wait
done

python3 scripts/qa.py                                  # all 16 fonts; --member to narrow
python3 -m pytest tests
for m in budapest prague london paris; do              # the sheets: specimen/renders/<member>_*.png
  python3 scripts/render_specimen.py --member $m
  python3 scripts/render_cn_nf_specimen.py --member $m
  python3 scripts/render_zoom.py --member $m
done
```
The tracked sheets can come out with different bytes on another machine, so re-render and commit a member's sheets only when that member changed.

**Reproducible builds.** A complete build of unchanged sources reproduces the committed TTF byte for byte, except the timestamps and checksum in `head`. Checked on 2026-12-11 for Prague Bold and on 2026-12-29 for all of London, with Python 3.14, fontTools 4.61.1 and no `uharfbuzz` in the build environment. When `uharfbuzz` is installed, fontTools packs `GSUB` in a different order (same content), so build releases without it. Rebuild only the styles whose sources changed, and when in doubt rebuild an unchanged style and compare it with the committed file. Donor glyphs with more than one contour carry `OVERLAP_SIMPLE`, like the native ones that are not welded (`_copy_glyph_to_tt` in `merger.py`): FreeType oversamples flagged glyphs, so a build that drops the flag changes the pixels of about 30,000 Chinese and icon glyphs.

### Local Terminal Installation (Linux)
```bash
mkdir -p ~/.local/share/fonts/grand-mono
cp dist/ttf/*.ttf ~/.local/share/fonts/grand-mono/
fc-cache -fv
# Restart your terminal emulator to reload the updated TTFs
```
A running terminal keeps the installed font files mapped. To update them, copy each file to a temporary name in the same folder and `mv` it over the old one. Do not overwrite the files in place.

---

## 5. Checklist for Future AI Agents Modifying This Font

1. **Always run `python3 scripts/qa.py` and `python3 -m pytest tests` after any change.** `qa.py` audits all members (16 fonts; `--member` and `--ttf-dir` narrow it) and enforces:
   - `post.isFixedPitch == 1` & `OS/2.panose.bProportion == 9`
   - Strict advance widths of one cell, or two for fullwidth CJK: `1200` / `2400` in every member
   - Symmetric sidebearings & zero cell-edge collisions across all 62 upright alphanumerics
   - Balanced `a` vs `g` visual width
   - Live HarfBuzz `calt` ligature substitution & width preservation, and runs longer than a ligature (`---`, `====`) drawn as typed
   - Nerd Font BMP + Plane-15 (`U+F02A2`) coverage & CJK `2:1` shaping ratio
   - No polyline facets (curves flattened into runs of short straight segments)
   - Upright: every printable ASCII glyph inside its cell
   - `À` no higher than the ascender line, or macOS spreads the lines
   - Han ideographs inside their double cell and the line
   - Italic styles: the worst overhang of slanted capitals and figures is printed, never failed
2. **Always visually inspect rendered PNGs after outline edits.** Each member has its own set, `specimen/renders/<member>_*.png`:
   - Check `glyph_grid` (individual shapes & alignment)
   - Check `specimen_code` (13–30px real coding legibility & seamless box drawing)
   - Check `specimen_cn_nf` (Chinese 2:1 grid, Kaiti italic, Nerd Font icons)
   - If modifying `edges.py`, `nodes.py`, `weld.py`, `drawing.py` or curved glyphs, render a 280px zoom test (`hidpi_curves_zoom`, from `scripts/render_zoom.py --member <member>`) to confirm zero facets, bowties, or seam cracks.
   - Compare the sheets of Prague with `specimen/prague.html`: the signature forms must all still be there.
3. **Never overwrite native Grand Mono Powerline/Box-Drawing glyphs during merging** — `inject_nerd_font` skips codepoints already present in `cmap` so native full-cell `[-480, 1760]` Powerline triangles and pills stay gap-free.
4. **Bump `__version__` in `src/grandmono/__init__.py`** when cutting a new release. All members share it.
5. **Never commit donor fonts.** They live in `donors/` (git-ignored) or wherever the environment variables point.
