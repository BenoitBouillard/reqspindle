"""RSP-TST-049/050/052/056/057/059/062 public build boundary."""

import json
from pathlib import Path
import subprocess
import sys
import sysconfig

import pytest


def build(project, output, *options):
    executable = Path(sysconfig.get_path("scripts")) / ("reqspindle.exe" if sys.platform == "win32" else "reqspindle")
    result = subprocess.run([executable, "build", "--project", project, "--output-dir", output,
                             "--format", "json", *options], capture_output=True, check=False)
    return result.returncode, json.loads(result.stdout)


pytestmark = pytest.mark.skipif(sys.platform not in {"linux", "darwin"}, reason="POSIX portal output")


def test_build_is_repeatable_and_keeps_occupied_output(project_factory, tmp_path):
    project = project_factory()
    one, two = tmp_path / "one", tmp_path / "two"
    code, report = build(project, one, "--allow-dirty")
    assert code == 0, report
    assert report["generation"]["mode"] == "engineering"
    assert report["publication"]["eligible"]
    assert build(project, two, "--allow-dirty") == (code, report)
    assert {p.relative_to(one): p.read_bytes() for p in one.rglob("*") if p.is_file()} == {
        p.relative_to(two): p.read_bytes() for p in two.rglob("*") if p.is_file()
    }
    sentinel = one / "index.html"
    prior = sentinel.read_bytes()
    code, report = build(project, one)
    assert code == 2 and not report["publication"]["eligible"]
    assert sentinel.read_bytes() == prior
    assert not (two / "workspace").exists()


def test_invalid_configuration_prevents_generation(project_factory, tmp_path):
    project = project_factory()
    (project / "reqspindle.yaml").write_text('config_version: "0.3"\nproject: Demo\nsources: []\n')
    output = tmp_path / "out"
    code, report = build(project, output, "--allow-dirty", "--publication-policy", "diagnostic_allowed")
    assert code == 2 and report["generation"]["status"] == "not_run"
    assert report["validation"]["status"] == "invalid"
    assert not output.exists()


def test_normal_invalid_input_produces_diagnostic_portal(project_factory, tmp_path):
    project = project_factory()
    (project / "artifacts" / "bad.yaml").write_text("[ broken")
    output = tmp_path / "out"
    code, report = build(project, output, "--require-publishable", "--allow-dirty")
    assert code == 1, report
    assert report["generation"]["mode"] == "diagnostic_only"
    assert not report["validation"]["graph_available"]
    assert (output / "manifest.json").is_file()
    assert not (output / "artifacts").exists()


@pytest.mark.parametrize("broken", [False, True])
def test_same_run_input_is_immutable(project_factory, tmp_path, monkeypatch, broken):
    from reqspindle import build as module
    from reqspindle.portal.options import PortalOverrides

    project = project_factory()
    if broken:
        (project / "artifacts" / "bad.yaml").write_text("[ broken")
    calls = []
    evaluator, generator = module.evaluate_resolved, module.generate

    def observe(*args):
        calls.append("evaluate")
        return evaluator(*args)

    def verify(writer, normalized):
        calls.append("generate")
        assert (normalized["graph"] is None) == broken
        assert normalized["mode"] == ("diagnostic_only" if broken else "engineering")
        assert normalized["catalogue"]
        with pytest.raises(TypeError):
            normalized["evaluation"]["status"] = "modified"
        if broken:
            assert normalized["diagnostics"]
        return generator(writer, normalized)

    monkeypatch.setattr(module, "evaluate_resolved", observe)
    monkeypatch.setattr(module, "generate", verify)
    request = module.BuildRequest(project, PortalOverrides(str(tmp_path / "out")))
    payload = bytearray()

    def write(data):
        payload.extend(data)
        return len(data)

    assert module.build_project(request, write) == 0
    assert calls == ["evaluate", "generate"]
    assert json.loads(payload)["validation"]["graph_available"] is not broken


def test_output_failure_and_delivery_recovery(project_factory, tmp_path, monkeypatch):
    from reqspindle import build as module
    from reqspindle.portal.options import PortalOverrides

    project = project_factory()
    output = tmp_path / "out"
    request = module.BuildRequest(project, PortalOverrides(str(output)), True)
    recovery = bytearray()
    calls = []

    def interrupted(data):
        calls.append(True)
        if len(calls) == 1:
            raise OSError("injected first write failure")
        recovery.extend(data)
        return len(data)

    assert module.build_project(request, interrupted) == 2
    result = json.loads(recovery)
    assert result["generation"]["status"] == "verified"
    assert not result["publication"]["eligible"]
    assert (output / "manifest.json").is_file()

    def failed(writer, normalized):
        writer.write("partial.html", b"incomplete")
        raise OSError("injected generation failure")

    monkeypatch.setattr(module, "generate", failed)
    output = tmp_path / "failed"
    request = module.BuildRequest(project, PortalOverrides(str(output)), True)
    recovery.clear()
    assert module.build_project(request, interrupted) == 2
    result = json.loads(recovery)
    assert result["generation"]["status"] == "failed"
    assert not result["publication"]["eligible"]
    assert (output / "partial.html").read_bytes() == b"incomplete"
    assert not (output / "manifest.json").exists()


@pytest.mark.parametrize(("policy", "engineering", "gate"), [
    ("validated", True, 1),
    ("integrity_valid", True, 0),
    ("diagnostic_allowed", True, 0),
    ("validated", False, 1),
    ("integrity_valid", False, 1),
    ("diagnostic_allowed", False, 0),
])
def test_publication_policy_preserves_validation(project_factory, tmp_path, policy, engineering, gate):
    project = project_factory("all-types")
    config = project / "reqspindle.yaml"
    config.write_text(config.read_text().replace('config_version: "0.1"', 'config_version: "0.2"') + """
policies:
  ACTIVE_ARTIFACT_REFERENCES_OBSOLETE:
    by_status:
      draft: error
""")
    if not engineering:
        (project / "artifacts" / "bad.yaml").write_text("[ broken")
    output = tmp_path / "out"
    status, result = build(project, output, "--allow-dirty", "--require-publishable",
                           "--publication-policy", policy)
    assert status == gate, result
    assert result["validation"]["status"] == "invalid"
    assert result["validation"]["graph_available"] is engineering
    assert result["publication"]["eligible"] is (gate == 0)
    assert result["generation"]["status"] == "verified"
    assert (output / "manifest.json").is_file()


@pytest.mark.parametrize("policy", ["validated", "integrity_valid", "diagnostic_allowed"])
@pytest.mark.parametrize("cleanliness", ["clean", "dirty", "unknown"])
@pytest.mark.parametrize("require_clean", [False, True])
def test_cleanliness_is_independent_of_policy(policy, cleanliness, require_clean):
    from reqspindle.build_result import publication_decision

    code, decision = publication_decision(
        policy=policy, require_clean=require_clean, gate_requested=True,
        validation={"exit_code": 0, "integrity": "valid", "evaluation_complete": True},
        mode="engineering", cleanliness=cleanliness, active=True, failed=False,
    )
    reject = require_clean and cleanliness != "clean"
    assert code == int(reject)
    assert decision["eligible"] is not reject
    assert decision["reasons"] == ([f"CLEAN_REQUIRED_{cleanliness.upper()}"] if reject else [])
