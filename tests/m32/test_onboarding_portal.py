"""Cross-feature installed acceptance for RSP-TST-209 and RSP-TST-212."""

from hashlib import sha256
from importlib.resources import files
from itertools import product
import json
import sys

import pytest
import yaml

from conftest import commit, git
from test_onboarding import init, run

pytestmark = pytest.mark.skipif(sys.platform not in {"linux", "darwin"}, reason="POSIX portal output")
POLICIES = ("validated", "integrity_valid", "diagnostic_allowed")
ACTOR = {"id": "DEMO-ACT-001", "type": "actor", "title": "Operator", "status": "in_review",
         "description": "Checks the service."}
USE_CASE = {"id": "DEMO-UC-001", "type": "use_case", "title": "Check the service",
            "status": "in_review", "description": "Check its current status.",
            "relationships": [{"type": "involves", "target": "DEMO-ACT-002"}]}


def repository(path):
    path.mkdir()
    git(path, "init", "-q")
    return path


def config(path, *, edition="0.1", policy=None, require_clean=True, waiver_error=False):
    data = {"config_version": edition, "project": "Example", "sources": [
        {"key": "project", "path": ".", "namespaces": ["DEMO"], "include": ["engineering/*.yaml"]},
    ]}
    if policy is not None:
        data["portal"] = {"publication": {"policy": policy, "require_clean": require_clean}}
    if waiver_error:
        data["policies"] = {"WAIVER_UNUSED": {"severity": "error"}}
        data["waivers"] = [{"rule": "ACTOR_UNUSED", "artifact": "DEMO-ACT-999", "rationale": "Fixture"}]
    (path / "reqspindle.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")


def bundle(path, records):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump({"schema_version": "0.1", "artifacts": records}), encoding="utf-8")


def build(root, out, *, expect=0, flags=()):
    result = run(root, "build", "--output-dir", out, "--format", "json",
                 "--require-publishable", *flags, expect=expect)
    assert not result.stderr
    return json.loads(result.stdout)


def verify_inventory(out, result, mode):
    raw = (out / "manifest.json").read_bytes()
    assert sha256(raw).hexdigest() == result["generation"]["manifest_digest"]
    manifest = json.loads(raw)
    proof = json.loads((out / manifest["generation_proof"]).read_bytes())
    assert proof["input"]["mode"] == mode
    expected_paths = {out / entry["path"] for entry in manifest["inventory"]}
    assert expected_paths == {p for p in out.rglob("*") if p.is_file()} - {out / "manifest.json"}
    for entry in manifest["inventory"]:
        data = (out / entry["path"]).read_bytes()
        assert len(data) == entry["size"]
        assert sha256(data).hexdigest() == entry["sha256"]
    return manifest


def validate(root, expected=0):
    return json.loads(run(root, "validate", "--format", "json", expect=expected).stdout)


def test_209_starter_first_records_adoption_and_french(tmp_path):
    root = tmp_path.resolve()
    starter = repository(root / "starter")
    init(starter)
    commit(starter)
    empty = validate(starter)
    assert empty["summary"]["files"] == 9
    assert empty["graph"] == {"artifacts": [], "incoming": {}}

    candidate = run(starter, "next-id", "--type", "actor", no_git=True).stdout.strip().decode()
    assert candidate == "DEMO-ACT-001"
    second = {**ACTOR, "id": "DEMO-ACT-002", "title": "Reviewer"}
    actors = starter / "docs/actors/actors.yaml"
    bundle(actors, [{**ACTOR, "id": candidate}, second])
    uses = starter / "docs/use-cases/use-cases.yaml"

    def actor_results(report):
        return next(row for row in report["policy_results"] if row["rule"] == "ACTOR_UNUSED")["summary"]

    assert actor_results(validate(starter))["not_applicable"] == 2
    bundle(uses, [USE_CASE])
    report = validate(starter)
    assert actor_results(report)["passed"] == 1
    assert [row["severity"] for row in report["diagnostics"] if row["code"] == "ACTOR_UNUSED"] == ["warning"]
    path = starter / "reqspindle.yaml"
    engineering = yaml.safe_load(path.read_bytes())
    engineering["config_version"] = "0.2"
    for overrides, code, severity in [
        ({"severity": "error"}, 1, "error"),
        ({"severity": "error", "by_status": {"in_review": "info"}}, 0, "info"),
    ]:
        engineering["policies"] = {"ACTOR_UNUSED": overrides}
        path.write_text(yaml.safe_dump(engineering), encoding="utf-8")
        report = validate(starter, code)
        diagnostics = [row for row in report["diagnostics"] if row["code"] == "ACTOR_UNUSED"]
        assert [d["severity"] for d in diagnostics] == [severity]
        if severity == "info":
            assert report["summary"]["infos"] == 1
        policies = json.loads(run(starter, "policies", "--format", "json", no_git=True).stdout)
        assert any(row["rule"] == "ACTOR_UNUSED" for row in policies["effective_policies"])
    commit(starter)
    first = build(starter, root / "first-records")
    assert first["validation"]["summary"]["artifacts"] == 3

    adopted = repository(root / "existing")
    unrelated = adopted / "README.md"
    agent = adopted / "AGENTS.md"
    unrelated.write_bytes(b"existing project")
    agent.write_bytes(b"existing guidance")
    commit(adopted)
    config(adopted)
    bundle(adopted / "engineering/actors.yaml", [ACTOR])
    run(adopted, "docs", no_git=True)
    commit(adopted)
    assert validate(adopted)["summary"]["artifacts"] == 1
    assert unrelated.read_bytes() == b"existing project" and agent.read_bytes() == b"existing guidance"

    french = repository(root / "french")
    example = files("reqspindle").joinpath("guides", "french-example")
    for item in example.iterdir():
        (french / item.name).write_bytes(item.read_bytes())
    commit(french)
    french_report = validate(french)
    assert [entry["record"]["id"] for entry in french_report["graph"]["artifacts"]] == [
        "EXEMPLE-ACT-001", "EXEMPLE-UC-001",
    ]


def test_212_empty_publication_grid(tmp_path):
    directory = tmp_path.resolve()
    for bundles, clean, require_clean, policy in product(
        (0, 9), (True, False), (True, False), POLICIES,
    ):
        label = f"{bundles}-{int(clean)}-{int(require_clean)}-{policy}"
        project = repository(directory / f"source-{label}")
        config(project, edition="0.3", policy=policy, require_clean=require_clean)
        for index in range(bundles):
            bundle(project / f"engineering/{index}.yaml", [])
        commit(project)
        if not clean:
            (project / "untracked.txt").write_bytes(b"dirty worktree")
        output = directory / f"portal-{label}"
        allowed = clean or not require_clean
        result = build(project, output, expect=0 if allowed else 1)
        assert result["generation"]["mode"] == "engineering"
        assert result["validation"]["workspace"] == ("clean" if clean else "dirty")
        assert result["validation"]["summary"]["files"] == bundles
        assert result["validation"]["summary"]["artifacts"] == 0
        assert result["validation"]["evaluation_complete"]
        assert result["publication"]["eligible"] == allowed
        assert result["publication"]["reasons"] == ([] if allowed else ["CLEAN_REQUIRED_DIRTY"])
        verify_inventory(output, result, "engineering")


def test_212_waiver_partial_diagnostic_and_operational(tmp_path):
    directory = tmp_path.resolve()
    project = repository(directory / "source")
    config(project, edition="0.2", waiver_error=True)
    commit(project)
    for policy in POLICIES:
        output = directory / f"waiver-{policy}"
        expected = 1 if policy == "validated" else 0
        report = build(project, output, expect=expected, flags=("--publication-policy", policy))
        assert report["validation"]["summary"]["errors"] == 1
        assert report["validation"]["summary"]["artifacts"] == 0
        assert report["validation"]["integrity"] == "valid"
        assert report["publication"]["eligible"] == (expected == 0)
        verify_inventory(output, report, "engineering")

    config(project)
    bundle(project / "engineering/partial.yaml", [ACTOR])
    commit(project)
    partial = directory / "partial"
    report = build(project, partial)
    assert report["validation"]["summary"]["artifacts"] == 1
    verify_inventory(partial, report, "engineering")

    (project / "engineering/invalid.yaml").write_bytes(b"artifacts: [")
    commit(project)
    for policy in POLICIES:
        eligible = policy == "diagnostic_allowed"
        diagnostic = directory / f"diagnostic-{policy}"
        report = build(project, diagnostic, expect=0 if eligible else 1,
                       flags=("--publication-policy", policy))
        assert not report["validation"]["graph_available"]
        assert report["publication"]["eligible"] == eligible
        verify_inventory(diagnostic, report, "diagnostic_only")

    unborn = repository(directory / "unborn")
    config(unborn)
    failed = directory / "failed"
    report = build(unborn, failed, expect=2, flags=("--publication-policy", "diagnostic_allowed"))
    assert report["generation"]["status"] == "not_run"
    assert not report["publication"]["eligible"] and not failed.exists()


@pytest.mark.parametrize("partial", [False, True])
def test_212_empty_delivery_failure(tmp_path, partial):
    from reqspindle.build import BuildRequest, build_project
    from reqspindle.portal.options import PortalOverrides

    root = tmp_path.resolve()
    project = repository(root / "source")
    config(project)
    commit(project)
    output = root / "out"
    delivered = bytearray()
    calls = 0

    def writer(data):
        nonlocal calls
        calls += 1
        if calls == 1:
            if partial:
                delivered.extend(data[:9])
                return 9
            raise OSError("injected first write failure")
        if partial:
            raise OSError("injected partial write failure")
        delivered.extend(data)
        return len(data)

    assert build_project(BuildRequest(project, PortalOverrides(str(output)), True), writer) == 2
    assert calls == 2 and (output / "manifest.json").is_file()
    if partial:
        with pytest.raises(json.JSONDecodeError):
            json.loads(delivered)
    else:
        report = json.loads(delivered)
        assert not report["publication"]["eligible"]
        assert report["generation"]["status"] == "verified"
        verify_inventory(output, report, "engineering")
