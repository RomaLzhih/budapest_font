"""pytest configuration: import paths and the session-wide font builds."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for _p in (ROOT / "tests", ROOT / "scripts", ROOT / "src"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import pytest  # noqa: E402

from helpers import build_lite  # noqa: E402


@pytest.fixture(scope="session")
def plaque_lite(tmp_path_factory) -> dict:
    """The Plaque member's four Latin-only fonts, built once from the working tree."""
    return build_lite("plaque", tmp_path_factory.mktemp("plaque_lite"))


@pytest.fixture(scope="session")
def original_lite(plaque_lite) -> dict:
    """Backwards-compatible alias for plaque_lite."""
    return plaque_lite


@pytest.fixture(scope="session")
def beitie_lite(tmp_path_factory) -> dict:
    """The Beitie member's four Latin-only fonts, built once from the working tree."""
    return build_lite("beitie", tmp_path_factory.mktemp("beitie_lite"))
