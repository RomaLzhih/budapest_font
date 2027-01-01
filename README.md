# Grand Mono

A family of monospaced coding typefaces inspired by *The Grand Budapest Hotel* — every member pairs an **upright with a character of its own** with a **true italic**, on strict fixed-pitch metrics at `2000 UPM`, with built-in **2:1 Chinese (CJK)** support, **10,380+ Nerd Font v3 icons**, and **35+ OpenType programming ligatures** all inside one unified family.

The family has six members with six characters, each named after the city its style brings to mind. They share the grid, the build, QA and the version number, and install side by side:

- **Grand Mono Budapest** (布达佩斯): cut with a turning round bit, like the number plate on a hotel door. Even strokes with round ends, round dots, squarish rounds, no serifs, a handwriting italic with loops, Noto Sans CJK SC and AR PL UKai Chinese.
- **Grand Mono Prague** (布拉格): cut with a chisel, like an inscription in stone. Thick and thin strokes, wedge serifs, rounds that lean to the left, lozenge dots, an italic written with a broad pen, Source Han Serif SC and LXGW WenKai Chinese. See [Grand Mono Prague](#grand-mono-prague).
- **Grand Mono London** (伦敦): a British gentleman in Oxford Gothic style. Westminster pointed lancet arches, broken-arch shoulders, 38° broad-nib diamond spurs, a slanted gothic crossbar on `e`, a vertical diamond spire in `0`, a Tudor Bastarda gothic cursive italic without loops, the same Chinese as Prague. See [Grand Mono London](#grand-mono-london).
- **Grand Mono Paris** (巴黎): a French lady in 1900 Art Nouveau / Belle Époque style. Corset-waisted stems flaring into concave floral serifs, Paris Métro arched canopies, Eiffel-tower `A`, high-waisted blossom ovals and pearls, a 4-point star in `0`, paired with a copperplate italic with loops above and below the line, and the same Chinese as Prague. See [Grand Mono Paris](#grand-mono-paris).
- **Grand Mono Milan** (米兰): Milan Fashion Week / La Scala Silk Ribbon. The lightest, most ethereal stems in the family (`86/34`), wind-blown feather wings and lifted silk flicks, sinuous S-wave silk-ribbon horizontals (`T E F H L Z e f t 2 5 7`), descending swan-stem `f`, forward-leaning willow-petal dots and `0` jewel, paired with a loopless `-17°` flowing Italian italic, and the same Chinese as Paris. See [Grand Mono Milan](#grand-mono-milan).
- **Grand Mono Copenhagen** (哥本哈根): Hans Christian Andersen fairy tales in Nordic Half-Uncial & papercut style. Soaring curved swan-neck `d`, flat-roofed closed-eye open-scroll `g`, wide-eaves curved-back `E`, spire-topped curved `t`, doorway-curved `h`, double-arch castle `M`, sparkling 4-point North Star dots & `0` (`ss02` crescent moon), paired with a `-11.5°` fairy-tale italic and the same Chinese as Prague. See [Grand Mono Copenhagen](#grand-mono-copenhagen).

Font menus list them as six fonts, because programs pick a font by name, weight and slant. Until December 2026 the family was called Budapest Mono and had two members, *Plaque* (now Budapest) and *Beitie* (now Prague): see [Updating from Budapest Mono](#updating-from-budapest-mono).

![Grand Mono Budapest Overview](specimen/renders/budapest_specimen_overview.png)
![Grand Mono Budapest Code & Terminal TUI](specimen/renders/budapest_specimen_code.png)
![Grand Mono Budapest Chinese & Nerd Font](specimen/renders/budapest_specimen_cn_nf.png)

## Family Files

Each member has 4 styles, and every style includes **the Latin letters of Europe and Pinyin + 21,890+ Chinese CJK (2:1) + 10,380+ Nerd Font v3 icons + Box Drawing + 35+ Ligatures** by default. Font menus show each member under its own name. How much contrast a member has decides where it looks best:

| Member | Level strokes, of the upright ones | Made for |
|---|---|---|
| **Budapest** | 91% | any screen, from 100% scaling up |
| **Prague** | 76% | 150% scaling and more |
| **London** | 59% | 150% scaling and more |
| **Paris** | 57% | 150% scaling and more |
| **Milan** | 40% *(lightest stems, 86u)* | 200% scaling (Retina, 4K) and large sizes |
| **Copenhagen** | 71% | 150% scaling and more (velvety storybook weight) |

The files:

| Style | Weight | Desktop / Terminal (`.ttf`) | Web Lite (`.woff2`) |
|---|---|---|---|
| **Grand Mono Budapest Regular** *(menu: `Grand Mono Budapest`)* | 400 | `dist/ttf/GrandMonoBudapest-Regular.ttf` | `dist/woff2/GrandMonoBudapest-Regular.woff2` |
| **Grand Mono Budapest Bold** *(menu: `Grand Mono Budapest`)* | 700 | `dist/ttf/GrandMonoBudapest-Bold.ttf` | `dist/woff2/GrandMonoBudapest-Bold.woff2` |
| **Grand Mono Budapest Italic** *(Cursive + 楷体; menu: `Grand Mono Budapest`)* | 400 | `dist/ttf/GrandMonoBudapest-Italic.ttf` | `dist/woff2/GrandMonoBudapest-Italic.woff2` |
| **Grand Mono Budapest Bold Italic** *(Cursive; menu: `Grand Mono Budapest`)* | 700 | `dist/ttf/GrandMonoBudapest-BoldItalic.ttf` | `dist/woff2/GrandMonoBudapest-BoldItalic.woff2` |
| **Grand Mono Prague Regular** *(menu: `Grand Mono Prague`)* | 400 | `dist/ttf/GrandMonoPrague-Regular.ttf` | `dist/woff2/GrandMonoPrague-Regular.woff2` |
| **Grand Mono Prague Bold** *(menu: `Grand Mono Prague`)* | 700 | `dist/ttf/GrandMonoPrague-Bold.ttf` | `dist/woff2/GrandMonoPrague-Bold.woff2` |
| **Grand Mono Prague Italic** *(Cursive + 霞鹜文楷; menu: `Grand Mono Prague`)* | 400 | `dist/ttf/GrandMonoPrague-Italic.ttf` | `dist/woff2/GrandMonoPrague-Italic.woff2` |
| **Grand Mono Prague Bold Italic** *(Cursive + 霞鹜文楷; menu: `Grand Mono Prague`)* | 700 | `dist/ttf/GrandMonoPrague-BoldItalic.ttf` | `dist/woff2/GrandMonoPrague-BoldItalic.woff2` |
| **Grand Mono London Regular** *(menu: `Grand Mono London`)* | 400 | `dist/ttf/GrandMonoLondon-Regular.ttf` | `dist/woff2/GrandMonoLondon-Regular.woff2` |
| **Grand Mono London Bold** *(menu: `Grand Mono London`)* | 700 | `dist/ttf/GrandMonoLondon-Bold.ttf` | `dist/woff2/GrandMonoLondon-Bold.woff2` |
| **Grand Mono London Italic** *(Bastarda gothic italic + 霞鹜文楷; menu: `Grand Mono London`)* | 400 | `dist/ttf/GrandMonoLondon-Italic.ttf` | `dist/woff2/GrandMonoLondon-Italic.woff2` |
| **Grand Mono London Bold Italic** *(Bastarda gothic italic + 霞鹜文楷; menu: `Grand Mono London`)* | 700 | `dist/ttf/GrandMonoLondon-BoldItalic.ttf` | `dist/woff2/GrandMonoLondon-BoldItalic.woff2` |
| **Grand Mono Paris Regular** *(menu: `Grand Mono Paris`)* | 400 | `dist/ttf/GrandMonoParis-Regular.ttf` | `dist/woff2/GrandMonoParis-Regular.woff2` |
| **Grand Mono Paris Bold** *(menu: `Grand Mono Paris`)* | 700 | `dist/ttf/GrandMonoParis-Bold.ttf` | `dist/woff2/GrandMonoParis-Bold.woff2` |
| **Grand Mono Paris Italic** *(Copperplate + 霞鹜文楷; menu: `Grand Mono Paris`)* | 400 | `dist/ttf/GrandMonoParis-Italic.ttf` | `dist/woff2/GrandMonoParis-Italic.woff2` |
| **Grand Mono Paris Bold Italic** *(Copperplate + 霞鹜文楷; menu: `Grand Mono Paris`)* | 700 | `dist/ttf/GrandMonoParis-BoldItalic.ttf` | `dist/woff2/GrandMonoParis-BoldItalic.woff2` |
| **Grand Mono Milan Regular** *(menu: `Grand Mono Milan`)* | 400 | `dist/ttf/GrandMonoMilan-Regular.ttf` | `dist/woff2/GrandMonoMilan-Regular.woff2` |
| **Grand Mono Milan Bold** *(menu: `Grand Mono Milan`)* | 700 | `dist/ttf/GrandMonoMilan-Bold.ttf` | `dist/woff2/GrandMonoMilan-Bold.woff2` |
| **Grand Mono Milan Italic** *(Cancellaresca + 霞鹜文楷; menu: `Grand Mono Milan`)* | 400 | `dist/ttf/GrandMonoMilan-Italic.ttf` | `dist/woff2/GrandMonoMilan-Italic.woff2` |
| **Grand Mono Milan Bold Italic** *(Cancellaresca + 霞鹜文楷; menu: `Grand Mono Milan`)* | 700 | `dist/ttf/GrandMonoMilan-BoldItalic.ttf` | `dist/woff2/GrandMonoMilan-BoldItalic.woff2` |
| **Grand Mono Copenhagen Regular** *(menu: `Grand Mono Copenhagen`)* | 400 | `dist/ttf/GrandMonoCopenhagen-Regular.ttf` | `dist/woff2/GrandMonoCopenhagen-Regular.woff2` |
| **Grand Mono Copenhagen Bold** *(menu: `Grand Mono Copenhagen`)* | 700 | `dist/ttf/GrandMonoCopenhagen-Bold.ttf` | `dist/woff2/GrandMonoCopenhagen-Bold.woff2` |
| **Grand Mono Copenhagen Italic** *(Fairy-Tale Uncial + 霞鹜文楷; menu: `Grand Mono Copenhagen`)* | 400 | `dist/ttf/GrandMonoCopenhagen-Italic.ttf` | `dist/woff2/GrandMonoCopenhagen-Italic.woff2` |
| **Grand Mono Copenhagen Bold Italic** *(Fairy-Tale Uncial + 霞鹜文楷; menu: `Grand Mono Copenhagen`)* | 700 | `dist/ttf/GrandMonoCopenhagen-BoldItalic.ttf` | `dist/woff2/GrandMonoCopenhagen-BoldItalic.woff2` |

## Highlights

- **Round-Bit Upright (Budapest):** Letters as a machine cuts them into a number plate: strokes of almost even weight that hold up on standard 1x terminals and 4K/Retina displays, round ends and dots, rounds that lean towards a square, narrow letters widened to match the round ones (`i/l/r/t/f` with `a/g/e/o/n`), a one-story `g`, and unambiguous `0 / O / 1 / l / I`.
- **True Cursive Handwriting Italic + Kaiti (`文鼎楷体`) Chinese (Budapest):** Cursive English lowercase with looped ascenders, paired with handwritten Kaiti Chinese comments, while upright Regular & Bold use crisp **Noto Sans CJK SC** (`思源黑体`) strictly at **2:1** fullwidth (`2400` CJK = `2 × 1200` Latin).
- **Latin Letters for Europe:** 260+ letters and signs beyond ASCII, which every member draws in its own hand: `Æ æ Œ œ ẞ Ð ð Þ þ Ŋ ŋ Ș Ț £ ¿`, the accents from Icelandic to Turkish, the tones of Pinyin, and signs such as `½ ² ª µ © ™ † ‰`. Each member has a sheet of them: [Budapest](specimen/renders/budapest_latin_letters.png), [Prague](specimen/renders/prague_latin_letters.png), [London](specimen/renders/london_latin_letters.png), [Paris](specimen/renders/paris_latin_letters.png), [Milan](specimen/renders/milan_latin_letters.png), [Copenhagen](specimen/renders/copenhagen_latin_letters.png).
- **Full Nerd Font v3 Built-In:** 10,380+ official Nerd Font icons (Devicons, Seti-UI, Font Awesome, Codicons, Octicons, Material Design Icons in supplementary plane, Powerline Extra, Weather, IEC Power) centered cleanly inside one cell.
- **HiDPI-Ready Smooth Curves:** Compiled at `2000 UPM`. Letters are drawn as outlines, one cubic from node to node, so curves have few points and no facets; tight `Cu2Qu` (`max_err=0.45`) and TrueType `gasp` symmetric smoothing do the rest.
- **Strict Fixed-Pitch Programming Ligatures (`calt`):**
  `->`, `<-`, `<->`, `=>`, `<=`, `<=>`, `-->`, `<--`, `==>`, `<==`, `~>`, `==`, `===`, `!=`, `!==`, `>=`, `<>`, `|>`, `<|`, `>>`, `<<`, `:=`, `::`, `:::`, `&&`, `||`, `??`, `?.`, `++`, `--`, `**`, `//`, `/*`, `*/`, `<!--`, `..`, `...`, `..=`. Longer runs of one sign (`---`, `///`, `=======`) stay as typed.
- **OpenType Stylistic Sets:** `ss01` / `zero` give a slashed zero, `ss02` another zero, `ss03` another `g`. Which ones depends on the member: see [Stylistic Sets](#stylistic-sets).

## Grand Mono Prague

**Carved in stone, written in ink.** The upright is drawn as if cut with a chisel; the italic is written with a pen. The Chinese follows the same idea: Song (宋体), the style of woodblock carving, sits with the upright, and Kaiti (楷体), the handwritten style, sits with the italic. Its first name, Beitie (碑帖), said as much: *bei* is an inscription carved in stone, *tie* a model of written calligraphy. Cell and line height are Budapest's, so switching members moves no text.

![Grand Mono Prague Overview](specimen/renders/prague_specimen_overview.png)

**Signature forms**

- Triangular wedge serifs with flat feet, chisel-cut flat stroke ends, thick verticals against thin horizontals (`100 / 76` in Regular, where Budapest has `92 / 84`).
- Rounds that lean to the left, as a brush or a broad pen writes them, and hard shoulders where a stroke turns down.
- Lozenge dots everywhere: `i j . , : ; ! ?`, the diaeresis and the dot accent.
- `l` with a flag and a tail to the right, `1` with a nose and a wedge foot, `I` with wedges at top and bottom, so `I l 1 |` never blur together.
- `t` with a slanted cut top, `y` with a straight tail and a flat foot, a two-story `a`, and a two-story spectacle `g` with a wedge for an ear.
- `0` with a lozenge core, a flat-topped `3`, beaked arm ends on `2 5 7 E F L T Z`, a blade tail on `Q`, and legs on `K` and `R` that swell and run out to the right like a brush stroke.
- Punctuation is cut, in the italic too: sharp mitred `< > ^`, a six-cut `*`, wedge quotes, and sharp heads on the ligature arrows.
- The italic lowercase is a chancery hand: slanting flags, thin upstrokes, and heavy downstrokes that leave in a point. Nothing loops; the loops belong to Budapest and Paris.
- Box-drawing strokes reach 20 design units past the cell edge, so neighbouring cells overlap and no hairline gaps show between them.

**Made for high-DPI screens.** The wedge serifs and the thin horizontals (76% of the stems in Regular, 65% in Bold) are drawn for displays at 150% scaling or more, such as a 4K panel at 175%. At 100% scaling and 12–13 px the horizontals fall under one pixel and turn grey; **Grand Mono Budapest** is the better choice there.

**Chinese pairing** (strict 2:1, like Budapest):

| Style | Chinese |
|---|---|
| Regular | Source Han Serif SC SemiBold (思源宋体) |
| Bold | Source Han Serif SC Bold |
| Italic | LXGW WenKai Regular (霞鹜文楷), leaning 5° |
| Bold Italic | LXGW WenKai Medium, leaning 5° |

The four marks WenKai lacks fall back to upright Source Han Serif.

Open [specimen/prague.html](specimen/prague.html) in a browser for the full specimen page, with the family's first design and today's Budapest alongside.

## Grand Mono London

**Oxford stone and Tudor parchment.** 英伦绅士: Westminster Abbey lancet arches and Oxford stone crests distilled into a crisp 600-unit coding typeface (`108 / 64` in Regular), paired with a purpose-built Tudor Bastarda gothic cursive italic.

![Grand Mono London Overview](specimen/renders/london_specimen_overview.png)

**Signature forms**

- Pointed Westminster lancet octagons on rounds and bowls (`o b d p q c e a g O C G Q D B P R 0 6 8 9`) and broken-arch shoulders on `n h m u`.
- 38° beveled vertical pillars with broad-nib diamond spurs and 4-corner gothic diamond dots (`i j . , : ; ! ?`).
- A slanted rising blackletter crossbar on `e`, a peaked crossbar on `A`, a dagger tail on `Q`, and a tall vertical diamond spire inside `0`.
- A two-story lancet `g` with a diamond ear (`ss03` switches to single-story).
- The italic is a Tudor Bastarda gothic cursive at 12°: curved pointed-almond bowls, taut thin rising broken arches, swept spire ascenders without loops, a descending dagger `f`, a scythe `g`, and gothic inward beaks on `v w`.

**Tuned for sharp screens.** At 13 pt on a 2x screen the letter heights are whole pixels, every letter is one clean outline, and the diamonds of the punctuation are large enough to stay visible.

## Grand Mono Paris

**1900 Paris Belle Époque & Copperplate.** 法式贵妇: Art Nouveau elegance (`108 / 62` in Regular) — corset-waisted stems, Paris Métro arched canopies, high-waisted blossom ovals and pearls — paired with a double-loop copperplate italic.

![Grand Mono Paris Overview](specimen/renders/paris_specimen_overview.png)

**Signature forms**

- Corset-waisted vertical stems that pinch smoothly at the waist and flare into concave floral serifs (`n h m u b d p q i l r k B D E F H I J K L P R T 1 4`).
- Sweeping Paris Métro arched canopies on `T E F H L Z 2 4 5 7`, arched crossbars on `e f t z`, and a curved Eiffel-tower `A`.
- High-waisted blossom ovals (belly at 53.5% height) and tangent-matched pearls on `a c f j r s y C G J K S E F L T 2 3 5 6 7 9 ?`, plus a pearl earring on the two-story swan-neck `g`.
- A star of four concave points in `0` and for `*` (`ss01` slashed zero, `ss02` pearl zero, `ss03` single-story `g`).
- Legs that swing out into a tail of silk on `K k R`, and a ribbon for the tail of `Q`.
- The italic is copperplate at 15°: hairlines on the way up, heavy strokes on the way down, loops on `b h k l` above the line and on `g j y z` below it.
- Operators and ligature arrows are drawn heavier than the crossbars, so code stays legible on dark themes.

**Tuned for sharp screens.** At 13 pt on a 2x screen the letter heights are whole pixels, every letter is one clean outline, and arches and crossbars are strong enough to stay bright beside the stems, so words read at first glance. At 100% scaling take **Grand Mono Budapest**.

London, Paris, Milan and Copenhagen take their Chinese from the same fonts as Prague, Song with the upright and Kaiti with the italic; it leans 5° in London, 6° in Copenhagen and 7° in Paris and Milan.

## Grand Mono Milan

**Milan Fashion Week & La Scala.** 米兰时装周: an ethereal, ultra-airy silk-ribbon typeface (`86 / 34` in Regular — the lightest upright stems in the family) with wind-blown feather wings, sinuous S-wave horizontals, and a loopless `-17°` flowing Italian italic.

![Grand Mono Milan Overview](specimen/renders/milan_specimen_overview.png)

**Signature forms**

- Asymmetric wind-blown feather stems entering with a soaring curved top-left wing and lifting off the baseline in a buoyant silk flick.
- Sinuous asymmetric S-wave silk-ribbon horizontals on `T E F H I L Z e f t v x z 2 4 5 7` — gently dipping on the left and lifting gracefully to the right.
- A descending swan-stem `f` that sweeps gracefully below the baseline even in the upright, paired with a curved asymmetric `A` and an open-ribbon two-story `g` (`ss03` single-story).
- Forward-leaning willow-petal dots (`−24°`) on `i j . , : ; ! ?` and diacritics, and a tall slanted willow-petal jewel inside `0` (`ss01` slashed zero, `ss02` willow-petal dot).
- The italic is `Cancellaresca Fluida` at `−17°` (the steepest slant in the family): soaring feather crests, buoyant upward silk flicks, sweeping swash descending `f`, and zero closed loops.

**Made for Retina and 4K.** Milan's hairlines are less than one pixel thick at 13 pt on a 2x screen, so its letter heights and wavy bars are placed on whole rows of pixels there, and every letter is one clean outline. At 100% scaling take **Grand Mono Budapest**.

## Grand Mono Copenhagen

**Hans Christian Andersen Fairy Tales & Nordic Papercut.** 哥本哈根童话: a Nordic Half-Uncial and Andersen papercut coding typeface (`98 / 70` in Regular) that brings unmistakable storybook magic to every line of code while keeping 13 pt reading effortless.

![Grand Mono Copenhagen Overview](specimen/renders/copenhagen_specimen_overview.png)

**Signature forms**

- Soaring curved swan-neck Half-Uncial `d` (rising steeply up-left with an open crest so it reads instantly as `d`), flat-roofed closed-eye open-scroll `g` (`ss03` single-story), wide-eaves curved-back Uncial `E`, spire-topped curved-belly `t` beneath an arched Nordic roof bar, and doorway-curved `h`.
- Open double-arch castle Uncial `M`, curved-leg `A`, stone-bridge arched `H`, Tivoli-eaves `T`, and crisp Andersen papercut beaks and sweeping feet.
- Sparkling 4-point Nordic North Star dots (`i j . : ; ! ?`, `ellipsis`, diacritics), 4-point North Star `*` and `0` (`ss01` slashed zero, `ss02` fairy-tale crescent moon).
- A storybook italic at `-11.5°` with a single-story `a` and an `f` whose crook descends below the line.

**Made for sharp screens.** At 13 pt on a 2x screen tops, bars and feet lie on whole rows of pixels, and every letter is one clean outline. The contrast is gentler than in London, Paris and Milan, so text stays dark and even from 150% scaling up.

## Stylistic Sets

The feature tags are shared; what they switch to depends on the member.

| Feature | Budapest | Prague | London | Paris | Milan | Copenhagen |
|---|---|---|---|---|---|---|
| default `0` | bar | lozenge | diamond spire | star | willow-petal jewel | North Star |
| `ss01` / `zero` | slashed zero | slashed zero | slashed zero | slashed zero | slashed zero | slashed zero |
| `ss02` | Art Deco diamond zero | round-dot zero | round-dot zero | pearl zero | willow-petal dot zero | crescent moon zero |
| `ss03` | two-story `g` (default: single-story) | single-story `g` (default: two-story) | single-story `g` (default: two-story) | single-story `g` (default: two-story) | single-story `g` (default: two-story) | single-story `g` (default: flat-roofed Half-Uncial) |

## Installation

### Linux

```bash
mkdir -p ~/.local/share/fonts/grand-mono
cp dist/ttf/*.ttf ~/.local/share/fonts/grand-mono/
fc-cache -fv
```

This installs all six members. To install only one, copy its files, for example `dist/ttf/GrandMonoParis-*.ttf`.

### Updating from Budapest Mono

The fonts have new names, so programs do not find them by themselves:

1. Install the new files and delete the old ones, `BudapestMonoPlaque-*.ttf` and `BudapestMonoBeitie-*.ttf` (on Linux the folder `~/.local/share/fonts/budapest-mono`).
2. In the settings of terminals and editors, change `Budapest Mono Plaque` to `Grand Mono Budapest` and `Budapest Mono Beitie` to `Grand Mono Prague`.

### VS Code (`settings.json`)

Put the member you like in the place of `Grand Mono Budapest`:

```json
{
  "editor.fontFamily": "'Grand Mono Budapest', monospace",
  "editor.fontLigatures": "'calt' 1"
}
```

Enable optional stylistic sets (e.g. slashed zero + the other `g`):

```json
{
  "editor.fontLigatures": "'calt' 1, 'ss01' 1, 'ss03' 1"
}
```

## Build from Source

Requires Python 3.10+ with `fonttools`, `brotli`, and `pillow` (plus `pytest` and `uharfbuzz` for the tests):

```bash
python3 scripts/build.py                          # Build all six members complete (Latin + CJK + NF); needs every donor
python3 scripts/build.py --member prague          # Build one member: budapest, prague, london, paris, milan, copenhagen or all (default)
python3 scripts/build.py --member prague --lite --out-dir /tmp/gm  # Fast Latin-only build outside dist/ for glyph iteration
python3 scripts/qa.py                             # Run full QA on all 24 fonts (fixed-pitch, CJK 2:1, NF, calt, facets)
python3 -m pytest tests                           # Unit tests, plus a check that the glyphs and metrics of finished members have not moved
python3 scripts/compare_fonts.py OLD_DIR NEW_DIR  # Prove that no glyph, width or character changed between two folders of fonts
python3 scripts/render_specimen.py                # Render Budapest specimens (--member paris for those of Paris)
python3 scripts/render_cn_nf_specimen.py          # Render bilingual Chinese + Nerd Font specimen (--member paris)
```

`--out-dir` writes `<dir>/ttf` and `<dir>/woff2` instead of `dist/`. Without it, `--lite` replaces the complete fonts in `dist/` with Latin-only ones.

A complete build takes its Chinese and icon glyphs from donor fonts, which are never committed. Put them in `donors/` (git-ignored) or in a system or user font folder, or point the environment variables at them. Budapest's donors are listed in [AGENTS.md](AGENTS.md); Prague, London, Paris, Milan and Copenhagen share these six:

| Donor file | Used for | Environment variable |
|---|---|---|
| `SourceHanSerifSC-SemiBold.otf` | Regular Chinese | `GRANDMONO_SONG_REGULAR` |
| `SourceHanSerifSC-Bold.otf` | Bold Chinese | `GRANDMONO_SONG_BOLD` |
| `LXGWWenKai-Regular.ttf` | Italic Chinese | `GRANDMONO_KAI_REGULAR` |
| `LXGWWenKai-Medium.ttf` | Bold Italic Chinese | `GRANDMONO_KAI_BOLD` |
| `JetBrainsMonoNerdFontMono-Regular.ttf` | Regular and Italic icons | `GRANDMONO_NF_REGULAR` |
| `JetBrainsMonoNerdFontMono-Bold.ttf` | Bold and Bold Italic icons | `GRANDMONO_NF_BOLD` |

Source Han Serif 2.003 comes from [adobe-fonts/source-han-serif](https://github.com/adobe-fonts/source-han-serif) (`OTF/SimplifiedChinese`), LXGW WenKai 1.530 from [lxgw/LxgwWenKai](https://github.com/lxgw/LxgwWenKai/releases), and JetBrainsMono Nerd Font Mono from the [Nerd Fonts](https://github.com/ryanoasis/nerd-fonts/releases) 3.4.0 release. The build prints the file name, version and SHA-256 of every donor it uses.

Open [specimen/index.html](specimen/index.html) in a browser to test live typing and OpenType features.

## Credits & Licensing

- Latin, symbols, box drawing, and ligature outlines of every member: Grand Mono Project.
- The icons and the Chinese of Grand Mono Budapest incorporate glyphs from **Nerd Fonts** (MIT / SIL OFL), **Noto Sans CJK SC** (SIL OFL 1.1), and **AR PL UKai CN** (Arphic Public License).
- Grand Mono Prague, London, Paris, Milan and Copenhagen take their Chinese from **Source Han Serif SC** (思源宋体, SIL OFL 1.1) and **LXGW WenKai** (霞鹜文楷, SIL OFL 1.1), and their icons from **Nerd Fonts** (MIT / SIL OFL).
