# AGENTS.md — Grand Mono Design & Engineering Guide

This repository contains the design and build system for **Grand Mono**, a family of coding and terminal typefaces inspired by *The Grand Budapest Hotel*. It is designed to provide a clear, fatigue-free reading experience across both HiDPI/4K displays and standard monitors while carrying a refined early-20th-century Central European aesthetic.

---

## 1. Design Vision & Finalized Aesthetic Decisions

All design decisions below were iteratively reviewed and confirmed with the author (including real-terminal testing), except where a section says otherwise:

### Single Unified Family, Six Members (`Grand Mono Budapest`, `Prague`, `London`, `Paris`, `Milan`, `Copenhagen`)
- The family has **six members**, each with four styles (Regular, Bold, Italic, Bold Italic), and every style of each member ships all-in-one (Latin + 2:1 CJK + Nerd Font icons):
  - **`Grand Mono Budapest`** (布达佩斯): cut with a turning round bit, like the number plate on a hotel door, with a handwriting italic that loops; `dist/ttf/GrandMonoBudapest-*.ttf`.
  - **`Grand Mono Prague`** (布拉格): cut with a chisel, like an inscription in stone, with an italic written with a broad pen; `dist/ttf/GrandMonoPrague-*.ttf`.
  - **`Grand Mono London`** (伦敦): Oxford Gothic upright and Tudor Bastarda italic — Westminster pointed lancet arches, broken-arch shoulders, 38° diamond broad-nib cuts, and a pointed-almond gothic cursive italic without loops; `dist/ttf/GrandMonoLondon-*.ttf`.
  - **`Grand Mono Paris`** (巴黎): 1900 Art Nouveau / Belle Époque upright and Copperplate italic — corset-waisted stems flaring into concave floral serifs, Paris Métro arched canopies, Eiffel-tower `A`, high-waisted blossom ovals and pearls, paired with a double-loop copperplate italic; `dist/ttf/GrandMonoParis-*.ttf`.
  - **`Grand Mono Milan`** (米兰): Milan Fashion Week / La Scala Silk Ribbon upright and Cancellaresca Fluida italic — the lightest upright stems in the family (`86/34`), wind-blown feather stems, sinuous S-wave silk-ribbon horizontals (`T E F H L Z e f t 2 5 7`), descending swan-stem `f`, forward-leaning willow-petal dots and `0` jewel, paired with a loopless `-17°` flowing Italian italic; `dist/ttf/GrandMonoMilan-*.ttf`.
  - **`Grand Mono Copenhagen`** (哥本哈根): Nordic fairy-tale Half-Uncial and Hans Christian Andersen papercut — soaring curved swan-neck `d`, flat-roofed closed-eye open-scroll `g`, wide-eaves curved-back Uncial `E`, spire-topped curved-belly `t`, doorway-curved `h`, double-arch castle `M`, arched `A`/`H`/`T`, Andersen papercut beaks & sweeps, sparkling 4-point North Star dots & `0` (`ss02` crescent moon), and a `-11.5°` fairy-tale italic; `dist/ttf/GrandMonoCopenhagen-*.ttf`.
  - All members share this repository, the build, QA, the docs and one `__version__`.
  - **No uniform box, cell width, or aesthetic template across cities (author decision, 2026-12-29).** Each city is completely free to choose its own typeface genre, skeleton, cell width (`StyleConfig.advance`, e.g. narrow/condensed or wide), vertical proportions, stroke contrast, asymmetry, narrow-letter proportions, swashes/overhangs, and CJK pairing. Never write `600` (or `1200` compiled) into shared code — always read `StyleConfig.advance`. Only technical validity (clean compilation, fixed/dual pitch matching the member's own `advance`, valid `calt` ligatures, smooth curves with no polyline facets) is required across all members.
- Do **not** split Chinese or Nerd Font support into separate font families. This rule is about CJK and icons, and it holds for every member.
- **Each member is named after the city its style brings to mind** (the author's idea, 2026-12-28). London, Paris and Milan joined on 2026-12-29, Copenhagen on 2026-12-30; a seventh one would be `Grand Mono` + city. Until 2026-12-28 the family was Budapest Mono, with the members Plaque (铭牌, now Budapest) and Beitie (碑帖, now Prague). Earlier commits, `docs/superpowers/` and `specimen/previews/` use the old names.
- **One family, four font names.** Editors and terminals pick a font only by name + weight + slant, and all members have the same weights, upright and italic. So each has a name ID 1 of its own, such as `Grand Mono Budapest` and `Grand Mono Prague` (PostScript `GrandMonoBudapest-*` and `GrandMonoPrague-*`). "One family" lives in the name prefix, the repository, the build, the docs and the version, the way Monaspace Neon and Argon are one family.
- **Do not group them with a typographic family** (name ID 16 `Grand Mono`), not even with WWS names (ID 21 and 22) beside it. Tried on 2026-12-28: macOS 27 and fontconfig then still find each member by its own name, but kitty 0.42.1 on macOS knows only the family `Grand Mono`. There `family="Grand Mono Prague"` falls back to Menlo, and `font_family Grand Mono Prague` takes its Bold and Italic from Budapest.
- **`Grand Mono Budapest`** (`dist/ttf/GrandMonoBudapest-{Regular,Bold,Italic,BoldItalic}.ttf`) ships all-in-one with **32,855 glyphs per style**:
  1. **Original Latin & Coding Symbols** (ASCII + the Latin letters of Europe, from Icelandic to Turkish, and of Pinyin + Math/Typographic + Box Drawing + Block Elements + Powerline + 35+ OpenType `calt` programming ligatures).
  2. **Built-in 2:1 Chinese (CJK)** (`21,891` glyphs: Unified Ideographs + fullwidth Simplified Chinese punctuation + Kana):
     - `Regular` → **Noto Sans CJK SC Medium** (matches the optical gray of the Latin, `v_stem = 92`)
     - `Bold` → **Noto Sans CJK SC Bold**
     - `Italic` → **AR PL UKai CN (`文鼎楷体`)** with a subtle `-5°` calligraphic lean, echoing the handwriting of the English italic (falls back to Noto Sans CJK SC for rare characters outside UKai)
     - `Bold Italic` → **Noto Sans CJK SC Bold** with `-8°` lean
     - Scaled 2.04 (Noto) and 2.10 (UKai) and centred in the 2400 cell, as in the first design. UKai sits low in its em: from a scale of 2.14 on, characters leave the line.
  3. **Built-in Nerd Font v3 Icons** (`10,381` icons: Devicons, Seti-UI, Font Awesome + Ext, Codicons, Octicons, Pomicons, Weather, Font Logos, Powerline Extra, IEC Power, and Material Design Icons in supplementary Plane 15 `U+F0001–F1AF0` via `cmap` Format 12). They grow with the cell (`s.advance / 600`), so icons that join their neighbours, such as progress bars, still reach both edges.
- `dist/woff2/GrandMonoBudapest-*.woff2` remains a lightweight Latin-only webfont (~23–25 KB) for the browser playground (`specimen/index.html`).
- **`Grand Mono Prague`** ships the same way with **32,871 glyphs per style**. The 16 extra glyphs are CJK `U+9FF0–9FFF`, which Source Han Serif has and Noto Sans CJK does not. Its Latin-only webfonts `dist/woff2/GrandMonoPrague-*.woff2` (~19–20 KB) serve `specimen/prague.html`, which loads Chinese from the TTFs through `unicode-range`.
- **`Grand Mono London`**, **`Grand Mono Paris`**, **`Grand Mono Milan`** and **`Grand Mono Copenhagen`** ship the way Prague does: **32,871 glyphs per style** from the same donors, plus Latin-only webfonts (~16–25 KB). They have no specimen page of their own.

### Six Tools, Six Characters
Every member is to have a character of its own: that is the author's wish.
- **Budapest and Prague** were redrawn for it on 2026-12-28. The author chose from mock-ups of their terminal at 13 pt: the proposals for Prague and for the upright of Budapest, and for the italic of Budapest a handwriting with loops instead of the plainer one that was proposed.
- **London and Paris** followed on 2026-12-29 from two keywords of the author, 英伦绅士 (a British gentleman) and 法式贵妇 (a French lady). The author freed them from the rules of the older two: 「新的字体可以完全不 follow 现在的规则，你可以尽情设计，只要符合关键词就行。」 After comparing mock-ups at 13 pt, the author found the first bracketed-slab London too close to Paris and Prague, and chose **Oxford Gothic upright + Tudor Bastarda italic** for London and **1900 Art Nouveau / Belle Époque upright + Copperplate italic** for Paris on the same 600-unit cell so all cities stand apart at a glance. The same day the author had both refined for sharp screens and easier reading: 「不要改变现在的字形和设计」. **Their forms are settled: refine them, do not redraw them.** What the refinement did is under *Clean borders* and *Optical spacing* below. On 2027-01-01 Paris got stronger thin strokes and a larger lowercase, because it looked blurred at first glance: see *Clear at first glance* in its section.
- **Milan** joined on 2026-12-29 from the prompt 米兰时装周，要足够高级和飘逸 (Milan Fashion Week — haute-couture elegance and airy flow). From three prototype directions (Runway Silk serif, Montenapoleone Couture sans, La Scala Silk Ribbon), the author chose **La Scala Silk Ribbon** (`86/34`, the lightest stems and steepest `-17°` italic in the family). The same night the author had it refined the way London and Paris were, and kept to this first version when later sketches lay beside it: 「用最开始的那一版」. **Its forms are settled too: refine them, do not redraw them.**
- **Copenhagen** joined on 2026-12-30 from the prompt 哥本哈根，灵感关键词是童话 (Copenhagen — Fairy Tale). From three directions (Andersen Fable, Nordic Uncial Papercut, Tivoli Picture-Book), the author chose **Nordic Uncial Papercut** and refined `g d E t` through v3 so every signature Half-Uncial silhouette stays vivid while remaining effortless to read at 13 pt. The same night the author had it refined the way the others were: 「copenhagen 字体也精修一下」. **Its forms are settled too: refine them, do not redraw them.**

| | Budapest | Prague | London | Paris | Milan | Copenhagen |
|---|---|---|---|---|---|---|
| Tool | a round bit that turns | a chisel; in the italic a broad pen | gothic broad nib (lancet stone upright; Bastarda quill italic) | Belle Époque wrought-iron / brush-flare graver; in the italic a pointed pen | fine Milanese calligraphy quill & silk ribbon | Nordic Half-Uncial broad pen & Andersen papercut scissors |
| Upright `v_stem` (Reg) | 92 | 100 | 108 | 108 | **86** (lightest) | 98 |
| Level strokes, of the upright ones | 86–91% | 65–80% | 54–61% | 45–57% | 36–40% | 65–71% |
| Ends | half circles | wedges, beaks and flat slanting cuts | 38° beveled diamond spurs, gothic facets | flared concave floral serifs, arched canopies, pearls | wind-blown feather wings, S-wave ribbons, lifted silk flicks | Andersen papercut beaks, sweeping feet, doorway curls |
| Rounds | lean towards a square | lean to the left, thin at eleven and five o'clock | pointed Westminster lancet octagons; pointed almonds in the italic | high-waisted Parisian blossom ovals (belly at 53.5%) | airy left-tilted calligraphic ovals | warm 24° Half-Uncial ovals & curved castle arches |
| Dots | round | lozenges | 4-corner gothic diamonds | round | forward-leaning willow petals (`−24°`) | sparkling 4-point Nordic North Stars |
| `g` and `0` | one-story; an upright bar | two-story; a lozenge | two-story lancet `g`; tall vertical diamond spire | two-story swan-neck `g` with pearl ear; a 4-point concave star | open-ribbon two-story `g`; slanted willow-petal jewel | flat-roofed closed-eye open-scroll `g`; 4-point North Star (`ss02` crescent moon) |
| Italic lowercase | one even stroke, loops on `b h k l` | thin up and heavy down, flags and points, no loops | pointed-almond bowls, broken arches, Tudor spire finials, dagger `f`, scythe `g`, no loops | hairlines up and heavy down, loops on `b h k l` above and `g j y z` below, pearls | weightless Cancellaresca Fluida: feather plumes, buoyant silk flicks, descending swash `f`, no loops | storybook Half-Uncial italic: single-story `a`, descending crook `f`, swan-neck `d`, flat-roofed `g` |
| The italic leans | 11° | 11° | 12° | 15° | **17°** (steepest) | 11.5° |
| Chinese | Noto Sans, UKai | Source Han Serif, LXGW WenKai | as Prague | as Prague, the Kaiti leans 7° | as Paris, the Kaiti leans 7° | as Prague, the Kaiti leans 6° |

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
- **Coding-safe contrast:** level strokes keep at least 75% of the upright ones. In letters and figures they also stay at 1.75 px or more at 24.58 px per em, the author's 4K terminal; now they are 1.89 px or more. No test measures this any more (since 2026-12-29), so look after it when you change a weight.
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
  - Keep the level strokes of every style at 1.75 px or more at 24.58 px per em. No test measures it any more (since 2026-12-29). Do not thin them again.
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
- **Chinese pairing** (`inject_cjk_serif` in `merger.py`, for London, Paris, Milan and Copenhagen too): Regular takes Source Han Serif SC SemiBold and Bold takes Source Han Serif SC Bold, scaled 2.04, centred in the 2400 cell, `dy = 640 − 382 × 2.04` (the Noto placement of the first design). Italic takes LXGW WenKai Regular and Bold Italic takes LXGW WenKai Medium, scaled 2.06, leaning 5°, glyph centre at y = 628. The four code points WenKai lacks (`U+302E U+302F U+3031 U+3032`) fall back to upright Source Han Serif. No Han ideograph may leave its 2400 × [−480, 1760] box.
- **Box-drawing bleed:** every point on a cell edge (x = 0 or 600, y = descender or ascender) of `U+2500–259F` moves 20 units outwards (`BLEED` in `glyphs/box_drawing.py`) so neighbouring cells overlap without hairline gaps. Diagonals `U+2571–2573` and shades `U+2591–2593` are left alone. London, Paris, Milan and Copenhagen do the same, Budapest does not.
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
- **Deliberate. Do not "fix":** level strokes have 59% of the upright ones (54% in Bold, 61% in Italic, 55% in Bold Italic). At 24.58 px per em the thinnest hold at 1.45–1.84 px.

### Paris: 1900 Art Nouveau and Copperplate
Glyphs live in `src/grandmono/paris/`. `Atelier` in `kit.py` holds the Art Nouveau upright primitives (`corset_stem`, `arched_bar`, `blossom_ring`, `nouveau_arch`, `nouveau_bowl`, `pearl_join`), and `Copperplate` in `italic.py` holds the double-loop cursive italic.

- **The idea:** 1900 Paris Belle Époque / Art Nouveau (Guimard Métro ironwork, salon posters, couture silhouette) distilled into a legible 600-unit coding font. Heavy corset-waisted stems pinch gracefully in the middle and flare smoothly into concave floral serifs; canopies and crossbars arch upward; rounds carry a chic high waistline; free stroke ends bloom into tangent-matched pearls.
- **Weights** (`PARIS_STYLES` in `metrics.py`):

  | Style | `v_stem` | `h_stem` |
  |---|---|---|
  | Regular | 108 | 62 |
  | Bold | 146 | 70 |
  | Italic | 100 | 52 |
  | Bold Italic | 134 | 60 |

- **Clear at first glance (2027-01-01).** Until then the level strokes had 44 / 52 units (Italic 40 / 48) and the x-height was 500. The author asked why Paris looked blurred at first glance, so that one had to look twice. The cause, measured in the pixels of their Ghostty at 13 pt:
  - Edges were as crisp as those of Menlo. But 44 units are 1.14 px, and the crests of the arches lay across two rows. So the thinnest links between the stems had only 45% of the brightness of a stem (Menlo 67%, Prague 68%, London 59%), and a line read as a row of upright bars. `n` and `u`, `b` and `h` differ in nothing but these links.
  - The lowercase was a row of pixels lower than that of four other members, the stems had deep waists, and the feet of `i l r f T 1` were 1.24 times as bright as a stem.
  - The fix, approved by the author from before-and-after pictures: stronger level strokes, slightly lighter stems (they were 116 / 152), an x-height of 538, gentler waists (they drew in by 14% / 11%), leaner feet, and shorter serifs inside `n h u`. The links now have 56%, the feet 1.14. Do not thin the level strokes again.
- **Heights:** capitals and figures 731, x-height 538, ascenders 846, descenders −231, overshoot 6. At 26 px per em (13 pt on the author's Mac) that is 19, 14, 22 and 6 px: whole pixels, keeping tops and baselines crisp and kitty at exact `ch = 35`. Do not round these numbers to nicer ones.
- **Edges, flares, pearls:** stems are drawn 92 / 73 from the edge of the cell (then all letters move, see *Optical spacing*), and the corset waist draws in by 6.5% / 6% on each side. Concave floral serifs flare 52 / 44 outward and are 40 / 48 thick at their ends; the curve into them begins late (`PETAL` in `paris/kit.py`), so that a stem is straight for most of its height. Rounds sit at 50 / 38. Pearls have a radius of 56 / 66 (joined at exact circle tangents via `pearl_join`), those of the canopies about four fifths of it, round dots 60 / 72.
- **Operators and arrows are heavier than the crossbars,** 68 / 78 (`sturdy` in `paris/punctuation.py`): long arrows stay bright on dark themes.
- **Signature forms. Never "normalize" them:**
  - corset-waisted vertical pillars flaring smoothly into concave floral serifs on `n h m u b d p q i l r k B D E F H I J K L P R T 1 4`;
  - Eiffel-tower curved `A` with arched crossbar and planted feet; Paris Métro arched canopies on `T E F H L Z 2 4 5 7` and arched crossbars on `e f t z`. The crest of a canopy lies at the overshoot, 737 or 544, so that all of them top out in the same row of pixels;
  - high-waisted blossom ovals (belly at 53.5% height) on `o b d p q c e g O C G Q D B P R 0 6 8 9`;
  - `g` is a two-story swan-neck `g` with a pearl earring (`ss03` gives the single-story blossom `g` with pearl hook, which the italic always uses);
  - `a c f j r y C G J K S E F L T 2 3 5 6 7 9 ?` carry pearls (tangent-matched via `pearl_join` on curved strokes);
  - the legs of `K k R` swing out into a tail of silk, and that of `Q` is a ribbon;
  - `0` holds a star of four concave points; `ss01` / `zero` give the slashed zero, `ss02` a pearl. `*` is the same star;
  - quotes are drops, round brackets are crescents.
- **Italic:** copperplate at −15°, written with a pointed pen that draws a hairline on its way up and a heavy stroke on its way down. `b h k l` loop above and `g j y z` below the line, `c f r s v w x` carry pearls. Capitals and figures inherit the Art Nouveau upright shapes narrowed to 93% before leaning, so they don't reach far into the next cell.
- **What the tests hold** (`tests/test_paris_glyphs.py`): the rows of pixels, level strokes that do not fade, waists and flares, round dots, stars, and the loops of the italic.
- **Deliberate. Do not "fix":** level strokes have 57% of the upright ones (48% in Bold, 52% in Italic, 45% in Bold Italic). At 24.58 px per em they hold at 1.28–1.72 px. Paris is made for screens at 150% scaling or more; at 100% choose Budapest.

### Milan: La Scala Silk Ribbon and Cancellaresca Fluida
Glyphs live in `src/grandmono/milan/`. `Scala` in `kit.py` holds the La Scala Silk Ribbon upright primitives (`feather_stem` with its `wing`, `foot` and `lift`, `wave` and `wave_bar`, `ribbon_ring`, `ribbon_arch`, `ribbon_bowl`, `petal_dot`, `milan_s`), and `Cancellaresca` in `italic.py` holds the loopless `-17°` flowing Italian italic (`crest`, `exit`, `italic_arch`, `chancery_bowl`).

- **The idea:** Milan Fashion Week & La Scala couture invitations distilled into an ethereal, airy 600-unit coding typeface. The lightest vertical stems in the family (`86` in Regular, `92` to `108` in the others), generous negative space, wind-blown feather entry plumes and buoyant upward silk flicks, and sinuous asymmetric S-wave horizontals that carry a musical rightward flow across the line.
- **Weights** (`MILAN_STYLES` in `metrics.py`):

  | Style | `v_stem` | `h_stem` | `thin_stem` |
  |---|---|---|---|
  | Regular | 86 | 34 | 32 |
  | Bold | 118 | 42 | 38 |
  | Italic | 80 | 32 | 30 |
  | Bold Italic | 110 | 40 | 36 |

- **Heights:** capitals and figures 725, x-height 494, ascenders 840, descenders −231, overshoot 6. Whatever is level at the top reaches the overshoot too (`head` in `kit.py`), so letters end at 731, 500 and 846: 19, 13 and 22 px at 26 px per em (13 pt on the author's Mac), 6 px below the line; kitty stays at exact `ch = 35`. A hairline of Milan is less than one pixel thick there, and across two rows it goes dim. Do not round these numbers to nicer ones (at first they were 740, 488, 846, −230 and 12).
- **Waves hang in whole rows as well.** A wave is too restless to fill one row, so its long dip hangs from the top of a row and only the lifted end rises into the next one: from 692 (18 px) on `T I Z 5 7` (`sill` in `kit.py`), from 500 on `f t z`. The waves at the foot of `E L Z 2 z` stand on the line, that of the italic `z` on the overshoot. `tests/test_milan_glyphs.py` holds the rows, the waves of the italic `z` and the rays of `*`.
- **Operators and arrows are heavier than the crossbars,** 58 / 68 (`sturdy` in `milan/punctuation.py`), keeping code punctuation clear on dark themes.
- **Signature forms. Never "normalize" them:**
  - asymmetric wind-blown `feather_stem` pillars (curved top-left entry plume + lifted bottom-right silk flick);
  - sinuous asymmetric S-wave `wave_bar` horizontals (dipping gently left and lifting gracefully right) on `T E F H I L Z e f t v x z 2 4 5 7` — distinct from Paris's symmetric arches;
  - descending swan-stem `f` sweeping below the baseline (`yMin < -160`) even in the upright;
  - `T` stands on a small foot and `I` on a wide one: with the same foot they read alike as soon as the thin bar fades;
  - curved calligraphic asymmetric `A`, open-ribbon two-story `g` (`ss03` single-story), razor-open `milan_s` without pearls;
  - forward-leaning willow-petal dots (`−24°`) on `i j . , : ; ! ?`, `ellipsis` and diacritics; tall slanted willow-petal jewel inside `0` (`ss01` / `zero` slashed, `ss02` small willow-petal dot); `*` is a starburst of six rays, all equally thick;
  - **Italic (`Cancellaresca`, −17°):** steepest slant in the family, weightless feather crests, buoyant upward silk flicks, sweeping swash descending `f`, open-ribbon `g`, zero closed loops.
- **Mind the slant.** The italic is drawn upright and sheared at the end, and −17° takes a tenth or more off a hairline that rises to the right. `hair` and `thin` in `italic.py` add that beforehand. In the Italic the upstrokes of `n h m b p r` were at first down to 10 to 17 units where they leave the stem, less than half a pixel at 13 pt; now they keep 32 or more there.
- **Borrowed:** `& @ ß π §` are the drawings of Paris with Milan's weights, `ß` and `§` with pearls.
- **Deliberate. Do not "fix":** ultra-airy `86/34` stems and hairlines (34 units are 0.84 px at 24.58 px per em). Milan is designed for Retina/HiDPI screens; at 100% scaling choose Budapest.

### Copenhagen: Nordic Fairy-Tale Half-Uncial and Andersen Papercut
Glyphs live in `src/grandmono/copenhagen/`. `UncialKit` in `kit.py` holds the Half-Uncial & Andersen papercut primitives: stems with their heads and feet (`stem`, `beak`, `eaves`, `toe`, `wedge`), rounds and arches (`ring`, `bowl`, `arch`, `climb`, `half`), `leg` and `papercut_s`, and beside it `nordic_star` and `crescent`. The italic has no module of its own: `lowercase.py` gives it an `a` and an `f`, and everything is sheared at the end.

- **The idea:** Hans Christian Andersen fairy tales and Nordic papercut silhouettes distilled into an unmistakable yet effortless-to-read 600-unit coding typeface (`98/70` Regular, `132/86` Bold, `-11.5°` Italic).
- **Weights** (`COPENHAGEN_STYLES` in `metrics.py`):

  | Style | `v_stem` | `h_stem` |
  |---|---|---|
  | Regular | 98 | 70 |
  | Bold | 132 | 86 |
  | Italic | 92 | 66 |
  | Bold Italic | 124 | 80 |

- **Heights:** capitals and figures 723, x-height 530, ascenders 838, descenders −231, overshoot 8. Whatever is level at the top reaches the overshoot too, so flat letters and round ones end together at 731, 538 and 846: 19, 14 and 22 px at 26 px per em (13 pt on the author's Mac), 6 px below the line. Only the tip of a beak rises up to 8 units higher, and the roof of `F` to 757. Every foot stands flat on the line. Do not round these numbers to nicer ones (at first they were 718, 532, 828, −224 and 14; flat letters and round ones ended in different rows, and feet hung 8 to 15 units under the line, which left a dim row of pixels under every word).
- **Bars lie in whole rows as well:** that of `e` ends at 308 (in the Bold styles it starts at 231), those of `B E F H R` fill the two rows around 381, and the bowls of `3 5 6 8` end at 423.
- **Edges, beaks and feet:** stems stand 98 / 84 from the edge of the cell and rounds 48 / 38, those of the capitals 88 / 74 and 44 / 34. Beaks and feet reach out by about 56 / 46 (`flare`); those of `i l I 1` half as far again, so that no gap opens in a word, and those of `m` about half as far, so that its three feet stay apart.
- **Stars:** half-diagonals 71 × 82 / 84 × 94 in `. : ; ! ?`, 68 × 80 / 80 × 92 on `i j`, 172 × 194 / 184 × 206 for `*`. Smaller ones faded at 13 pt.
- **Signature forms. Never "normalize" them:**
  - soaring curved swan-neck Half-Uncial `d` (rising steeply up-left with an open crest so it reads instantly as `d` without resembling `∂`);
  - flat-roofed closed-eye open-scroll `g` (proud Andersen papercut roof + clear enclosed upper bowl + sweeping open lower tail; `ss03` single-story Uncial `g`);
  - wide-eaves curved-back Uncial `E` with a bold center tongue; spire-topped curved-belly `t` beneath an arched Nordic roof bar; doorway-curved `h`;
  - open double-arch castle Uncial `M`, curved-leg `A`, stone-bridge arched `H`, Tivoli-eaves `T`, Andersen papercut beaks and sweeping feet on `b f h i k l m n p q r u F L U`;
  - sparkling 4-point Nordic North Star dots (`i j . : ; ! ?`, `ellipsis`, diacritics), 4-point North Star `*` and `0` (`ss01` / `zero` slashed, `ss02` sculpted fairy-tale crescent moon);
  - **Italic (`−11.5°`):** single-story Uncial `a`, descending storybook crook `f`, leaning swan-neck `d` and flat-roofed `g`.
- **Borrowed:** `& @ π` are the drawings of Paris, `&` and `@` with thin strokes of 58 / 70 so that they do not fade beside the letters; `§` has the pearls of Paris. `ß` is Copenhagen's own, and the ring of `Å` rests on the A.
- **What the tests hold** (`tests/test_copenhagen_glyphs.py`): the rows of pixels, every letter in one piece, no elbow in any curve, the feet of `m` apart, and an open ring in `å`.

### Letters Beyond ASCII
Until 2026-12-30 all six members lacked `Æ æ Œ œ ẞ £ ¿ Ð ð Þ þ` and a good hundred others. Every member now draws them in its own hand, and no older glyph moved by a point. The author approved `Æ æ Œ œ ẞ £ ¿` from mock-ups at 13 pt, so they are settled like every other form: refine them, do not redraw them. All of them stand on `specimen/renders/<member>_latin_letters.png`.

- **What is covered:** Latin-1; Latin Extended-A except `Ĳ ĳ ĸ Ŀ ŀ ŉ ſ`; `Ș ș Ț ț` with a comma, for Romanian; the tones of Pinyin; the accents of Welsh; `ẞ`; and the signs `„ ‚ ‹ › † ‡ • ‰ ™`. `Ð` and `Đ` are one glyph, and so are `µ` (U+00B5) and `μ` (U+03BC).
- **Two letters in one cell.** `Æ æ Œ œ` are not two letters pushed together. The stroke in the middle belongs to both, and the strokes are thinner than elsewhere (`THIN` in each `latin.py`, whose docstrings say what every letter is made of).
- **The `æ` of every italic has an `a` with two stories,** although the `a` beside it has one. The author chose it: with a one-story `a` it reads as `œ`.
- **`ẞ` never closes.** From the end of its roof a stroke runs back to the waist, and the bowl below stays open. Closed, it is a `B`.
- **Signs are put together from the member's own letters and figures** (`glyphs/signs.py`): `¹ ² ³ ¼ ½ ¾ ª º © ® ‰ ¢ ¥ ¡ „ ‚`. What shrinks is drawn heavier first, so that its strokes keep their thickness. The strokes of `† ‡` follow the member (`Cross` in its `assemble.py`).
- **Marks:** the comma below is a small copy of the member's own comma, and on `ģ` it stands upside down. `ľ Ľ ť` carry a stroke beside the stem, `ĥ` has its circumflex over the arch, and `ĺ` is a shorter `l`.
- **No new mark rises above 876** (`ROOF` in `glyphs/signs.py`): one that would is pressed flat. The older capitals in `LOFTY` stay as they were. In the Bold styles of Prague and Copenhagen their marks reach up to 886. That does no harm, as it is `À` that macOS measures.
- **To add another letter:** `DIACRITIC_SPECS` or `OWN_LETTERS` in `latin_ext.py`, or `SIGNS` in `signs.py`, and `PIECES` in `tests/test_latin_letters.py`. Then prove with `scripts/compare_fonts.py` that nothing old has moved (see section 4).

### Technical Engineering Rules (Not Aesthetic Handcuffs)
- **Design freedom first:** Each city member owns its own visual genre, skeleton, cell width (`StyleConfig.advance`), sidebearings, narrow-letter widths, contrast, and CJK pairing. Earlier homogenizing rules (forcing every member to `advance = 600`, `LSB/RSB >= 30`, `|LSB - RSB| <= 36`, narrow letters `>= 380`, `g/a` ratio in `[0.85, 1.20]`, or a shared serif contrast ladder) were intentionally **removed** on 2026-12-29 so new cities do not converge into lookalikes.
- **Design space vs Compiled UPM:**
  - All glyph builders author in **1000 UPM** coordinates (`ascender = 880`, `descender = -240`, with member-specific `advance`, `cap_height`, `x_height`, `asc_height`, `desc_depth`).
  - `builder.py` compiles at **`UPM_SCALE = 2` → `2000 UPM`** (`advance * 2` halfwidth and `advance * 4` fullwidth CJK, `ascender = 1760`, `descender = -480`) for 2× finer HiDPI TrueType curve resolution.
  - Shared symbol modules (`glyphs/`) stretch wide symbols by `k = s.advance / 600`, and `merger.py` scales Nerd Font icons and 2:1 CJK to `StyleConfig.advance` automatically.
- **No accent may rise above the ascender line (880)** unless intended: CoreText increases terminal line-height by ~20% as soon as `À` exceeds `hhea.ascent`. `CEILING` in `glyphs/marks.py` holds the marks of London, Paris, Milan and Copenhagen at 876, and `ROOF` in `glyphs/signs.py` every mark added since 2026-12-30.
- **Clean outlines & HiDPI curve quality:**
  - Curves stay true cubics (`edges.py`, `nodes.py`, or analytical arcs/Schneider cubic fitting in `drawing.py`), compiled with `Cu2QuPen(RoundingPen(TTGlyphPen), max_err=0.45)` — no polyline facets.
  - **A stem and the curve it turns into are one outline.** Two outlines that only just meet come apart on screen. Where a stroke does grow out of a stem, start it well inside.
  - **Clean borders.** The letters of London, Paris, Milan and Copenhagen are put together from strokes that run into each other. `weld.py` melts these into the border of the ink before a font is compiled (`WELDED` in `builder.py`): one outline around the ink, one around every white, each curve cut exactly where another stroke takes over. Where outlines overlap, an edge comes out too dark, and the flag for overlaps makes FreeType sample the whole glyph more coarsely.
  - **Two strokes that miss each other by a few units leave a step,** and at high resolution a step shows as dirt. The first London had 190 to 310 of them in every style, the first Paris 100 to 160, the first Milan 80 to 120, and each of them had an ear, a link or a pearl of `g` that floated beside its bowl. The first Copenhagen had only 3 to 7, but the tail of its `g` ran over itself and fell into three pieces. Let a stroke start well inside the one it grows out of, or end both edges in one corner (`meet` and `joined` in `nodes.py`). `tests/test_weld.py` finds straight edges under 10 units between two corners, and checks that welding changes no ink.
  - **A curve turns evenly only if its chord lies half way between the directions at its two ends.** If not, the whole turn falls into one spot, and large sizes show an elbow although every node is smooth. Enlarge a glyph after redrawing it.
  - `head.flags = 0x0003` (hmtx `lsb = xMin`, bit 3 off), `gasp = {0xFFFF: 0x000A}`, `OS/2` v4 with `USE_TYPO_METRICS` (`1 << 7`) and `panose.bProportion = 9`, `post.isFixedPitch = 1`.
  - A change to shared code that moves one point of a baselined member fails `tests/test_original_unchanged.py`.
- **Optical spacing** is up to the member. London, Paris, Milan and Copenhagen call `settle` (`spacing.py`), which measures the white on both sides of every letter and moves the letter up to 10 units towards the wider one: `c k r F L P` and other letters that are open on one side looked as if they stood too far left. It comes last, so draw letters centred by their outermost points. Accented letters move with their base; capitals and figures of the italic stay. The upright letters and figures of Paris move by another −11.5 / +3.8 all together (`aside`), which brings one edge of their stems close to the border between two columns of pixels at 13 pt; only `m` has a place of its own (`stay`).
- **Programming Ligatures (`calt`):**
  - Always use the **fixed-pitch `LIG` spacer technique** (one cell wide, with the artwork of an N-character ligature reaching back over the N − 1 cells before it) so `isFixedPitch = 1` and terminal cursor column alignment stay 100% intact.
  - **No sign may vanish.** Longer runs (`---`, `///`, `=======`) stay as typed (`tests/test_ligatures.py`).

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
│   ├── nodes.py                     # Outlines drawn node by node, hairlines, ribbons: what those of London, Paris, Milan and Copenhagen are made of
│   ├── clipping.py                  # Exact cuts through outlines, and where an outline crosses a level
│   ├── weld.py                      # Melts the overlapping strokes of London, Paris, Milan and Copenhagen into the border of the ink
│   ├── spacing.py                   # Moves the letters of London, Paris, Milan and Copenhagen to where the white on both sides looks alike
│   ├── drawing.py                   # GlyphCanvas, analytical arcs, bowtie cleanup, Schneider cubic fitter, PenStyle
│   ├── features.py                  # OpenType FEA generator (35+ calt ligatures, ss01-ss03, zero)
│   ├── builder.py                   # Core 2000-UPM TrueType & WOFF2 compiler (Cu2Qu, gasp, OS/2, GSUB)
│   ├── merger.py                    # Portable Nerd Font v3 & 2:1 CJK merger (Noto Sans + UKai; Source Han Serif + WenKai), donor lookup
│   ├── budapest/                    # Grand Mono Budapest: a turning round bit, handwriting italic with loops
│   │   ├── kit.py                   # Cutter: the numbers of each style, arms, rounds, arches, bowls
│   │   ├── bit.py                   # soften: rounds stroke ends and outer corners of every glyph, last of all
│   │   ├── lowercase.py             # Upright a-z, þ ð ŋ, dotless i, two-story g.ss03
│   │   ├── uppercase.py             # Upright A-Z, Þ, Ŋ
│   │   ├── digits.py                # 0-9, zero.ss01 (slashed), zero.ss02 (lozenge)
│   │   ├── punctuation.py           # ASCII punctuation that differs from the shared one
│   │   ├── italic.py                # Quill: the hand of the looped cursive; slanted capitals and figures
│   │   ├── extras.py                # Marks of the accented letters, sharp s, pi
│   │   ├── latin.py                 # æ œ Æ Œ, the capital sharp s, the pound sign
│   │   └── assemble.py              # Puts together every glyph of one Budapest style
│   ├── prague/                      # Grand Mono Prague: a chisel, italic of a broad pen
│   │   ├── kit.py                   # Chisel: the numbers of each style, wedges, flags, leaning rounds, shoulders, beaks
│   │   ├── lowercase.py             # Upright a-z, þ ð ŋ, dotless i, one-story g.ss03
│   │   ├── uppercase.py             # Upright A-Z, Þ, Ŋ
│   │   ├── digits.py                # 0-9, zero.ss01 (slashed), zero.ss02 (round dot)
│   │   ├── punctuation.py           # ASCII punctuation that differs from the shared one
│   │   ├── italic.py                # Reed: the hand of the chancery italic; slanted capitals and figures
│   │   ├── extras.py                # Sharp s, pi
│   │   ├── latin.py                 # æ œ Æ Œ, the capital sharp s, the pound sign
│   │   └── assemble.py              # Puts together every glyph of one Prague style
│   ├── london/                      # Grand Mono London: Oxford Gothic upright + Tudor Bastarda italic
│   │   ├── kit.py                   # Lancet: Westminster lancets, broken arches, 38° pillars & diamond spurs
│   │   ├── lowercase.py             # Upright a-z, þ ð ŋ, dotless i, two-story lancet g and single-story g.ss03
│   │   ├── uppercase.py             # Upright A-Z, Þ, Ŋ
│   │   ├── digits.py                # 0-9 with diamond spire 0, zero.ss01 (slashed), zero.ss02 (round dot)
│   │   ├── punctuation.py           # Gothic punctuation, sharp s, pi, diamond marks and symbols of its own
│   │   ├── italic.py                # Bastarda: pointed-almond gothic cursive (-12°); slanted capitals and figures
│   │   ├── latin.py                 # æ œ Æ Œ, the capital sharp s, the pound sign
│   │   └── assemble.py              # Puts together every glyph of one London style
│   ├── paris/                       # Grand Mono Paris: 1900 Art Nouveau upright + copperplate italic with loops
│   │   ├── kit.py                   # Atelier: corset stems, arched canopies, blossom ovals, tangent pearls, stars & copperplate helpers
│   │   ├── lowercase.py             # Upright a-z, þ ð ŋ, dotless i, one-story g.ss03
│   │   ├── uppercase.py             # Upright A-Z, Þ, Ŋ
│   │   ├── digits.py                # 0-9 with a star in the zero, zero.ss01 (slashed), zero.ss02 (pearl)
│   │   ├── punctuation.py           # ASCII punctuation, sharp s, pi, marks and symbols of its own; sturdy operators
│   │   ├── italic.py                # Copperplate: loops, pearls, hairlines; slanted capitals and figures
│   │   ├── latin.py                 # æ œ Æ Œ, the capital sharp s, the pound sign
│   │   └── assemble.py              # Puts together every glyph of one Paris style
│   ├── milan/                       # Grand Mono Milan: La Scala Silk Ribbon upright + Cancellaresca Fluida italic (-17 deg)
│   │   ├── kit.py                   # Scala: feather stems, S-wave ribbons, tilted ovals, willow-petal dots, milan_s
│   │   ├── lowercase.py             # Upright a-z, þ ð ŋ, dotless i, descending swan f, open-ribbon g & g.ss03
│   │   ├── uppercase.py             # Upright A-Z, Þ, Ŋ with S-wave horizontals and asymmetric calligraphic A
│   │   ├── digits.py                # 0-9 with willow-petal jewel 0, zero.ss01 (slashed), zero.ss02 (petal dot)
│   │   ├── punctuation.py           # Milanese willow-petal punctuation, silk starburst *, crescents, sturdy operators
│   │   ├── italic.py                # Cancellaresca: loopless -17 deg flowing Italian italic; slanted capitals and figures
│   │   ├── latin.py                 # æ œ Æ Œ, the capital sharp s, the pound sign
│   │   └── assemble.py              # Puts together every glyph of one Milan style
│   ├── copenhagen/                  # Grand Mono Copenhagen: Nordic Half-Uncial papercut upright + storybook italic (-11.5 deg)
│   │   ├── kit.py                   # UncialKit: stems with beaks, eaves and feet, rounds, arches, legs, papercut_s; North Star, crescent moon
│   │   ├── lowercase.py             # a-z, þ ð ŋ of all four styles, dotless i, flat-roofed g & g.ss03; the italic has an a and an f of its own
│   │   ├── uppercase.py             # A-Z, Þ, Ŋ of all four styles, with the castle M, the curved E and A
│   │   ├── digits.py                # 0-9 with a North Star in the zero, zero.ss01 (slashed), zero.ss02 (crescent moon)
│   │   ├── punctuation.py           # North Star dots and *, sharp s, pi, marks and symbols of its own
│   │   ├── latin.py                 # æ œ Æ Œ, the capital sharp s, the pound sign
│   │   └── assemble.py              # Puts together every glyph of one Copenhagen style
│   └── glyphs/                      # Shared by all members, unless it says otherwise
│       ├── cursive.py               # Skeleton of the italics of Budapest and Prague: build_lowercase, Hand; the slant of every member
│       ├── marks.py                 # Accents, quotes, brackets and tildes of London, Paris, Milan and Copenhagen; CEILING
│       ├── punctuation.py           # ASCII punctuation, brackets, quotes, operators, .notdef
│       ├── latin_ext.py             # The accented letters of Europe and Pinyin (DIACRITIC_SPECS), their marks, bars & symbols
│       ├── signs.py                 # Signs put together from a member's own letters and figures: ² ½ ª © ‰ † ¥ „ …; ROOF
│       ├── box_drawing.py           # Box Drawing (U+2500-257F), Block Elements (U+2580-259F), Powerline; BLEED
│       └── ligatures.py             # 35+ multi-cell fixed-pitch ligatures + LIG spacer
├── scripts/
│   ├── build.py                     # Main build CLI (unified full build or --lite for 3s Latin rebuilds)
│   ├── qa.py                        # Automated QA (fixed/dual-pitch, symmetry, CJK 2:1, NF, HarfBuzz calt)
│   ├── render_specimen.py           # Renders <member>_specimen_overview.png, _specimen_code.png, _glyph_grid.png and _latin_letters.png
│   ├── render_cn_nf_specimen.py     # Renders <member>_specimen_cn_nf.png (Chinese 2:1 + Kaiti + Nerd Font v3)
│   ├── render_zoom.py               # Large proof lines; with --member <member>_hidpi_curves_zoom.png
│   ├── compare_fonts.py             # Proves that no glyph, width, character or substitution changed between two folders of fonts
│   └── preview_styles.py            # Original 3-style aesthetic comparison generator
├── specimen/
│   ├── index.html                   # Grand Mono Budapest browser playground (uses dist/woff2/)
│   ├── prague.html                  # Grand Mono Prague specimen page (Latin from dist/woff2/, Chinese from dist/ttf/)
│   ├── fonts/                       # The first design's Regular, which prague.html compares Prague with
│   ├── previews/                    # Early aesthetic & proportion comparison sheets
│   └── renders/                     # Compiled-font visual review PNGs (overview, code, grid, latin letters, cn_nf, hidpi of each member)
├── tests/                           # pytest: rules of the letters of every member, the letters beyond ASCII, what makes each one itself, drawing tools, ligatures, QA checks, CLI, merger, outline regression
└── dist/
    ├── ttf/                         # Unified GrandMonoBudapest-*.ttf (32,855 glyphs), and Prague, London, Paris, Milan and Copenhagen (32,871 each)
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

#### Donors of Prague, London, Paris, Milan and Copenhagen
These five members take their Chinese and icons from the same six files (`SERIF_DONORS`). `src/grandmono/merger.py` looks for each one in its environment variable first, then in `donors/` (git-ignored; donor fonts are never committed), the Windows per-user and system font folders, `~/.local/share/fonts` and `~/Library/Fonts`. The build log prints the file name, version and SHA-256 of every donor it uses.

| File | Version | Environment variable |
|---|---|---|
| `SourceHanSerifSC-SemiBold.otf` | 2.003 | `GRANDMONO_SONG_REGULAR` |
| `SourceHanSerifSC-Bold.otf` | 2.003 | `GRANDMONO_SONG_BOLD` |
| `LXGWWenKai-Regular.ttf` | 1.530 | `GRANDMONO_KAI_REGULAR` |
| `LXGWWenKai-Medium.ttf` | 1.530 | `GRANDMONO_KAI_BOLD` |
| `JetBrainsMonoNerdFontMono-Regular.ttf` | Nerd Fonts 3.4.0 | `GRANDMONO_NF_REGULAR` |
| `JetBrainsMonoNerdFontMono-Bold.ttf` | Nerd Fonts 3.4.0 | `GRANDMONO_NF_BOLD` |

Downloads: `https://github.com/adobe-fonts/source-han-serif/raw/release/OTF/SimplifiedChinese/<file>` and `https://github.com/lxgw/LxgwWenKai/releases/download/v1.530/<file>`; the Nerd Font comes from the Nerd Fonts v3.4.0 release (`JetBrainsMono.zip`).

All nine environment variables: Prague, London, Paris, Milan and Copenhagen `GRANDMONO_SONG_REGULAR`, `GRANDMONO_SONG_BOLD`, `GRANDMONO_KAI_REGULAR`, `GRANDMONO_KAI_BOLD`; every member `GRANDMONO_NF_REGULAR`, `GRANDMONO_NF_BOLD`; Budapest `GRANDMONO_NOTO_MEDIUM`, `GRANDMONO_NOTO_BOLD`, `GRANDMONO_UKAI`. Until 2026-12-28 they began with `BUDAPEST_`; the old names are no longer read.

A complete `python3 scripts/build.py` (`--member all`, the default) checks the donors of all members before writing anything and stops if one is missing; build a single member with, for example, `--member budapest`. UKai stays optional for the Budapest member: without it, its Italic takes the Chinese from Noto Sans CJK SC. A font that `fc-match` offers only as a fallback for a family it does not have never counts as a donor.

---

## 4. Development, Build & QA Workflow

### Fast Iteration Loop (Latin / Ligatures / Metrics — seconds)
When tuning glyph outlines, weights, kerning/sidebearings, or ligatures, iterate on one member with a Latin-only build written **outside the repository**:
```bash
python3 scripts/build.py --member prague --lite --out-dir /tmp/gm      # or budapest, london, paris, milan, copenhagen
python3 scripts/qa.py --member prague --ttf-dir /tmp/gm/ttf
python3 scripts/render_specimen.py --member prague --ttf-dir /tmp/gm/ttf --out-dir /tmp/gm
python3 -m pytest tests
```
> `--lite` without `--out-dir` writes into `dist/` and replaces the complete all-in-one fonts there with Latin-only ones. If that happens, rebuild them complete before committing.

- **Run `python3 -m pytest tests` after every change.** `tests/test_original_unchanged.py` builds each member from the sources of its commit in `BASELINE_REFS` and from the working tree and requires every non-`name` table (all outlines, metrics, cmap, GSUB, OS/2, etc.) to match identically. After an intended change to a member, commit it, then name that commit in `BASELINE_REFS` in a second commit; the test fails in between.
- **When letters are only added,** that test fails as well, as the fonts have more glyphs. Show that nothing else changed: `python3 scripts/compare_fonts.py OLD_DIR NEW_DIR` compares every outline, width, character and substitution of two folders of fonts, Latin-only or complete. Then commit and move the baseline as above.
- A new member has no baseline until its first commit: add that commit to `BASELINE_REFS` in the next one.
- `drawing.py` with its pen styles (`PenStyle`) and stroke groups (`GlyphCanvas.strokes`), `edges.py`, `clipping.py` and `glyphs/` serve all members, `nodes.py`, `weld.py`, `spacing.py` and `glyphs/marks.py` London, Paris, Milan and Copenhagen, `build_lowercase` in `glyphs/cursive.py` only Budapest and Prague. After touching any of them, render and look at the specimens of **every member it serves**.

### Full Unified Production Build (Latin + 2:1 CJK + Nerd Font v3)
Without `--member` a command builds that style of every member, one after the other; a single process takes a few minutes per member. The four styles of a member side by side take 20 to 40 seconds:
```bash
for m in budapest prague london paris milan copenhagen; do
  for k in Regular Bold Italic BoldItalic; do python3 scripts/build.py --member $m --styles $k & done
  wait
done

python3 scripts/qa.py                                  # all 24 fonts; --member to narrow
python3 -m pytest tests
for m in budapest prague london paris milan copenhagen; do        # the sheets: specimen/renders/<member>_*.png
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

1. **Always run `python3 scripts/qa.py` and `python3 -m pytest tests` after any change.** `qa.py` audits all members (24 fonts; `--member` and `--ttf-dir` narrow it) and enforces:
   - `post.isFixedPitch == 1` & `OS/2.panose.bProportion == 9`
   - Strict advance widths of one cell, or two for fullwidth CJK: `advance * 2` and `advance * 4` of the member
   - Live HarfBuzz `calt` ligature substitution & width preservation, and runs longer than a ligature (`---`, `====`) drawn as typed
   - Nerd Font BMP + Plane-15 (`U+F02A2`) coverage & CJK `2:1` shaping ratio
   - No polyline facets (curves flattened into runs of short straight segments)
   - `À` no higher than the ascender line, or macOS spreads the lines
   - Han ideographs inside their double cell and the line
   - Italic styles: the worst overhang of slanted capitals and figures is printed, never failed
2. **Always visually inspect rendered PNGs after outline edits.** Each member has its own set, `specimen/renders/<member>_*.png`:
   - Check `glyph_grid` (individual shapes & alignment) and `latin_letters` (accents, `Æ œ ẞ Þ £`, a line in each of nineteen languages)
   - Check `specimen_code` (13–30px real coding legibility & seamless box drawing)
   - Check `specimen_cn_nf` (Chinese 2:1 grid, Kaiti italic, Nerd Font icons)
   - If modifying `edges.py`, `nodes.py`, `weld.py`, `drawing.py` or curved glyphs, render a 280px zoom test (`hidpi_curves_zoom`, from `scripts/render_zoom.py --member <member>`) to confirm zero facets, bowties, or seam cracks.
   - Compare the sheets of Prague with `specimen/prague.html`: the signature forms must all still be there.
3. **Never overwrite native Grand Mono Powerline/Box-Drawing glyphs during merging** — `inject_nerd_font` skips codepoints already present in `cmap` so native full-cell `[-480, 1760]` Powerline triangles and pills stay gap-free.
4. **Bump `__version__` in `src/grandmono/__init__.py`** when cutting a new release. All members share it.
5. **Never commit donor fonts.** They live in `donors/` (git-ignored) or wherever the environment variables point.
