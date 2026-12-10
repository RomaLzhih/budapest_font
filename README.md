# Budapest Mono

A monospaced coding typeface inspired by *The Grand Budapest Hotel* — pairing a **Viennese Engraved Semi-Serif** upright architecture with a **fountain-pen cursive handwriting italic**, strict `600 / 1000 em` fixed-pitch metrics, Central European Latin support, seamless terminal box drawing & Powerline glyphs, and 35+ OpenType programming ligatures.

## Family Styles

| Style | Weight | TTF | WOFF2 |
|---|---|---|---|
| **Budapest Mono Regular** | 400 | `dist/ttf/BudapestMono-Regular.ttf` | `dist/woff2/BudapestMono-Regular.woff2` |
| **Budapest Mono Bold** | 700 | `dist/ttf/BudapestMono-Bold.ttf` | `dist/woff2/BudapestMono-Bold.woff2` |
| **Budapest Mono Italic** *(Cursive)* | 400 | `dist/ttf/BudapestMono-Italic.ttf` | `dist/woff2/BudapestMono-Italic.woff2` |
| **Budapest Mono Bold Italic** *(Cursive)* | 700 | `dist/ttf/BudapestMono-BoldItalic.ttf` | `dist/woff2/BudapestMono-BoldItalic.woff2` |

## Highlights

- **Viennese Engraved Semi-Serif Upright:** Crisp stroke contrast, chiseled top-left wedge serifs (`b, d, h, i, j, k, l, m, n, p, r, u, 1`), bracketed flared terminals, classic two-story humanist `a`, full-width balanced two-story spectacle `g`, and unambiguous `0 / O / 1 / l / I` disambiguation.
- **True Cursive Handwriting Italic:** Calligraphic fountain-pen lowercase (single-story `a`, looped `b/h/k/l`, sweeping descenders `f/g/j/y`) designed to make comments, keywords, and docstrings stand out effortlessly.
- **Strict Fixed-Pitch Programming Ligatures (`calt`):** `->`, `<-`, `<->`, `=>`, `<=`, `<=>`, `-->`, `<--`, `==>`, `<==`, `~>`, `==`, `===`, `!=`, `!==`, `>=`, `<>`, `|>`, `<|`, `>>`, `<<`, `:=`, `::`, `:::`, `&&`, `||`, `??`, `?.`, `++`, `--`, `**`, `//`, `/*`, `*/`, `<!--`, `..`, `...`, `..=` — all using 600-unit spacer glyphs (`isFixedPitch = 1`).
- **OpenType Stylistic Sets:**
  - `ss01` / `zero`: Slashed zero (`0`)
  - `ss02`: Art Deco diamond-dot zero (`0`)
  - `ss03`: Single-story open-hook `g`
- **Extended Coverage:** Central European & Latin-1 diacritics (including Hungarian `ÁÉÍÓÖŐÚÜŰ áéíóöőúüű`), complete Unicode Box Drawing (`U+2500–257F`), Block Elements (`U+2580–259F`), and Powerline symbols (`U+E0A0–E0B6`).

## Build & QA

Requires Python 3.10+ with `fonttools`, `brotli`, and `pillow` (for specimen rendering):

```bash
python3 scripts/build.py            # Compile all 4 styles -> dist/ttf/ & dist/woff2/
python3 scripts/qa.py               # Verify fixed-pitch metrics, coverage & HarfBuzz calt shaping
python3 scripts/render_specimen.py  # Render high-DPI PNG review sheets -> specimen/renders/
```

## Editor Setup

### VS Code (`settings.json`)

```json
{
  "editor.fontFamily": "'Budapest Mono', monospace",
  "editor.fontLigatures": "'calt' 1"
}
```

Enable optional stylistic sets (e.g., slashed zero + single-story `g`):

```json
{
  "editor.fontLigatures": "'calt' 1, 'ss01' 1, 'ss03' 1"
}
```

### Linux Installation

```bash
mkdir -p ~/.local/share/fonts/budapest-mono
cp dist/ttf/*.ttf ~/.local/share/fonts/budapest-mono/
fc-cache -fv
```
