"""Installed public commands and report joins for RSP-TST-019–021, 028–030, 033."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sysconfig

import pytest

from conftest import ROOT, cli
from harness import payload


def command(name, folder, *args, env=None):
    executable = Path(sysconfig.get_path("scripts")) / ("reqspindle.exe" if os.name == "nt" else "reqspindle")
    return subprocess.run([str(executable), name, *args], cwd=folder, env=env,
                          capture_output=True, check=False)


def test_rules_outside_project(tmp_path):
    result = command("rules", tmp_path, "--format", "json", env={**os.environ, "PATH": ""})
    catalogue = payload(result, "rules", 0)
    from reqspindle.report import FEDERATION_MESSAGES
    from reqspindle.rules import catalogue as released_catalogue

    projected = [rule for rule in catalogue["rules"] if rule["code"] not in FEDERATION_MESSAGES]
    assert projected == released_catalogue()
    assert {rule["code"] for rule in catalogue["rules"]} - {rule["code"] for rule in projected} == set(FEDERATION_MESSAGES)
    assert command("rules", tmp_path).returncode == 0
    assert command("rules", tmp_path, "--help").returncode == 0
    for args in (("--project", "."), ("--format", "text", "--format", "json")):
        error = command("rules", tmp_path, *args)
        assert error.returncode == 2 and error.stdout == b"" and b"usage:" in error.stderr
    assert command("rules", tmp_path, "--format", "json").stdout == result.stdout


def test_policies_without_git_or_artifact_access(project_factory):
    project = project_factory(initialize=False)
    (project / "artifacts/health-check.md").write_bytes(b"bad: [")
    options = ("--format", "json")
    result = command("policies", project, *options, env={**os.environ, "PATH": ""})
    data = payload(result, "policies", 0)
    assert "sources" not in data and len(data["effective_policies"]) == 16
    config = project / "reqspindle.yaml"
    config.unlink()
    assert payload(command("policies", project, *options), "policies", 1)["project"] is None


def test_completion_graph_and_exact_waiver(project_factory):
    project = project_factory()
    config = project / "reqspindle.yaml"
    old = payload(cli(project), "validate", 0)
    config.write_text(config.read_text(encoding="utf-8").replace("0.1", "0.2"),
                      encoding="utf-8")
    new = payload(cli(project), "validate", 0)
    assert old["effective_policies"] == new["effective_policies"]
    assert old["policy_results"] == new["policy_results"]
    with config.open("a", encoding="utf-8") as stream:
        stream.write("\npolicies:\n  REQUIREMENT_WITHOUT_ALLOCATION: {severity: error}\n")
    blocked = payload(cli(project), "validate", 1)
    assert blocked["graph"] == old["graph"]
    assert blocked["integrity"] == "valid" and blocked["policy_compliance"] == "non_compliant"
    with config.open("a", encoding="utf-8") as stream:
        stream.write("waivers:\n  - {rule: REQUIREMENT_WITHOUT_ALLOCATION, "
                     "artifact: DEMO-REQ-001, rationale: System-wide constraint.}\n")
    waived = payload(cli(project), "validate", 0)
    assert waived["policy_compliance"] == "compliant_with_waivers"
    assert waived["graph"] == blocked["graph"]
    assert waived["summary"]["waived"] == 1
    assert next(item for item in waived["diagnostics"] if item.get("outcome") == "waived")["severity"] == "error"
    inspected = payload(command("policies", project, "--format", "json"), "policies", 0)
    assert inspected["effective_policies"] == waived["effective_policies"]
    assert inspected["waivers"] == waived["waivers"]


@pytest.mark.parametrize("name", ["validate", "policies"])
def test_apiscale_identity_is_atomic(tmp_path, name):
    shutil.copyfile(ROOT / "examples/apiscale/reqspindle.yaml", tmp_path / "reqspindle.yaml")
    data = payload(command(name, tmp_path, "--format", "json"), name, 1)
    assert data["project"] is data["effective_policies"] is data["waivers"] is None
    assert [item["code"] for item in data["diagnostics"]] == ["SOURCE_COUNT_UNSUPPORTED"]
    assert (data.get("sources") == []) == (name == "validate")


def test_offline_installed_schema_graph():
    from jsonschema import Draft202012Validator
    from reqspindle.schema import REGISTRY, VERSIONED_SCHEMAS

    assert VERSIONED_SCHEMAS.keys() == {
        ("artifacts", "0.1"), ("artifacts", "0.2"), ("config", "0.1"), ("config", "0.2"),
        ("report", "0.1"), ("report", "0.2"), ("report", "0.3"),
        ("rules", "0.1"), ("rules", "0.2"), ("policies", "0.1"), ("policies", "0.2"),
        ("build-result", "0.1"), ("build-result", "0.2"), ("next-id-report", "0.1"),
        ("config", "0.4"), ("report", "0.4"), ("rules", "0.3"), ("policies", "0.3"),
        ("build-result", "0.3"), ("traceability", "0.2"),
        # M3.4 document-aware successors (RSP-ADR-014); released versions unchanged.
        ("artifacts", "0.3"), ("report", "0.5"), ("report", "0.6"),
        ("build-result", "0.4"), ("build-result", "0.5"),
        # M3.5 configuration 0.5 and project-document successors; released versions unchanged.
        ("config", "0.5"), ("report", "0.7"), ("report", "0.8"),
        ("build-result", "0.6"), ("build-result", "0.7"),
    }
    for schema in VERSIONED_SCHEMAS.values():
        Draft202012Validator.check_schema(schema)
        assert REGISTRY.resolver().lookup(schema["$id"]).contents == schema
