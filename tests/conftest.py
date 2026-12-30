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
def budapest_lite(tmp_path_factory) -> dict:
    """The Budapest member's four Latin-only fonts, built once from the working tree."""
    return build_lite("budapest", tmp_path_factory.mktemp("budapest_lite"))


@pytest.fixture(scope="session")
def prague_lite(tmp_path_factory) -> dict:
    """The Prague member's four Latin-only fonts, built once from the working tree."""
    return build_lite("prague", tmp_path_factory.mktemp("prague_lite"))


@pytest.fixture(scope="session")
def london_lite(tmp_path_factory) -> dict:
    """The London member's four Latin-only fonts, built once from the working tree."""
    return build_lite("london", tmp_path_factory.mktemp("london_lite"))


@pytest.fixture(scope="session")
def paris_lite(tmp_path_factory) -> dict:
    """The Paris member's four Latin-only fonts, built once from the working tree."""
    return build_lite("paris", tmp_path_factory.mktemp("paris_lite"))


@pytest.fixture(scope="session")
def milan_lite(tmp_path_factory) -> dict:
    """The Milan member's four Latin-only fonts, built once from the working tree."""
    return build_lite("milan", tmp_path_factory.mktemp("milan_lite"))


@pytest.fixture(scope="session")
def copenhagen_lite(tmp_path_factory) -> dict:
    """The Copenhagen member's four Latin-only fonts, built once from the working tree."""
    return build_lite("copenhagen", tmp_path_factory.mktemp("copenhagen_lite"))
