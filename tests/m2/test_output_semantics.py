"""Semantic joins, schema mutations and fault boundaries for TST-028–032."""

from collections import Counter
from copy import deepcopy
import json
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
    settings = {row["rule"]: row["settings"] for row in data["effective_policies"]}
    assert list(settings) == sorted(settings) == [row["rule"] for row in data["policy_results"]]
    assert len(settings) == len(data["effective_policies"]) == 16
    codes = {
        "ACTOR_UNUSED": kind_counts.get("actor", 0),
        "USE_CASE_WITHOUT_ACTOR": kind_counts.get("use_case", 0),
        "USE_CASE_WITHOUT_REQUIREMENT": kind_counts.get("use_case", 0),
        "REQUIREMENT_WITHOUT_ORIGIN": kind_counts.get("requirement", 0),
        "REQUIREMENT_WITHOUT_TEST_COVERAGE": kind_counts.get("requirement", 0),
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
    lifecycle = {
        "ACTIVE_ARTIFACT_REFERENCES_OBSOLETE": None,
        "APPROVED_REQUIREMENT_FROM_UNAPPROVED": "derives_from",
        "APPROVED_REQUIREMENT_UNAPPROVED_ALLOCATION": "allocated_to",
        "APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE": "addresses",
    }
    statuses = ["draft", "in_review", "approved", "obsolete"]
    for rule, rows in settings.items():
        expected = statuses
        if rule == "WAIVER_UNUSED":
            expected = [None]
            assert rows[0]["origin"] in {"built_in", "global"} and not rows[0]["bypass_context"]
        elif rule == "REQUIREMENT_WITHOUT_TEST_COVERAGE":
            expected = ["approved"]
        elif rule in lifecycle:
            expected = statuses[:3] if lifecycle[rule] is None else ["approved"]
        assert [row["status"] for row in rows] == expected
    seen = set()
    exported = Counter()
    for diag in data["diagnostics"]:
        identity = diag["identity"]
        artifact = identity["artifact"]
        rule = identity["rule"]
        edge = identity.get("relationship")
        hygiene = rule == "WAIVER_UNUSED"
        original_rule = identity["waiver_rule"] if hygiene else rule
        entry = records.get(artifact)
        assert diag["artifact_id"] == artifact and diag["code"] == rule
        if hygiene:
            assert (entry is None) == (diag["reason"] == "artifact_missing")
        else:
            assert entry is not None
        assert diag["location"] == (entry["location"] if entry else None)
        assert (edge is not None) == (original_rule in lifecycle)
        if edge:
            if lifecycle[original_rule]:
                assert edge["type"] == lifecycle[original_rule]
            present = entry is not None and edge in entry["record"].get("relationships", ())
            assert present == (not hygiene or diag["reason"] not in {"artifact_missing", "relationship_missing"})
        key = (rule, original_rule, artifact, edge["type"] if edge else None, edge["target"] if edge else None)
        assert key not in seen
        seen.add(key)
        status = None if hygiene else entry["record"]["status"]
        assert diag["severity"] == next(row["severity"] for row in settings[rule] if row["status"] == status)
        exported[rule, diag["outcome"], diag["severity"]] += 1
        if hygiene or diag["outcome"] == "waived":
            matches = [waiver for waiver in data["waivers"]
                       if (waiver["rule"], waiver["artifact"], waiver.get("relationship"))
                       == (original_rule, artifact, edge)]
            assert len(matches) == 1
            if diag["outcome"] == "waived":
                if "rationale" in diag:
                    assert diag["rationale"] == matches[0]["rationale"]
                else:
                    assert not diag["details_complete"]
    for row in data["policy_results"]:
        rule = row["rule"]
        for severity, total in row["violations_by_severity"].items():
            observed = exported[rule, "violated", severity]
            assert observed <= total
            if data["diagnostics_complete"]:
                assert observed == total
        waived = sum(exported[rule, "waived", severity] for severity in ("error", "warning", "info"))
        assert waived <= row["summary"]["waived"]
        if data["diagnostics_complete"]:
            assert waived == row["summary"]["waived"]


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
    schema = validator(VERSIONED_SCHEMAS["report", "0.3"])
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
    schema = validator(VERSIONED_SCHEMAS["report", "0.3"])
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


def test_fixture_rejects_schema_valid_diagnostic_join_mutations(project_factory):
    project = project_factory()
    for path in (project / "artifacts").iterdir():
        path.unlink()
    rule = "ACTIVE_ARTIFACT_REFERENCES_OBSOLETE"
    origin = "DEMO-REQ-001"
    edge = {"type": "allocated_to", "target": "DEMO-CMP-001"}
    records = [
        {"id": origin, "type": "requirement", "status": "approved",
         "relationships": [edge, {"type": "allocated_to", "target": "DEMO-CMP-002"}]},
        {"id": edge["target"], "type": "component", "status": "obsolete"},
        {"id": "DEMO-CMP-002", "type": "component", "status": "approved"},
    ]
    for record in records:
        record.update(title="Fixture", description="Fixed ownership.")
        (project / "artifacts" / f'{record["id"]}.yaml').write_text(
            json.dumps({"schema_version": "0.1", "artifacts": [record]}), encoding="utf-8")
    config = project / "reqspindle.yaml"
    config.write_text(config.read_text(encoding="utf-8").replace("0.1", "0.2") +
                      f'\nwaivers: [{{rule: {rule}, artifact: {origin}, rationale: Preserve., '
                      'relationship: {type: allocated_to, target: DEMO-CMP-001}}]\n', encoding="utf-8")
    data = payload(cli(project), "validate", 0)
    verify_normal(data)
    [finding] = data["diagnostics"]
    assert finding["location"] == {"source": data["sources"][0]["key"],
                                   "path": "artifacts/DEMO-REQ-001.yaml"}
    assert finding["identity"] == {"rule": rule, "artifact": origin, "relationship": edge}
    assert finding["outcome"] == "waived" and finding["rationale"] == "Preserve."

    schema = validator(VERSIONED_SCHEMAS["report", "0.3"])
    for field, value in (
        ("location", {"source": finding["location"]["source"], "path": "docs/absent.yaml"}),
        ("identity", {**finding["identity"], "relationship": {**edge, "target": "DEMO-CMP-003"}}),
        ("rationale", "A different rationale."),
    ):
        wrong = deepcopy(data)
        wrong["diagnostics"][0][field] = value
        schema.validate(wrong)
        with pytest.raises(AssertionError):
            verify_normal(wrong)
    for field in ("policy_results", "effective_policies"):
        for duplicate in (True, False):
            wrong = deepcopy(data)
            wrong[field].pop()
            if duplicate:
                wrong[field].append(wrong[field][0])
            with pytest.raises(AssertionError):
                verify_normal(wrong)
    wrong = deepcopy(data)
    entries = next(r["settings"] for r in wrong["effective_policies"] if r["rule"] == rule)
    entries.reverse()
    with pytest.raises(AssertionError):
        verify_normal(wrong)


@pytest.mark.parametrize("status", ["success", "invalid"])
def test_operational_diagnostics_forbidden_in_normal_reports(project_factory, status):
    project = project_factory()
    if status == "invalid":
        (project / "artifacts" / "bad.yaml").write_bytes(b"bad: [")
    data = payload(cli(project), "validate", int(status == "invalid"))
    schema = validator(VERSIONED_SCHEMAS["report", "0.3"])
    for code in ("PROJECT_UNAVAILABLE", "INPUT_UNREADABLE", "GIT_UNAVAILABLE", "GIT_ROOT_INVALID",
                 "GIT_HEAD_UNRESOLVED", "GIT_INSPECTION_FAILED", "INTERNAL_FAILURE"):
        wrong = deepcopy(data)
        wrong["diagnostics"].append({
            "code": code, "severity": "error", "message": "Operational failure.",
            "artifact_id": None, "location": None, "related_locations": [],
            "related_location_count": 0, "details_complete": True,
        })
        assert not schema.is_valid(wrong), code


def test_second_cycle_detail_fault_preserves_first_cycle(project_factory, monkeypatch):
    from reqspindle import decomposition

    project = project_factory()
    for path in (project / "artifacts").iterdir():
        path.unlink()
    ids = [f"DEMO-REQ-{number:03}" for number in range(1, 5)]
    for index, artifact in enumerate(ids):
        record = {"id": artifact, "type": "requirement", "title": "Cycle", "description": "Fixture.",
                  "status": "approved",
                  "relationships": [{"type": "derives_from", "target": ids[index ^ 1]}]}
        (project / "artifacts" / f"{artifact}.yaml").write_text(
            json.dumps({"schema_version": "0.1", "artifacts": [record]}), encoding="utf-8")
    complete = payload(cli(project), "validate", 1)
    groups = {item["artifact_id"]: item for item in complete["diagnostics"]}
    assert set(groups) == {ids[0], ids[2]}
    originals = decomposition.cycle_details
    started = []

    def interrupted(group, members, *args):
        started.append(members[0])
        if len(started) == 2:
            raise OSError("second-group fixture fault")
        return originals(group, members, *args)

    monkeypatch.setattr(decomposition, "cycle_details", interrupted)
    snapshot, cleanup_failed = engine.validate_project(project)
    assert not cleanup_failed
    code, report = restitution.validation_report(snapshot)
    validator(VERSIONED_SCHEMAS["report", "0.3"]).validate(report)
    assert code == 2 and report["integrity"] == "invalid" and len(started) == 2
    assert report["evaluation_complete"] is False
    assert report["graph"] is None and report["policy_results"] is None
    assert report["diagnostic_counts"] == {"detected": 2, "exported": 2, "omitted": 0}
    assert report["diagnostics"][0]["code"] == "INTERNAL_FAILURE"
    assert report["diagnostics"][1] == groups[started[0]]
    assert report["summary"] == {**complete["summary"], "errors": 2}
    for key in ("project", "effective_policies", "waivers", "sources"):
        assert report[key] == complete[key]
