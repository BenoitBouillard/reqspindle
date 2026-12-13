"""Check the read-only REQ-096 review evidence through the public CLI."""

from copy import deepcopy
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


def verify(review, *, source=None, baseline=True):
    output, result, revision, wheel = review
    command = [sys.executable, ROOT / "scripts/verify_m3_output.py", "0", result, output]
    if baseline:
        command += ["--source-revision", source or revision, "--wheel", wheel]
    return subprocess.run(command, capture_output=True, check=False)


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
    ("policy", b"Publication facts differ"),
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


def assert_rejected(review, report, *, baseline=True):
    _, result, _, _ = review
    result.write_text(json.dumps(report), encoding="utf-8")
    process = verify(review, baseline=baseline)
    assert process.returncode == 1, (report, process.stderr)
    assert process.stdout == b"" and process.stderr and b"Traceback" not in process.stderr


def test_rejects_missing_gate_fields(review):
    original = json.loads(review[1].read_bytes())
    for section in ("validation", "publication"):
        report = deepcopy(original)
        del report[section]
        assert_rejected(review, report, baseline=False)
        for key in original[section]:
            report = deepcopy(original)
            del report[section][key]
            assert_rejected(review, report, baseline=False)
    for section in ("summary", "diagnostic_counts"):
        report = deepcopy(original)
        del report["validation"][section][next(iter(report["validation"][section]))]
        assert_rejected(review, report)


def test_rejects_incorrect_gate_types(review):
    original = json.loads(review[1].read_bytes())
    for path, value in [
        (("exit_code",), False),
        (("validation",), []),
        (("publication",), []),
        (("publication", "gate_requested"), "false"),
        (("publication", "eligible"), 1),
        (("publication", "require_clean"), 1),
        (("publication", "reasons"), ""),
        (("publication", "policy"), []),
        (("validation", "status"), True),
        (("validation", "exit_code"), False),
        (("validation", "exit_code"), 0.0),
        (("validation", "integrity"), []),
        (("validation", "policy_compliance"), None),
        (("validation", "workspace"), {}),
        (("validation", "graph_available"), 1),
        (("validation", "evaluation_complete"), "true"),
        (("validation", "diagnostics_complete"), 1),
        (("validation", "summary"), None),
        (("validation", "summary", "errors"), False),
        (("validation", "diagnostic_counts", "omitted"), 0.0),
    ]:
        report = deepcopy(original)
        container = report
        for key in path[:-1]:
            container = container[key]
        container[path[-1]] = value
        assert_rejected(review, report)


def test_rejects_contradictory_gate_fields(review):
    original = json.loads(review[1].read_bytes())
    for section, changes in [
        ("publication", {"eligible": False}),
        ("publication", {"gate_requested": False}),
        ("publication", {"reasons": ["VALIDATION_NOT_SUCCESS"]}),
        ("publication", {"policy": "integrity_valid"}),
        ("publication", {"require_clean": False}),
        ("validation", {"status": "invalid"}),
        ("validation", {"exit_code": 1}),
        ("validation", {"status": "invalid", "exit_code": 1,
                        "policy_compliance": "non_compliant",
                        "summary": {**original["validation"]["summary"], "errors": 1},
                        "diagnostic_counts": {"detected": 1, "exported": 1, "omitted": 0}}),
        ("validation", {"integrity": "invalid"}),
        ("validation", {"graph_available": False}),
        ("validation", {"evaluation_complete": False}),
        ("validation", {"workspace": "dirty"}),
        ("validation", {"workspace": "unknown"}),
        ("validation", {"diagnostics_complete": False}),
        ("validation", {"diagnostic_counts": {"detected": 0, "exported": 1, "omitted": 0}}),
        ("validation", {"summary": {**original["validation"]["summary"], "artifacts": 99}}),
        ("validation", {"summary": {**original["validation"]["summary"], "errors": 1}}),
        ("validation", {"policy_compliance": "non_compliant"}),
        ("generation", {"mode": "diagnostic_only"}),
    ]:
        report = deepcopy(original)
        report[section].update(changes)
        assert_rejected(review, report, baseline=False)


@pytest.mark.parametrize("policy", ["integrity_valid", "diagnostic_allowed"])
def test_legacy_verifier_respects_selected_policy(project_factory, tmp_path, policy):
    project = project_factory()
    if policy == "diagnostic_allowed":
        (project / "artifacts" / "invalid.yaml").write_text("[ invalid", encoding="utf-8")
    output = tmp_path / "portal"
    result = tmp_path / "result.json"
    executable = sysconfig.get_path("scripts") + "/reqspindle"
    with result.open("wb") as stream:
        subprocess.run(
            [executable, "build", "--project", project, "--output-dir", output,
             "--publication-policy", policy, "--allow-dirty", "--require-publishable",
             "--format", "json"], stdout=stream, check=True,
        )
    process = verify((output, result, None, None), baseline=False)
    assert process.returncode == 0, process.stderr
