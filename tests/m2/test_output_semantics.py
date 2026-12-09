"""Semantic joins, schema mutations and fault boundaries for TST-028–032."""

from copy import deepcopy
import os
from pathlib import Path
import subprocess
import sysconfig

import pytest

from conftest import cli
from harness import payload
from reqspindle import engine, restitution
from reqspindle.filesystem import Directory
from reqspindle.schema import VERSIONED_SCHEMAS, validator


def verify_normal(data):
    graph = data["graph"]
    records = {row["record"]["id"]: row for row in graph["artifacts"]}
    assert list(records) == sorted(records) == list(graph["incoming"])
    incoming = {key: [] for key in records}
    edge_count = 0
    edge_types = {}
    kind_counts = {}
    for key, row in records.items():
        artifact = row["record"]
        kind_counts[artifact["type"]] = kind_counts.get(artifact["type"], 0) + 1
        edges = artifact.get("relationships", ())
        keys = [(edge["type"], edge["target"]) for edge in edges]
        assert keys == sorted(set(keys))
        for index, edge in enumerate(edges):
            incoming[edge["target"]].append({"source": key, "edge_index": index})
            edge_count += 1
            edge_types[edge["type"]] = edge_types.get(edge["type"], 0) + 1
    assert incoming == graph["incoming"]
    assert sorted(row["rule"] for row in data["effective_policies"]) == [
        row["rule"] for row in data["policy_results"]]
    codes = {
        "ACTOR_UNUSED": kind_counts.get("actor", 0),
        "USE_CASE_WITHOUT_ACTOR": kind_counts.get("use_case", 0),
        "USE_CASE_WITHOUT_REQUIREMENT": kind_counts.get("use_case", 0),
        "REQUIREMENT_WITHOUT_ORIGIN": kind_counts.get("requirement", 0),
        "REQUIREMENT_WITHOUT_ALLOCATION": kind_counts.get("requirement", 0),
        "COMPONENT_UNUSED": kind_counts.get("component", 0),
        "INTERFACE_WITHOUT_COMPONENT": kind_counts.get("interface", 0),
        "INTERFACE_WITHOUT_REQUIREMENT": kind_counts.get("interface", 0),
        "RISK_WITHOUT_MITIGATION": kind_counts.get("risk", 0),
        "DECISION_WITHOUT_SUBJECT": kind_counts.get("decision", 0),
        "ACTIVE_ARTIFACT_REFERENCES_OBSOLETE": edge_count,
        "APPROVED_REQUIREMENT_FROM_UNAPPROVED": edge_types.get("derives_from", 0),
        "APPROVED_REQUIREMENT_UNAPPROVED_ALLOCATION": edge_types.get("allocated_to", 0),
        "APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE": edge_types.get("addresses", 0),
        "WAIVER_UNUSED": len(data["waivers"]),
    }
    assert [row["rule"] for row in data["policy_results"]] == sorted(codes)
    summary = data["summary"]
    rows = data["policy_results"]
    for row in rows:
        assert sum(row["summary"].values()) == codes[row["rule"]]
        assert sum(row["violations_by_severity"].values()) == row["summary"]["violated"]
    for word in ("error", "warning", "info"):
        assert summary[word + "s"] == sum(row["violations_by_severity"][word] for row in rows)
    assert summary["waived"] == sum(row["summary"]["waived"] for row in rows)
    counts = data["diagnostic_counts"]
    assert counts["detected"] == counts["exported"] + counts["omitted"] == sum(
        summary[key] for key in ("errors", "warnings", "infos", "waived"))
    assert counts["exported"] == len(data["diagnostics"])
    assert data["diagnostics_complete"] == (counts["omitted"] == 0)
    for diag in data["diagnostics"]:
        identity = diag["identity"]
        assert diag["artifact_id"] == identity["artifact"]
        assert diag["code"] == identity["rule"]
        if diag["outcome"] == "waived":
            matches = [waiver for waiver in data["waivers"]
                       if all(waiver.get(key) == identity.get(key)
                              for key in ("rule", "artifact", "relationship"))]
            assert len(matches) == 1
            assert diag.get("rationale", matches[0]["rationale"]) == matches[0]["rationale"]


def test_semantic_joins_and_schema_mutations(project_factory):
    project = project_factory("all-types")
    initial = payload(cli(project), "validate", 0)
    verify_normal(initial)
    config = project / "reqspindle.yaml"
    text = config.read_text(encoding="utf-8").replace("0.1", "0.2")
    config.write_text(text + "\npolicies: {REQUIREMENT_WITHOUT_ORIGIN: {severity: error}}\n",
                      encoding="utf-8")
    config.write_text(config.read_text(encoding="utf-8") +
                      "waivers: [{rule: ACTOR_UNUSED, artifact: OTHER-ACT-001, rationale: Future.}]\n",
                      encoding="utf-8")
    result = payload(cli(project), "validate", 0)
    verify_normal(result)
    assert any(diag.get("reason") == "artifact_missing" for diag in result["diagnostics"])
    schema = validator(VERSIONED_SCHEMAS["report", "0.2"])
    wrong = deepcopy(result)
    wrong["evaluation_complete"] = False
    assert not schema.is_valid(wrong)
    wrong = deepcopy(result)
    wrong["policy_results"][0]["violations_by_severity"]["error"] = 1
    assert not schema.is_valid(wrong)
    wrong = deepcopy(result)
    wrong["policy_results"][0]["summary"]["passed"] += 1
    with pytest.raises(AssertionError):
        verify_normal(wrong)


def test_policies_only_opens_fixed_configuration(project_factory, monkeypatch):
    project = project_factory(initialize=False)
    (project / "artifacts/health-check.md").write_bytes(b"bad: [")
    original = Directory.file
    opened = []

    def spy(self, name):
        opened.append(name)
        return original(self, name)

    def unexpected(*args):
        pytest.fail("A configuration-only invocation probed Git or artifacts")

    monkeypatch.setattr(Directory, "file", spy)
    monkeypatch.setattr(Directory, "names", unexpected)
    monkeypatch.setattr(Directory, "contains", unexpected)
    monkeypatch.setattr(engine, "inspect", unexpected)
    state = engine.inspect_policies(project)
    assert state.configuration is not None
    assert opened == ["reqspindle.yaml"]
    assert state.provenance is None and state.files == 0


@pytest.mark.skipif(os.name == "nt", reason="Closed-pipe probe uses POSIX file descriptors")
def test_real_closed_stdout_pipe(project_factory):
    project = project_factory()
    read, write = os.pipe()
    os.close(read)
    try:
        executable = Path(sysconfig.get_path("scripts")) / "reqspindle"
        result = subprocess.run([executable, "validate", "--format", "json", "--project", str(project)],
                                cwd=project.parent, stdout=write, stderr=subprocess.PIPE)
    finally:
        os.close(write)
    assert result.returncode == 2 and result.stderr == b""


def test_cycle_full_and_clipped_schema_and_retained_fact(project_factory, monkeypatch):
    project = project_factory("all-types")
    file = project / "artifacts/catalogue.yaml"
    content = file.read_text(encoding="utf-8")
    file.write_text(content.replace(
        "      - {type: addresses, target: ALL-UC-001}",
        "      - {type: addresses, target: ALL-UC-001}\n"
        "      - {type: derives_from, target: ALL-REQ-002}",
    ), encoding="utf-8")
    full = payload(cli(project), "validate", 1)
    schema = validator(VERSIONED_SCHEMAS["report", "0.2"])
    for change in (None, {"source": None, "path": None}):
        wrong = deepcopy(full)
        wrong["diagnostics"][0]["location"] = change
        assert not schema.is_valid(wrong)
    clipped = deepcopy(full)
    diag = clipped["diagnostics"][0]
    diag["details_complete"] = False
    diag["related_locations"] = []
    diag["details"].update(members=[], relationships=[], member_locations=[], cycle_example=None)
    schema.validate(clipped)

    def interrupted(*args):
        raise RuntimeError

    from reqspindle import decomposition
    monkeypatch.setattr(decomposition, "cycle_details", interrupted)
    snapshot, cleanup_failed = engine.validate_project(project)
    assert not cleanup_failed
    code, report = restitution.validation_report(snapshot)
    schema.validate(report)
    assert code == 2 and report["integrity"] == "invalid"
    assert report["evaluation_complete"] is False
    assert [item["code"] for item in report["diagnostics"]] == ["INTERNAL_FAILURE"]
    assert report["summary"]["artifacts"] == 11
