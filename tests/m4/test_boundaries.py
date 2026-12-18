"""Installed producer and portal qualification checks for M4."""

import json
from hashlib import sha256
from pathlib import Path
import subprocess
import sysconfig

import pytest

from conftest import commit
from reqspindle.engine import validate_project
from reqspindle.portal.identity import validate_proof
from reqspindle.restitution import validation_report
from reqspindle.schema import VERSIONED_SCHEMAS, portal_schema, validator

from test_authoring import CASE, REFS, REQ, bundle


def cli(project, command, *args):
    exe = Path(sysconfig.get_path("scripts")) / "reqspindle"
    invocation = [exe, command, "--format", "json", *args]
    if command != "rules":
        invocation += ["--project", project]
    result = subprocess.run(invocation, capture_output=True)
    assert result.stderr == b""
    return result.returncode, json.loads(result.stdout)


@pytest.fixture
def mixed_boundary_project(project_factory):
    project = project_factory()
    (project / "artifacts" / "mixed.md").write_text(
        bundle("0.2", dict(CASE, implementation_refs=REFS), markdown=True), encoding="utf-8"
    )
    (project / "artifacts" / "requirements.yaml").write_text(
        bundle("0.1", REQ, dict(REQ, id="DEMO-REQ-403")), encoding="utf-8"
    )
    config_path = project / "reqspindle.yaml"
    config_path.write_text(config_path.read_text().replace('"0.1"', '"0.2"') + """
policies:
  REQUIREMENT_WITHOUT_TEST_COVERAGE:
    by_status:
      approved: error
""")
    commit(project)
    return project


def assert_schema(kind, current, previous, payload):
    validator(VERSIONED_SCHEMAS[kind, current]).validate(payload)
    assert not validator(VERSIONED_SCHEMAS[kind, previous]).is_valid(payload)


def test_installed_policy_rejection_build_and_proof(mixed_boundary_project):
    project = mixed_boundary_project
    exit_code, report = cli(project, "validate")
    assert exit_code == 1
    assert_schema("report", "0.3", "0.2", report)
    assert report["graph"] is not None
    facts = {row["requirement_id"]: row for row in report["coverage"]["requirements"]}
    assert facts[REQ["id"]]["direct_covered"] and not facts["DEMO-REQ-403"]["direct_covered"]
    assert report["coverage_policy"][-1]["outcome"] == "violated"

    for policy, expected_exit, eligible in [
        ("validated", 1, False), ("integrity_valid", 0, True), ("diagnostic_allowed", 0, True)
    ]:
        output = project.parent / policy
        args = ("--publication-policy", policy, "--require-publishable", "--allow-dirty",
                "--output-dir", output)
        code, result = cli(project, "build", *args)
        assert code == expected_exit, result
        assert_schema("build-result", "0.2", "0.1", result)
        assert result["generation"]["status"] == "verified"
        assert result["publication"]["eligible"] == eligible
        manifest = json.loads((output / "manifest.json").read_bytes())
        validator(portal_schema("portal-manifest-0.1")).validate(manifest)
        raw = (output / "generation.json").read_bytes()
        assert sha256(raw).hexdigest() == manifest["generation_id"]
        proof = json.loads(raw)
        validate_proof(proof)
        assert proof["input"]["coverage"] == report["coverage"]
        assert proof["input"]["coverage_policy"] == report["coverage_policy"]
        assert proof["input"]["graph"] == report["graph"]
        bootstrap = json.loads((output / "portal.json").read_bytes())
        assert bootstrap["schema_version"] == "0.2"
        assert bootstrap["global_coverage"] == report["coverage"]["global"]
        pointer = bootstrap["traceability_index"]
        assert sha256((output / pointer["path"]).read_bytes()).hexdigest() == pointer["sha256"]
        assert cli(project, "build", *args) == (code, result)
        (output / "keep.txt").write_bytes(b"Unrelated")
        before = {path.relative_to(output): sha256(path.read_bytes()).hexdigest()
                  for path in output.rglob("*") if path.is_file()}
        refused, rejected = cli(project, "build", *args)
        assert refused == 2
        assert rejected["diagnostics"]["portal"][0]["code"] == "OUTPUT_DESTINATION_REJECTED"
        after = {path.relative_to(output): sha256(path.read_bytes()).hexdigest()
                 for path in output.rglob("*") if path.is_file()}
        assert after == before

    snapshot, cleanup = validate_project(project)
    assert not cleanup
    code, recovered = validation_report(snapshot, recovery=True)
    assert code == 2
    assert_schema("report", "0.3", "0.2", recovered)
    assert recovered["graph"] is recovered["coverage"] is recovered["coverage_policy"] is None
    assert recovered["policy_results"] == report["policy_results"]


def test_installed_discovery_and_diagnostic_only(mixed_boundary_project):
    project = mixed_boundary_project
    for command, key, count in (("rules", "rules", 48), ("policies", "effective_policies", 16)):
        code, payload = cli(project, command)
        assert code == 0
        assert_schema(command, "0.3" if command == "rules" else "0.2", "0.2" if command == "rules" else "0.1", payload)
        assert len(payload[key]) == count

    (project / "artifacts" / "bad.yaml").write_text("schema_version: '9.9'\n")
    code, report = cli(project, "validate")
    assert code == 1
    assert_schema("report", "0.3", "0.2", report)
    assert report["coverage"] is None
    code, result = cli(project, "build", "--output-dir", "diagnostics")
    assert code == 0, result
    assert result["generation"]["mode"] == "diagnostic_only"
    proof = json.loads((project / "diagnostics" / "generation.json").read_bytes())
    validate_proof(proof)
    assert proof["input"]["traceability_facts"] is None
