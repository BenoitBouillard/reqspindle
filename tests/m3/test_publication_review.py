"""Check the read-only REQ-096 review evidence through the public CLI."""

from hashlib import sha256
import json
import subprocess
import sys
import sysconfig

import pytest

from conftest import ROOT, git


pytestmark = pytest.mark.skipif(sys.platform not in {"linux", "darwin"}, reason="POSIX portal output")


@pytest.fixture
def review(project_factory, tmp_path):
    project = project_factory()
    source = git(project, "rev-parse", "HEAD")
    assert git(project, "tag", "--points-at", source) == ""
    output = tmp_path / "portal"
    result = tmp_path / "result.json"
    executable = sysconfig.get_path("scripts") + "/reqspindle"
    with result.open("wb") as stream:
        subprocess.run(
            [executable, "build", "--project", project, "--output-dir", output,
             "--publication-policy", "validated", "--require-clean", "--require-publishable",
             "--format", "json"], stdout=stream, check=True,
        )
    wheel = tmp_path / "review-wheel.whl"
    wheel.write_bytes(b"fixture bytes for the wheel digest oracle")
    return output, result, source, wheel


def verify(review, *, source=None):
    output, result, revision, wheel = review
    return subprocess.run(
        [sys.executable, ROOT / "scripts/verify_m3_output.py", "0", result, output,
         "--source-revision", source or revision, "--wheel", wheel],
        capture_output=True, check=False,
    )


def test_review_binds_untagged_commit_and_exact_inventory(review):
    output, result, source, wheel = review
    process = verify(review)
    assert process.returncode == 0, process.stderr
    report = json.loads(result.read_bytes())
    manifest = (output / "manifest.json").read_bytes()
    assert json.loads(process.stdout) == {
        "source_revision": source,
        "generator_version": report["tool_version"],
        "wheel_sha256": sha256(wheel.read_bytes()).hexdigest(),
        "manifest_sha256": sha256(manifest).hexdigest(),
        "content_fingerprint": json.loads(manifest)["content_fingerprint"],
        "resources": [],
    }
    process = verify(review, source="0" * 40)
    assert process.returncode != 0 and b"baseline revision" in process.stderr


@pytest.mark.parametrize(("fault", "reason"), [
    ("payload", b"Staged file length differs"),
    ("generator", b"Generator version differs"),
    ("extra", b"Invalid build result envelope"),
    ("policy", b"Baseline review requires clean"),
])
def test_review_rejects_mismatched_evidence(review, fault, reason):
    output, result, _, _ = review
    report = json.loads(result.read_bytes())
    if fault == "payload":
        (output / "index.html").write_bytes(b"changed")
    elif fault == "generator":
        report["tool_version"] = "0.0.0"
    elif fault == "extra":
        report["owner_approved"] = True
    else:
        report["publication"]["require_clean"] = False
    result.write_text(json.dumps(report), encoding="utf-8")
    process = verify(review)
    assert process.returncode != 0 and reason in process.stderr and process.stdout == b""
