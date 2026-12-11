"""Budapest Mono Plaque outlines and metrics must not drift from the original baseline.

Builds the Plaque member's Latin-only fonts twice with the same Python
environment: once from the sources of BASELINE_REF (originally named Budapest
Mono), once from the working tree (named Budapest Mono Plaque). Every font
table except `name` and `head.checkSumAdjustment` must be byte-identical.
"""

from __future__ import annotations

import io
import shutil
import subprocess
import tarfile

import pytest
from fontTools.ttLib import TTFont

from helpers import ROOT, STYLE_KEYS, build_lite

# The last commit before the Beitie member was added. Move it only when the
# Plaque design's outlines or metrics are changed on purpose.
BASELINE_REF = "4e494eb84995e6d80b1529bba990bfa42150d5e2"


def _git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True)


def test_plaque_outlines_and_metrics_match_baseline(plaque_lite, tmp_path):
    if shutil.which("git") is None or _git("cat-file", "-e", BASELINE_REF + "^{commit}").returncode != 0:
        pytest.skip("git history with the baseline commit is not available")

    archive = _git("archive", "--format=tar", BASELINE_REF, "src")
    assert archive.returncode == 0, archive.stderr.decode(errors="replace")
    extract_args = {"filter": "data"} if hasattr(tarfile, "data_filter") else {}
    with tarfile.open(fileobj=io.BytesIO(archive.stdout)) as tar:
        tar.extractall(tmp_path / "base", **extract_args)

    baseline = build_lite("plaque", tmp_path / "a", src_dir=tmp_path / "base" / "src")

    assert set(baseline) == set(plaque_lite) == set(STYLE_KEYS)
    for key in STYLE_KEYS:
        old_tt = TTFont(str(baseline[key]))
        new_tt = TTFont(str(plaque_lite[key]))
        assert sorted(old_tt.keys()) == sorted(new_tt.keys())
        for tag in old_tt.keys():
            if tag in ("GlyphOrder", "name"):
                continue
            if tag == "head":
                old_raw = bytearray(old_tt.getTableData(tag))
                new_raw = bytearray(new_tt.getTableData(tag))
                old_raw[8:12] = new_raw[8:12] = b"\x00\x00\x00\x00"  # ignore checkSumAdjustment
                assert old_raw == new_raw, f"{key} head differs from {BASELINE_REF[:7]}"
            else:
                assert old_tt.getTableData(tag) == new_tt.getTableData(tag), (
                    f"{key} table {tag!r} differs from {BASELINE_REF[:7]}"
                )
        old_tt.close()
        new_tt.close()
