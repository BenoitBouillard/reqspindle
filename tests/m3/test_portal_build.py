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


def tree(directory):
    return {path.relative_to(directory): path.read_bytes()
            for path in directory.rglob("*") if path.is_file()}


def test_build_is_repeatable_and_replaces_verified_output(project_factory, tmp_path):
    project = project_factory()
    one, two = tmp_path / "one", tmp_path / "two"
    code, report = build(project, one, "--allow-dirty")
    assert code == 0, report
    assert report["generation"]["mode"] == "engineering"
    assert report["publication"]["eligible"]
    assert build(project, two, "--allow-dirty") == (code, report)
    assert tree(one) == tree(two)
    assert build(project, one, "--allow-dirty") == (code, report)
    assert tree(one) == tree(two)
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
    before = tree(output)
    recovery.clear()
    assert module.build_project(request, interrupted) == 2
    result = json.loads(recovery)
    assert result["generation"]["status"] == "failed"
    assert not result["publication"]["eligible"]
    assert tree(output) == before
    failed_output = tmp_path / "failed"
    request = module.BuildRequest(project, PortalOverrides(str(failed_output)), True)
    assert module.build_project(request, interrupted) == 2
    assert not failed_output.exists()


@pytest.mark.parametrize("defect", [
    "extra", "modified", "missing", "malformed", "unsupported", "linked", "inventoried", "inventoried_route",
])
def test_059_refuses_unmanaged_or_modified_tree(project_factory, tmp_path, defect):
    from hashlib import sha256

    from reqspindle.portal.identity import route_for_artifact
    from reqspindle.portal.inventory import InventoryEntry, content_fingerprint
    from reqspindle.report import render_json

    project = project_factory()
    output = tmp_path / "portal"
    assert build(project, output)[0] == 0
    manifest_path = output / "manifest.json"
    page = output / "index.html"
    sentinel = b"Unrelated bytes\n"
    if defect == "missing":
        page.unlink()
    elif defect == "modified":
        page.write_bytes(sentinel)
    elif defect == "malformed":
        manifest_path.write_bytes(b"{")
    elif defect == "unsupported":
        manifest = json.loads(manifest_path.read_bytes())
        manifest["manifest_version"] = "999"
        manifest_path.write_bytes(render_json(manifest))
    elif defect == "linked":
        external = tmp_path / "keep.html"
        external.write_bytes(page.read_bytes())
        page.unlink()
        page.symlink_to(external)
    else:
        logical = route_for_artifact("DEMO-REQ-999") if defect == "inventoried_route" else "keep.txt"
        (output / logical).write_bytes(sentinel)
        if defect.startswith("inventoried"):
            manifest = json.loads(manifest_path.read_bytes())
            entries = [InventoryEntry(**row) for row in manifest["inventory"]]
            entries.append(InventoryEntry(logical, len(sentinel), sha256(sentinel).hexdigest()))
            manifest["inventory"] = [row.wire() for row in sorted(entries, key=lambda row: row.path)]
            manifest["content_fingerprint"] = content_fingerprint(entries)
            manifest_path.write_bytes(render_json(manifest))
    prior = tree(output)
    exit_code, result = build(project, output)
    assert exit_code == 2 and result["generation"]["status"] == "not_run"
    assert not result["publication"]["eligible"]
    assert result["diagnostics"]["portal"][0]["code"] == "OUTPUT_DESTINATION_REJECTED"
    assert tree(output) == prior
    if defect == "linked":
        assert page.is_symlink() and external.read_bytes() == prior[Path("index.html")]


def test_059_regenerates_artifacts_resources_and_diagnostic_portal(project_factory, tmp_path):
    from PIL import Image

    project = project_factory()
    item = project / "artifacts/health-check.md"
    item.write_text(item.read_text() + "\n![Health image](sample.png)\n")
    Image.new("RGB", (4, 3), "teal").save(item.with_name("sample.png"))
    config = project / "reqspindle.yaml"
    config.write_text(config.read_text().replace('"0.1"', '"0.3"') +
                      "portal:\n  resources:\n    include: [artifacts/sample.png]\n")
    output, fresh = tmp_path / "portal", tmp_path / "fresh"
    assert build(project, output)[0] == 0
    assert len(list((output / "media").iterdir())) == 1
    item.unlink()
    assert build(project, output)[0] == build(project, fresh)[0] == 0
    assert tree(output) == tree(fresh)
    assert not (output / "media").exists()

    item.write_text("---\n[broken")
    code, result = build(project, output, "--require-publishable")
    assert code == 1 and result["generation"]["mode"] == "diagnostic_only"
    assert not result["publication"]["eligible"] and not (output / "artifacts").exists()
    item.unlink()
    assert build(project, output)[0] == 0 and tree(output) == tree(fresh)


def test_059_protects_documents_and_resources_outside_artifact_globs(project_factory):
    import yaml

    project = project_factory()
    config = project / "reqspindle.yaml"
    data = yaml.safe_load(config.read_text())
    data.update(config_version="0.5", context="standalone", documents=["guides/review.md"],
                portal={"resources": {"include": ["images/raster.png"]}})
    config.write_text(yaml.safe_dump(data))
    for protected in (project / "guides", project / "images"):
        code, result = build(project, protected)
        assert code == 2 and result["diagnostics"]["portal"][0]["code"] == "OUTPUT_DESTINATION_REJECTED"
        assert not protected.exists()


def test_059_stage_is_outside_sources_and_on_destination_device(project_factory, monkeypatch):
    from conftest import commit
    from reqspindle import build as module
    from reqspindle.portal.options import PortalOverrides

    project = project_factory()
    (project / ".gitignore").write_text("/build/\n")
    commit(project)
    output = project / "build" / "new" / "portal"
    generate = module.generate
    seen = []

    def observe(writer, normalized, **options):
        assert not writer.directory.path.is_relative_to(project)
        assert writer.directory.identity()[0] == project.stat().st_dev
        assert normalized["provenance"]["cleanliness"] == "clean"
        seen.append(writer.directory.path)
        return generate(writer, normalized, **options)

    monkeypatch.setattr(module, "generate", observe)
    request = module.BuildRequest(project, PortalOverrides(str(output)), True)
    assert module.build_project(request, len) == module.build_project(request, len) == 0
    assert len(seen) == 2 and not any(path.exists() for path in seen)
    assert (output / "manifest.json").is_file()


@pytest.mark.parametrize("interference", [None, "empty", "sentinel"])
def test_059_activation_rollback_never_clobbers(project_factory, tmp_path, monkeypatch, interference):
    from reqspindle import build as module
    from reqspindle.portal import output as activation
    from reqspindle.portal.options import PortalOverrides

    project, output = project_factory(), tmp_path / "portal"
    assert build(project, output)[0] == 0
    prior = tree(output)
    rename = activation.rename_exclusive
    interferer = None

    def fail(source, name, destination, target):
        nonlocal interferer
        if name == "new":
            if interference is not None:
                output.mkdir()
                interferer = output.stat().st_ino
                if interference == "sentinel":
                    (output / "sentinel.txt").write_text("Keep")
            raise OSError("Injected activation failure")
        return rename(source, name, destination, target)

    monkeypatch.setattr(activation, "rename_exclusive", fail)
    monkeypatch.setattr(activation.tempfile, "gettempdir", lambda: str(tmp_path))
    result, notices = bytearray(), []

    def write(data):
        result.extend(data)
        return len(data)

    request = module.BuildRequest(project, PortalOverrides(str(output)))
    assert module.build_project(request, write, notify=notices.append) == 2
    assert json.loads(result)["generation"]["status"] == "failed"
    if interference is not None:
        backup, = tmp_path.glob("reqspindle-output-*/previous")
        assert tree(backup) == prior and str(backup) in notices[0]
        assert output.stat().st_ino == interferer
        assert tree(output) == ({Path("sentinel.txt"): b"Keep"} if interference == "sentinel" else {})
    else:
        assert not notices and tree(output) == prior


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
