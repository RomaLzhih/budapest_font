"""No ligature may swallow a sign: every cell shows the character that was typed there."""

from __future__ import annotations

from itertools import product

import pytest

from grandmono.builder import ASCII_CMAP
from grandmono.features import LIGATURE_SEQUENCES
from grandmono.metrics import MEMBERS
from helpers import STYLE_KEYS, shape

CHAR = {name: chr(cp) for cp, name in ASCII_CMAP.items()}
LIGATURES = {target: "".join(CHAR[name] for name in seq) for seq, target in LIGATURE_SEQUENCES}
SIGNS = sorted(set("".join(LIGATURES.values())))
every_member = pytest.mark.parametrize("member", list(MEMBERS))


def seen(names: list[str]) -> str:
    """The character each cell shows, "·" where it stays blank.

    A ligature is drawn over its own cell and over the LIG cells before it.
    """
    cells: list[str] = []
    for name in names:
        cells.append("·" if name == "LIG" or name in LIGATURES else CHAR[name])
        if name in LIGATURES:
            text = LIGATURES[name]
            assert cells[-len(text):] == ["·"] * len(text), f"{name} is drawn over another sign"
            cells[-len(text):] = text
    return "".join(cells)


def lost(path, words: list[str]) -> list[tuple[str, str]]:
    """(word, what is seen of it) for every word that is not shown whole. No ligature reaches over a space."""
    return [(w, s) for w, s in zip(words, seen(shape(path, " ".join(words))).split(" "), strict=True) if w != s]


@every_member
def test_every_word_of_two_to_four_signs_is_shown_whole(request, member):
    words = ["".join(w) for n in (2, 3, 4) for w in product(SIGNS, repeat=n)]
    assert len(words) == 41_356
    assert lost(request.getfixturevalue(member + "_lite")["Regular"], words) == []


@every_member
@pytest.mark.parametrize("key", STYLE_KEYS)
def test_ligatures_with_more_of_the_same_sign_around_them(request, member, key):  # <--- and <!---
    words = [t[0] * before + t + t[-1] * after for t in LIGATURES.values() for before in range(4) for after in range(4)]
    assert lost(request.getfixturevalue(member + "_lite")[key], words) == []


@every_member
@pytest.mark.parametrize("key", STYLE_KEYS)
def test_a_run_longer_than_its_ligature_stays_single_signs(request, member, key):  # ---, ///, =======
    longest = {s: max((len(t) for t in LIGATURES.values() if set(t) == {s}), default=1) for s in SIGNS}
    assert longest["-"] == 2 and longest["="] == 3
    text = " ".join(s * n for s in SIGNS for n in range(longest[s] + 1, 41))
    assert shape(request.getfixturevalue(member + "_lite")[key], text) == [ASCII_CMAP[ord(c)] for c in text]
