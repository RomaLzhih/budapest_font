"""Shared typographic metrics and style configurations for Budapest Mono.

The family has two members with a cell of their own:

- Plaque: an engraved calling card, 660 / 1000 em wide.
- Beitie: a carved roman, 600 / 1000 em wide.

Line height, box-drawing weights, underline and weight classes are the same in
both, so either one can replace the other without changing the line spacing.
The column width differs: text reflows when you switch.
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
    design: str  # which family member draws this style: "plaque" or "beitie" (see MEMBERS)

    # The cell and the heights of the letters
    advance: int
    cap_height: int
    x_height: int
    asc_height: int
    fig_height: int
    overshoot: int

    # Stroke weights
    v_stem: float      # Vertical stem thickness
    h_stem: float      # Horizontal bar thickness
    thin_stem: float   # Calligraphic upstroke of the cursive italic

    # Line weights
    hairline: float    # Box drawing light weight
    box_heavy: float   # Box drawing heavy weight
    underline_thickness: int
    strikeout_thickness: int

    # Side bearings of the wide signs (punctuation, symbols, ligatures)
    lsb: float
    rsb: float

    # Vertical metrics (UPM = 1000, line height = 1120 = 1.12 em)
    upm: int = 1000
    ascender: int = 880
    descender: int = -240
    desc_depth: int = -205

    superellipse_k: float = 0.576  # Humanist oval warmth of Beitie's rounds
    nib_angle_deg: float = 34.0    # Calligraphic nib angle for cursive italic

    underline_pos: int = -120
    strikeout_pos: int = 300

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
    def cx(self) -> float:
        return self.advance * 0.5

    @property
    def x_mid(self) -> float:
        return self.x_height * 0.5

    @property
    def op_mid(self) -> float:
        """Optical vertical center for math/coding operators (=, +, -, >, ~)."""
        return 305.0


# What both members have in common in each style.
_SHARED: dict[str, dict] = {
    "Regular": dict(
        style_name="Regular", weight_class=400, is_bold=False, is_italic=False, italic_angle=0.0,
        hairline=66.0, box_heavy=118.0, underline_thickness=64, strikeout_thickness=64,
    ),
    "Bold": dict(
        style_name="Bold", weight_class=700, is_bold=True, is_italic=False, italic_angle=0.0,
        hairline=82.0, box_heavy=148.0, underline_thickness=82, strikeout_thickness=82,
    ),
    "Italic": dict(
        style_name="Italic", weight_class=400, is_bold=False, is_italic=True, italic_angle=-11.0,
        hairline=64.0, box_heavy=118.0, underline_thickness=62, strikeout_thickness=62,
    ),
    "BoldItalic": dict(
        style_name="Bold Italic", weight_class=700, is_bold=True, is_italic=True, italic_angle=-11.0,
        hairline=80.0, box_heavy=148.0, underline_thickness=80, strikeout_thickness=80,
    ),
}


def _styles(member: str, weights: dict[str, tuple[float, float, float, float]], **cell: int) -> dict[str, StyleConfig]:
    """The four styles of a member. weights: style key -> (v_stem, h_stem, thin_stem, side bearing)."""
    name = member.title()
    return {
        key: StyleConfig(
            family_name=f"Budapest Mono {name}",
            postscript_name=f"BudapestMono{name}-{key}",
            design=member,
            v_stem=v,
            h_stem=h,
            thin_stem=thin,
            lsb=side,
            rsb=side,
            **cell,
            **_SHARED[key],
        )
        for key, (v, h, thin, side) in weights.items()
    }


# ---------------------------------------------------------------------------
# Budapest Mono Plaque. Level and upright strokes are almost the same weight:
# at 24.58 px per em (the author's terminal) the Regular's are 2.1 and 2.3 px.
# ---------------------------------------------------------------------------

PLAQUE_STYLES: dict[str, StyleConfig] = _styles(
    "plaque",
    {
        "Regular": (95.0, 86.0, 70.0, 55.0),
        "Bold": (134.0, 114.0, 92.0, 46.0),
        "Italic": (92.0, 83.0, 72.0, 55.0),
        "BoldItalic": (130.0, 110.0, 92.0, 46.0),
    },
    advance=660, cap_height=700, x_height=530, asc_height=774, fig_height=700, overshoot=12,
)

STYLES: dict[str, StyleConfig] = PLAQUE_STYLES


# ---------------------------------------------------------------------------
# Budapest Mono Beitie: the second member of the family.
#
# Font menus need a different family name for each member, because apps pick a
# font by family + weight + slant and the two members have the same weights
# and slants.
# ---------------------------------------------------------------------------

BEITIE_STYLES: dict[str, StyleConfig] = _styles(
    "beitie",
    {
        # The Regular and Italic h_stem were 62 and 60. At 24.58 px per em (the
        # author's terminal) that is 1.5 px: one solid row of pixels and one
        # half-lit row, so thin strokes looked dim and frayed next to the stems.
        # Keep thin bars (0.98 * h_stem) at 1.75 px or more at that size.
        "Regular": (96.0, 76.0, 58.0, 52.0),
        "Bold": (132.0, 88.0, 76.0, 44.0),
        "Italic": (92.0, 74.0, 57.0, 52.0),
        "BoldItalic": (126.0, 84.0, 74.0, 44.0),
    },
    advance=600, cap_height=725, x_height=560, asc_height=795, fig_height=725, overshoot=14,
)

# Family members by name. Scripts take `--member` and look their styles up here.
MEMBERS: dict[str, dict[str, StyleConfig]] = {
    "plaque": PLAQUE_STYLES,
    "beitie": BEITIE_STYLES,
}
