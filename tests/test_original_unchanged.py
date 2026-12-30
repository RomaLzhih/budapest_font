"""The outlines and metrics of a finished member must not drift.

Builds each member's Latin-only fonts twice with the same Python environment: once from the
sources of its baseline commit, once from the working tree. Every font table except `name` and
`head.checkSumAdjustment` must be byte-identical.
"""

from __future__ import annotations

import io
import shutil
import subprocess
import tarfile

import pytest
from fontTools.ttLib import TTFont

from helpers import ROOT, STYLE_KEYS, build_lite

# The commit where each member's design was finished. Move it only when that member's outlines
# or metrics are changed on purpose: commit the new design first, then name that commit here.
BASELINE_REFS = {
    "budapest": "1e7a3af4ed5c5a29d44f146a2fe6ac9644a287ce",
    "prague": "1e7a3af4ed5c5a29d44f146a2fe6ac9644a287ce",
    "london": "0db4e018702c48829e50bc31823f40f3a1c8d3e6",
    "paris": "0db4e018702c48829e50bc31823f40f3a1c8d3e6",
    "milan": "8da5f718c7edd64949ff100d455e9d30b1e0d087",
    "copenhagen": "3a03186a5a47a5f026d599af0094cb6243e5044f",
}


def _git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True)


@pytest.mark.parametrize("member", list(BASELINE_REFS))
def test_outlines_and_metrics_match_baseline(request, member, tmp_path):
    ref = BASELINE_REFS[member]
    if shutil.which("git") is None or _git("cat-file", "-e", ref + "^{commit}").returncode != 0:
        pytest.skip("git history with the baseline commit is not available")

    archive = _git("archive", "--format=tar", ref, "src")
    assert archive.returncode == 0, archive.stderr.decode(errors="replace")
    extract_args = {"filter": "data"} if hasattr(tarfile, "data_filter") else {}
    with tarfile.open(fileobj=io.BytesIO(archive.stdout)) as tar:
        tar.extractall(tmp_path / "base", **extract_args)

    baseline = build_lite(member, tmp_path / "a", src_dir=tmp_path / "base" / "src")
    current = request.getfixturevalue(member + "_lite")

    assert set(baseline) == set(current) == set(STYLE_KEYS)
    for key in STYLE_KEYS:
        old_tt = TTFont(str(baseline[key]))
        new_tt = TTFont(str(current[key]))
        assert sorted(old_tt.keys()) == sorted(new_tt.keys())
        for tag in old_tt.keys():
            if tag in ("GlyphOrder", "name"):
                continue
            if tag == "head":
                old_raw = bytearray(old_tt.getTableData(tag))
                new_raw = bytearray(new_tt.getTableData(tag))
                old_raw[8:12] = new_raw[8:12] = b"\x00\x00\x00\x00"  # ignore checkSumAdjustment
                assert old_raw == new_raw, f"{key} head differs from {ref[:7]}"
            else:
                assert old_tt.getTableData(tag) == new_tt.getTableData(tag), (
                    f"{key} table {tag!r} differs from {ref[:7]}"
                )
        old_tt.close()
        new_tt.close()
