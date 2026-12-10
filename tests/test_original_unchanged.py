"""The original Budapest Mono must not change when shared code is touched.

Builds the original member's Latin-only fonts twice with the same Python
environment: once from the sources of BASELINE_REF, once from the working
tree. The two builds have to be byte-identical.
"""

from __future__ import annotations

import io
import shutil
import subprocess
import tarfile

import pytest

from helpers import ROOT, STYLE_KEYS, build_lite, woff2_of

# The last commit before the Beitie member was added. Move it only when the
# original design is changed on purpose.
BASELINE_REF = "4e494eb84995e6d80b1529bba990bfa42150d5e2"


def _git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True)


def test_original_lite_build_matches_baseline(original_lite, tmp_path):
    if shutil.which("git") is None or _git("cat-file", "-e", BASELINE_REF + "^{commit}").returncode != 0:
        pytest.skip("git history with the baseline commit is not available")

    archive = _git("archive", "--format=tar", BASELINE_REF, "src")
    assert archive.returncode == 0, archive.stderr.decode(errors="replace")
    extract_args = {"filter": "data"} if hasattr(tarfile, "data_filter") else {}
    with tarfile.open(fileobj=io.BytesIO(archive.stdout)) as tar:
        tar.extractall(tmp_path / "base", **extract_args)

    baseline = build_lite("original", tmp_path / "a", src_dir=tmp_path / "base" / "src")

    assert set(baseline) == set(original_lite) == set(STYLE_KEYS)
    for key in STYLE_KEYS:
        for old, new in (
            (baseline[key], original_lite[key]),
            (woff2_of(baseline[key]), woff2_of(original_lite[key])),
        ):
            assert old.name == new.name
            assert old.read_bytes() == new.read_bytes(), f"{new.name} differs from the build of {BASELINE_REF[:7]}"
