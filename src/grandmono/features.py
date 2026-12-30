"""OpenType GSUB feature definitions (calt programming ligatures & ss01-ss03)."""

from __future__ import annotations

# Ordered longest-first so multi-character sequences win cleanly over prefixes!
LIGATURE_SEQUENCES: list[tuple[tuple[str, ...], str]] = [
    # 4-char
    (("less", "exclam", "hyphen", "hyphen"), "less_exclam_hyphen_hyphen.liga"),
    # 3-char
    (("equal", "equal", "equal"), "equal_equal_equal.liga"),
    (("exclam", "equal", "equal"), "exclam_equal_equal.liga"),
    (("hyphen", "hyphen", "greater"), "hyphen_hyphen_greater.liga"),
    (("less", "hyphen", "hyphen"), "less_hyphen_hyphen.liga"),
    (("equal", "equal", "greater"), "equal_equal_greater.liga"),
    (("less", "equal", "equal"), "less_equal_equal.liga"),
    (("less", "hyphen", "greater"), "less_hyphen_greater.liga"),
    (("less", "equal", "greater"), "less_equal_greater.liga"),
    (("colon", "colon", "colon"), "colon_colon_colon.liga"),
    (("period", "period", "period"), "period_period_period.liga"),
    (("period", "period", "equal"), "period_period_equal.liga"),
    # 2-char
    (("hyphen", "greater"), "hyphen_greater.liga"),
    (("less", "hyphen"), "less_hyphen.liga"),
    (("equal", "greater"), "equal_greater.liga"),
    (("asciitilde", "greater"), "asciitilde_greater.liga"),
    (("equal", "equal"), "equal_equal.liga"),
    (("exclam", "equal"), "exclam_equal.liga"),
    (("less", "equal"), "less_equal.liga"),
    (("greater", "equal"), "greater_equal.liga"),
    (("less", "greater"), "less_greater.liga"),
    (("bar", "greater"), "bar_greater.liga"),
    (("less", "bar"), "less_bar.liga"),
    (("greater", "greater"), "greater_greater.liga"),
    (("less", "less"), "less_less.liga"),
    (("colon", "equal"), "colon_equal.liga"),
    (("colon", "colon"), "colon_colon.liga"),
    (("ampersand", "ampersand"), "ampersand_ampersand.liga"),
    (("bar", "bar"), "bar_bar.liga"),
    (("question", "question"), "question_question.liga"),
    (("question", "period"), "question_period.liga"),
    (("plus", "plus"), "plus_plus.liga"),
    (("hyphen", "hyphen"), "hyphen_hyphen.liga"),
    (("asterisk", "asterisk"), "asterisk_asterisk.liga"),
    (("slash", "slash"), "slash_slash.liga"),
    (("slash", "asterisk"), "slash_asterisk.liga"),
    (("asterisk", "slash"), "asterisk_slash.liga"),
    (("period", "period"), "period_period.liga"),
]


# UI names of the stylistic sets whose glyphs differ between the family members.
_SS02_NAMES: dict[str, str] = {
    "budapest": "Art Deco Diamond Zero",
    "prague": "Round-Dot Zero",
    "london": "Round-Dot Zero",
    "paris": "Pearl Zero",
    "milan": "Willow-Petal Zero",
    "copenhagen": "Crescent Moon Zero",
}
_SS03_NAMES: dict[str, str] = {
    "budapest": "Two-Story g",
    "prague": "Single-Story g",
    "london": "Single-Story g",
    "paris": "Single-Story g",
    "milan": "Single-Story g",
    "copenhagen": "Single-Story g",
}


def generate_fea(design: str = "budapest") -> str:
    """Generate Adobe FEA OpenType feature code for Grand Mono.

    `design` is the family member (a key of MEMBERS); only the UI names of ss02 and ss03 depend on it.

    Uses contextual alternates (calt) with fixed-pitch LIG spacers so every
    glyph keeps the advance width of one cell.
    """
    lines: list[str] = [
        "languagesystem DFLT dflt;",
        "languagesystem latn dflt;",
        "",
    ]

    # Define one lookup per ligature sequence, longest first!
    lookup_names: list[str] = []
    for idx, (seq, target) in enumerate(LIGATURE_SEQUENCES):
        lname = f"liga_{idx:02d}_{target.replace('.', '_')}"
        lookup_names.append(lname)
        n = len(seq)
        lines.append(f"lookup {lname} {{")

        # A longer run of one sign (--- in a diff, /// before a doc comment) stays as typed. Every
        # position in it needs a rule: once a glyph is LIG, those after it no longer see the run.
        if len(set(seq)) == 1:
            g = seq[0]
            for i in range(n + 1):
                lines.append("    ignore sub " + " ".join([g] * i + [g + "'"] + [g] * (n - i)) + ";")

        # The last glyph becomes the ligature and those before it LIG. The rule of the last glyph
        # comes first, or the second hyphen of <--- would count as the first one again.
        for i in reversed(range(n)):
            context = ["LIG"] * i + [seq[i] + "'"] + list(seq[i + 1:])
            lines.append(f"    sub {' '.join(context)} by {target if i == n - 1 else 'LIG'};")

        lines.append(f"}} {lname};")
        lines.append("")

    # Wire all ligature lookups into calt (active by default in code editors & HarfBuzz!)
    lines.append("feature calt {")
    for lname in lookup_names:
        lines.append(f"    lookup {lname};")
    lines.append("} calt;")
    lines.append("")

    # Stylistic sets
    lines.extend([
        "feature ss01 {",
        "    featureNames {",
        '        name "Slashed Zero";',
        "    };",
        "    sub zero by zero.ss01;",
        "} ss01;",
        "",
        "feature ss02 {",
        "    featureNames {",
        f'        name "{_SS02_NAMES[design]}";',
        "    };",
        "    sub zero by zero.ss02;",
        "} ss02;",
        "",
        "feature ss03 {",
        "    featureNames {",
        f'        name "{_SS03_NAMES[design]}";',
        "    };",
        "    sub g by g.ss03;",
        "} ss03;",
        "",
        "feature zero {",
        "    sub zero by zero.ss01;",
        "} zero;",
        "",
    ])

    return "\n".join(lines)
