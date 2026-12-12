"""Shared typographic metrics and style configurations for Budapest Mono.

Aesthetic: Option 2 — Viennese Engraved Semi-Serif (Boutique Hotel Plaque)
paired with Fountain-Pen Cursive Handwriting Italic, strictly monospaced at
600 / 1000 em advance width.

v0.2 tuning:
- Generous x-height (560) and tighter sidebearings (48/52) so letters coalesce
  into smooth readable words and spaces feel crisp and intentional.
- Coding-safe Viennese stroke contrast (v=86, h=74) and solid beveled serifs
  so 11-15px terminal rendering stays dark, uniform, and crisp with zero fuzz.
"""

from dataclasses import dataclass, replace
import math


@dataclass(frozen=True)
class StyleConfig:
    """Parameters defining one style in the Budapest Mono family."""

    family_name: str
    style_name: str
    postscript_name: str
    weight_class: int  # 400 Regular, 700 Bold
    is_bold: bool
    is_italic: bool
    italic_angle: float  # negative for rightward slant, e.g. -11.0

    # Vertical metrics (UPM = 1000, line height = 1120 = 1.12 em)
    upm: int = 1000
    advance: int = 600
    ascender: int = 880
    descender: int = -240
    cap_height: int = 725
    x_height: int = 560
    asc_height: int = 795
    desc_depth: int = -205
    fig_height: int = 725
    overshoot: int = 14

    # Stroke weights (coding-tuned Viennese contrast: crisp & solid at 12-15px AND HiDPI!)
    v_stem: float = 98.0       # Vertical stem thickness (rich medium-regular presence)
    h_stem: float = 84.0       # Horizontal bar thickness (~86% of vertical)
    thin_stem: float = 60.0    # Calligraphic upstroke / italic hairline
    hairline: float = 66.0     # Box drawing light weight
    box_heavy: float = 118.0   # Box drawing heavy weight

    # Horizontal bounds inside 600-unit monospace cell (harmonized width envelope!)
    lsb: float = 52.0          # Uppercase left sidebearing -> width = 496
    rsb: float = 52.0          # Uppercase right sidebearing
    lc_lsb: float = 58.0       # Lowercase left sidebearing -> width = 484
    lc_rsb: float = 58.0       # Lowercase right sidebearing

    # Viennese Engraved Semi-Serif personality controls
    bar_ratio: float = 0.520   # Slightly poised crossbar on E, F, H, B
    superellipse_k: float = 0.576  # Refined humanist oval warmth
    serif_flare: float = 46.0  # Flared foot extension beyond stem center
    serif_height: float = 70.0 # Bracketed flare transition height
    serif_tip_h: float = 48.0  # Solid screen-crisp serif tip height (no subpixel fuzz!)
    wedge_reach: float = 62.0  # Chiseled top-left wedge serif reach
    nib_angle_deg: float = 34.0  # Calligraphic nib angle for cursive italic

    # Underline / strikeout
    underline_pos: int = -120
    underline_thickness: int = 56
    strikeout_pos: int = 300
    strikeout_thickness: int = 56

    # Which family member draws this style: "plaque" or "beitie" (see MEMBERS)
    design: str = "plaque"

    @property
    def slant_tan(self) -> float:
        return math.tan(math.radians(-self.italic_angle))

    @property
    def left(self) -> float:
        return self.lsb

    @property
    def right(self) -> float:
        return self.advance - self.rsb

    @property
    def lc_left(self) -> float:
        return self.lc_lsb

    @property
    def lc_right(self) -> float:
        return self.advance - self.lc_rsb

    @property
    def cx(self) -> float:
        return self.advance * 0.5

    @property
    def cap_mid(self) -> float:
        return self.cap_height * self.bar_ratio

    @property
    def x_mid(self) -> float:
        return self.x_height * 0.5

    @property
    def op_mid(self) -> float:
        """Optical vertical center for math/coding operators (=, +, -, >, ~)."""
        return 305.0


PLAQUE_STYLES: dict[str, StyleConfig] = {
    "Regular": StyleConfig(
        family_name="Budapest Mono Plaque",
        style_name="Regular",
        postscript_name="BudapestMonoPlaque-Regular",
        weight_class=400,
        is_bold=False,
        is_italic=False,
        italic_angle=0.0,
        v_stem=98.0,
        h_stem=84.0,
        thin_stem=60.0,
        hairline=66.0,
        box_heavy=118.0,
        lsb=52.0,
        rsb=52.0,
        lc_lsb=58.0,
        lc_rsb=58.0,
        serif_flare=46.0,
        serif_height=74.0,
        serif_tip_h=54.0,
        wedge_reach=62.0,
        underline_thickness=64,
        strikeout_thickness=64,
    ),
    "Bold": StyleConfig(
        family_name="Budapest Mono Plaque",
        style_name="Bold",
        postscript_name="BudapestMonoPlaque-Bold",
        weight_class=700,
        is_bold=True,
        is_italic=False,
        italic_angle=0.0,
        v_stem=134.0,
        h_stem=114.0,
        thin_stem=78.0,
        hairline=82.0,
        box_heavy=148.0,
        lsb=44.0,
        rsb=44.0,
        lc_lsb=48.0,
        lc_rsb=48.0,
        serif_flare=48.0,
        serif_height=84.0,
        serif_tip_h=66.0,
        wedge_reach=62.0,
        underline_thickness=82,
        strikeout_thickness=82,
    ),
    "Italic": StyleConfig(
        family_name="Budapest Mono Plaque",
        style_name="Italic",
        postscript_name="BudapestMonoPlaque-Italic",
        weight_class=400,
        is_bold=False,
        is_italic=True,
        italic_angle=-11.0,
        v_stem=94.0,
        h_stem=78.0,
        thin_stem=58.0,
        hairline=64.0,
        box_heavy=118.0,
        lsb=52.0,
        rsb=52.0,
        lc_lsb=58.0,
        lc_rsb=58.0,
        serif_flare=44.0,
        serif_height=72.0,
        serif_tip_h=52.0,
        wedge_reach=60.0,
        underline_thickness=62,
        strikeout_thickness=62,
    ),
    "BoldItalic": StyleConfig(
        family_name="Budapest Mono Plaque",
        style_name="Bold Italic",
        postscript_name="BudapestMonoPlaque-BoldItalic",
        weight_class=700,
        is_bold=True,
        is_italic=True,
        italic_angle=-11.0,
        v_stem=128.0,
        h_stem=104.0,
        thin_stem=76.0,
        hairline=80.0,
        box_heavy=148.0,
        lsb=44.0,
        rsb=44.0,
        lc_lsb=48.0,
        lc_rsb=48.0,
        serif_flare=46.0,
        serif_height=80.0,
        serif_tip_h=64.0,
        wedge_reach=60.0,
        underline_thickness=80,
        strikeout_thickness=80,
    ),
}

STYLES: dict[str, StyleConfig] = PLAQUE_STYLES


# ---------------------------------------------------------------------------
# Budapest Mono Beitie: the second member of the family.
#
# Same cell and vertical metrics as the original, so the two members can be
# swapped without changing line height or column width. Only the names, the
# stem weights and the `design` switch differ. Font menus need a different
# family name for each member, because apps pick a font by family + weight +
# slant and the two members have the same weights and slants.
# ---------------------------------------------------------------------------

_BEITIE_WEIGHTS: dict[str, tuple[float, float, float]] = {
    # style key: (v_stem, h_stem, thin_stem)
    # The Regular and Italic h_stem were 62 and 60. At 24.58 px per em (the
    # author's terminal) that is 1.5 px: one solid row of pixels and one
    # half-lit row, so thin strokes looked dim and frayed next to the stems.
    # Keep thin bars (0.98 * h_stem) at 1.75 px or more at that size.
    "Regular": (96.0, 76.0, 58.0),
    "Bold": (132.0, 88.0, 76.0),
    "Italic": (92.0, 74.0, 57.0),
    "BoldItalic": (126.0, 84.0, 74.0),
}

BEITIE_STYLES: dict[str, StyleConfig] = {
    key: replace(
        STYLES[key],
        family_name="Budapest Mono Beitie",
        postscript_name=f"BudapestMonoBeitie-{key}",
        v_stem=v,
        h_stem=h,
        thin_stem=thin,
        design="beitie",
    )
    for key, (v, h, thin) in _BEITIE_WEIGHTS.items()
}

# Family members by name. Scripts take `--member` and look their styles up here.
MEMBERS: dict[str, dict[str, StyleConfig]] = {
    "plaque": PLAQUE_STYLES,
    "beitie": BEITIE_STYLES,
}
