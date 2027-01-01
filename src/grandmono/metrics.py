"""Shared typographic metrics and style configurations for Grand Mono.

The family has six members, each named after the city its style brings to mind:

- Budapest: cut with a turning round bit, like the engraved plaque on a door.
- Prague: cut with a chisel, like an inscription in stone.
- London: Oxford Gothic upright with lancet arches and Tudor Bastarda italic.
- Paris: 1900 Art Nouveau upright with corset stems and arched canopies, and a copperplate italic.
- Milan: La Scala silk ribbon upright with wind-blown feather stems and S-wave bars, and a flowing italic.
- Copenhagen: Nordic fairy-tale Half-Uncial and Hans Christian Andersen papercut, with North Star dots and a storybook italic.

Cell (600 / 1000 em), line height, box-drawing weights, underline and weight
classes are the same in all of them, so any one can replace another without
moving the text. The cell is a value of the style all the same: read `advance`
instead of assuming 600.
"""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class StyleConfig:
    """Parameters defining one style in the Grand Mono family."""

    family_name: str
    style_name: str
    postscript_name: str
    weight_class: int  # 400 Regular, 700 Bold
    is_bold: bool
    is_italic: bool
    italic_angle: float  # negative for rightward slant, e.g. -11.0
    design: str  # which family member draws this style: a key of MEMBERS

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
    thin_stem: float   # Upstroke of the written italic (Prague; the others go by v_stem and h_stem)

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


# What all members have in common in each style.
_SHARED: dict[str, dict] = {
    "Regular": dict(
        style_name="Regular", weight_class=400, is_bold=False, is_italic=False,
        hairline=66.0, box_heavy=118.0, underline_thickness=64, strikeout_thickness=64,
    ),
    "Bold": dict(
        style_name="Bold", weight_class=700, is_bold=True, is_italic=False,
        hairline=82.0, box_heavy=148.0, underline_thickness=82, strikeout_thickness=82,
    ),
    "Italic": dict(
        style_name="Italic", weight_class=400, is_bold=False, is_italic=True,
        hairline=64.0, box_heavy=118.0, underline_thickness=62, strikeout_thickness=62,
    ),
    "BoldItalic": dict(
        style_name="Bold Italic", weight_class=700, is_bold=True, is_italic=True,
        hairline=80.0, box_heavy=148.0, underline_thickness=80, strikeout_thickness=80,
    ),
}


def _styles(member: str, weights: dict[str, tuple[float, float, float, float]], slant: float = -11.0, **cell: int) -> dict[str, StyleConfig]:
    """The four styles of a member. weights: style key -> (v_stem, h_stem, thin_stem, side bearing); slant: angle of its italics.

    Each member needs a font name of its own: apps pick a font by name + weight + slant, and all
    members have the same weights and nearly the same slants. A typographic family (name ID 16) around
    them would not do either: kitty on macOS then sees one family and gives Prague the Bold and Italic of Budapest.
    """
    name = member.title()
    return {
        key: StyleConfig(
            family_name=f"Grand Mono {name}",
            postscript_name=f"GrandMono{name}-{key}",
            design=member,
            v_stem=v,
            h_stem=h,
            thin_stem=thin,
            lsb=side,
            rsb=side,
            italic_angle=slant if _SHARED[key]["is_italic"] else 0.0,
            **cell,
            **_SHARED[key],
        )
        for key, (v, h, thin, side) in weights.items()
    }


# ---------------------------------------------------------------------------
# Grand Mono Budapest. A turning bit cuts every stroke about as wide: at
# 24.58 px per em (the author's terminal) the level and upright strokes of the
# Regular are 2.1 and 2.3 px.
# ---------------------------------------------------------------------------

BUDAPEST_STYLES: dict[str, StyleConfig] = _styles(
    "budapest",
    {
        "Regular": (92.0, 84.0, 70.0, 52.0),
        "Bold": (130.0, 112.0, 90.0, 44.0),
        "Italic": (89.0, 81.0, 72.0, 52.0),
        "BoldItalic": (126.0, 108.0, 90.0, 44.0),
    },
    advance=600, cap_height=692, x_height=538, asc_height=770, fig_height=692, overshoot=10,
)


# ---------------------------------------------------------------------------
# Grand Mono Prague. A chisel cuts thick and thin.
# ---------------------------------------------------------------------------

PRAGUE_STYLES: dict[str, StyleConfig] = _styles(
    "prague",
    {
        # The Regular and Italic h_stem were 62 and 60. At 24.58 px per em (the
        # author's terminal) that is 1.5 px: one solid row of pixels and one
        # half-lit row, so thin strokes looked dim and frayed next to the stems.
        # Keep thin bars (0.98 * h_stem) at 1.75 px or more at that size.
        "Regular": (100.0, 76.0, 58.0, 52.0),
        "Bold": (138.0, 90.0, 76.0, 44.0),
        "Italic": (92.0, 74.0, 57.0, 52.0),
        "BoldItalic": (126.0, 84.0, 74.0, 44.0),
    },
    advance=600, cap_height=700, x_height=538, asc_height=800, fig_height=700, desc_depth=-212, overshoot=12,
)


# ---------------------------------------------------------------------------
# Grand Mono London: Oxford Gothic upright and Tudor Bastarda italic.
# Architectural Westminster lancet arches and 38° diamond broad-nib cuts,
# with level strokes around 54-61% of the upright ones.
# ---------------------------------------------------------------------------

LONDON_STYLES: dict[str, StyleConfig] = _styles(
    "london",
    {
        "Regular": (108.0, 64.0, 54.0, 44.0),
        "Bold": (144.0, 78.0, 66.0, 36.0),
        "Italic": (98.0, 60.0, 50.0, 44.0),
        "BoldItalic": (134.0, 74.0, 62.0, 36.0),
    },
    slant=-12.0,
    advance=600, cap_height=731, x_height=538, asc_height=808, fig_height=731, desc_depth=-231, overshoot=14,
)


# ---------------------------------------------------------------------------
# Grand Mono Paris: 1900 Art Nouveau / Belle Époque upright with corset stems,
# arched canopies, high-waisted blossoms and pearls, paired with a double-loop
# Copperplate italic. Heights stay whole pixels at 26 px per em (13 pt Retina),
# and level strokes around 45-57% of the upright ones: thinner ones fade there.
# ---------------------------------------------------------------------------

PARIS_STYLES: dict[str, StyleConfig] = _styles(
    "paris",
    {
        "Regular": (108.0, 62.0, 40.0, 48.0),
        "Bold": (146.0, 70.0, 46.0, 40.0),
        "Italic": (100.0, 52.0, 38.0, 48.0),
        "BoldItalic": (134.0, 60.0, 44.0, 40.0),
    },
    slant=-15.0,
    advance=600, cap_height=731, x_height=538, asc_height=846, fig_height=731, desc_depth=-231, overshoot=6,
)

# ---------------------------------------------------------------------------
# Grand Mono Milan: Milan Fashion Week / La Scala Silk Ribbon. The lightest,
# most ethereal stem in the family (86:34), with wind-blown feather stems,
# sinuous S-wave silk-ribbon horizontals, descending swan f, willow-petal
# dots, and a -17 deg Cancellaresca Fluida flowing italic.
# ---------------------------------------------------------------------------

MILAN_STYLES: dict[str, StyleConfig] = _styles(
    "milan",
    {
        "Regular": (86.0, 34.0, 32.0, 48.0),
        "Bold": (118.0, 42.0, 38.0, 40.0),
        "Italic": (80.0, 32.0, 30.0, 48.0),
        "BoldItalic": (110.0, 40.0, 36.0, 40.0),
    },
    slant=-17.0,
    advance=600, cap_height=725, x_height=494, asc_height=840, fig_height=725, desc_depth=-231, overshoot=6,
)

# ---------------------------------------------------------------------------
# Grand Mono Copenhagen: Nordic fairy-tale Half-Uncial & Andersen papercut.
# Curved swan-neck d, flat-roofed closed-eye open-scroll g, wide-eaves curved
# E, spire-topped curved t, doorway-curved h, double-arch castle M, arched
# A/H/T, Andersen papercut beaks & sweeps, and sparkling North Star 0/dots.
# ---------------------------------------------------------------------------

COPENHAGEN_STYLES: dict[str, StyleConfig] = _styles(
    "copenhagen",
    {
        "Regular": (98.0, 70.0, 58.0, 54.0),
        "Bold": (132.0, 86.0, 72.0, 42.0),
        "Italic": (92.0, 66.0, 54.0, 54.0),
        "BoldItalic": (124.0, 80.0, 68.0, 42.0),
    },
    slant=-11.5,
    advance=600, cap_height=723, x_height=530, asc_height=838, fig_height=723, desc_depth=-231, overshoot=8,
)

# Family members by name. Scripts take `--member` and look their styles up here.
MEMBERS: dict[str, dict[str, StyleConfig]] = {
    "budapest": BUDAPEST_STYLES,
    "prague": PRAGUE_STYLES,
    "london": LONDON_STYLES,
    "paris": PARIS_STYLES,
    "milan": MILAN_STYLES,
    "copenhagen": COPENHAGEN_STYLES,
}
