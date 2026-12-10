"""scripts/build.py: member selection, the output folder, and the donor check before writing."""

from __future__ import annotations

import pytest

import build
from budapest.merger import DonorNotFound
from helpers import ROOT


def _dist_snapshot():
    return {p: (p.stat().st_size, p.stat().st_mtime_ns) for p in (ROOT / "dist").rglob("*") if p.is_file()}


def test_out_dir_leaves_dist_alone(tmp_path):  # Review Focus 2
    before = _dist_snapshot()
    build.main(["--member", "beitie", "--lite", "--styles", "Regular", "--out-dir", str(tmp_path)])
    assert (tmp_path / "ttf" / "BudapestMonoBeitie-Regular.ttf").exists()
    assert (tmp_path / "woff2" / "BudapestMonoBeitie-Regular.woff2").exists()
    assert _dist_snapshot() == before


def test_missing_donors_stop_before_writing(tmp_path, monkeypatch):  # Review Focus 3
    def boom(member):
        raise DonorNotFound("BUDAPEST_SONG_REGULAR: SourceHanSerifSC-SemiBold.otf not found")

    monkeypatch.setattr("budapest.merger.check_donors", boom)
    with pytest.raises(SystemExit) as e:
        build.main(["--member", "all", "--out-dir", str(tmp_path / "o")])
    assert e.value.code == 2 and not (tmp_path / "o").exists()
