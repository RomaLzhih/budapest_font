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

from dataclasses import dataclass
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

    # Stroke weights (coding-tuned Viennese contrast: crisp at 12-14px AND HiDPI!)
    v_stem: float = 86.0       # Vertical stem thickness
    h_stem: float = 74.0       # Horizontal bar thickness (~86% of vertical: crisp & uniform on 1x!)
    thin_stem: float = 52.0    # Calligraphic upstroke / italic hairline
    hairline: float = 58.0     # Box drawing light weight
    box_heavy: float = 112.0   # Box drawing heavy weight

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


STYLES: dict[str, StyleConfig] = {
    "Regular": StyleConfig(
        family_name="Budapest Mono",
        style_name="Regular",
        postscript_name="BudapestMono-Regular",
        weight_class=400,
        is_bold=False,
        is_italic=False,
        italic_angle=0.0,
        v_stem=86.0,
        h_stem=74.0,
        thin_stem=52.0,
        hairline=58.0,
        box_heavy=112.0,
        lsb=52.0,
        rsb=52.0,
        lc_lsb=58.0,
        lc_rsb=58.0,
        serif_flare=46.0,
        serif_height=70.0,
        serif_tip_h=48.0,
        wedge_reach=62.0,
        underline_thickness=56,
        strikeout_thickness=56,
    ),
    "Bold": StyleConfig(
        family_name="Budapest Mono",
        style_name="Bold",
        postscript_name="BudapestMono-Bold",
        weight_class=700,
        is_bold=True,
        is_italic=False,
        italic_angle=0.0,
        v_stem=124.0,
        h_stem=106.0,
        thin_stem=72.0,
        hairline=76.0,
        box_heavy=144.0,
        lsb=42.0,
        rsb=42.0,
        lc_lsb=46.0,
        lc_rsb=46.0,
        serif_flare=48.0,
        serif_height=82.0,
        serif_tip_h=62.0,
        wedge_reach=62.0,
        underline_thickness=76,
        strikeout_thickness=76,
    ),
    "Italic": StyleConfig(
        family_name="Budapest Mono",
        style_name="Italic",
        postscript_name="BudapestMono-Italic",
        weight_class=400,
        is_bold=False,
        is_italic=True,
        italic_angle=-11.0,
        v_stem=82.0,
        h_stem=68.0,
        thin_stem=50.0,
        hairline=56.0,
        box_heavy=112.0,
        lsb=52.0,
        rsb=52.0,
        lc_lsb=58.0,
        lc_rsb=58.0,
        serif_flare=44.0,
        serif_height=68.0,
        serif_tip_h=46.0,
        wedge_reach=60.0,
        underline_thickness=54,
        strikeout_thickness=54,
    ),
    "BoldItalic": StyleConfig(
        family_name="Budapest Mono",
        style_name="Bold Italic",
        postscript_name="BudapestMono-BoldItalic",
        weight_class=700,
        is_bold=True,
        is_italic=True,
        italic_angle=-11.0,
        v_stem=118.0,
        h_stem=96.0,
        thin_stem=70.0,
        hairline=74.0,
        box_heavy=144.0,
        lsb=42.0,
        rsb=42.0,
        lc_lsb=46.0,
        lc_rsb=46.0,
        serif_flare=46.0,
        serif_height=78.0,
        serif_tip_h=60.0,
        wedge_reach=60.0,
        underline_thickness=74,
        strikeout_thickness=74,
    ),
}
