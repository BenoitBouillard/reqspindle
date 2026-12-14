"""Candidate and declaration oracles for RSP-TST-019, 022, 023, 025–029."""

from copy import deepcopy
from itertools import product
import json

import pytest

from conftest import cli
from harness import payload
from test_policies import execute

STATUSES = ("draft", "in_review", "approved", "obsolete")
SUFFIX = {
    "actor": "ACT", "use_case": "UC", "requirement": "REQ", "component": "CMP",
    "interface": "IFC", "risk": "RSK", "decision": "ADR", "test_case": "TST",
    "test_execution": "EXE",
}
# Independent candidate table from the approved rules contract.
COMPLETENESS = (
    ("ACTOR_UNUSED", "actor", "incoming", "involves", "use_case", True),
    ("USE_CASE_WITHOUT_ACTOR", "use_case", "outgoing", "involves", "actor", True),
    ("USE_CASE_WITHOUT_REQUIREMENT", "use_case", "incoming", "addresses", "requirement", True),
    ("REQUIREMENT_WITHOUT_ORIGIN", "requirement", "outgoing", "addresses", "use_case", True),
    ("REQUIREMENT_WITHOUT_ALLOCATION", "requirement", "outgoing", "allocated_to", "component", True),
    ("COMPONENT_UNUSED", "component", "incoming", "allocated_to", "requirement", False),
    ("INTERFACE_WITHOUT_COMPONENT", "interface", "outgoing", "connects", "component", True),
    ("INTERFACE_WITHOUT_REQUIREMENT", "interface", "incoming", "allocated_to", "requirement", False),
    ("RISK_WITHOUT_MITIGATION", "risk", "incoming", "mitigates", "requirement", False),
    ("DECISION_WITHOUT_SUBJECT", "decision", "outgoing", "documents", "requirement", False),
)
ENDPOINTS = (
    ("involves", "use_case", "actor"), ("addresses", "requirement", "use_case"),
    ("derives_from", "requirement", "requirement"), ("allocated_to", "requirement", "component"),
    ("connects", "interface", "component"), ("verifies", "test_case", "requirement"),
    ("executes", "test_execution", "test_case"), ("documents", "decision", "requirement"),
    ("mitigates", "requirement", "risk"),
    ("allocated_to", "requirement", "interface"),
    ("documents", "decision", "component"), ("documents", "decision", "interface"),
)
APPROVAL_RULES = {
    "addresses": ("APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE", "warning"),
    "derives_from": ("APPROVED_REQUIREMENT_FROM_UNAPPROVED", "warning"),
    "allocated_to": ("APPROVED_REQUIREMENT_UNAPPROVED_ALLOCATION", "off"),
}
REFERENCE = "ACTIVE_ARTIFACT_REFERENCES_OBSOLETE"


def item(kind, number, status):
    return {"id": f"SYS-{SUFFIX[kind]}-{number:03}", "type": kind, "status": status,
            **({"method": "manual"} if kind == "test_case" else {})}


def as_graph(records, edges=()):
    records = {record["id"]: deepcopy(record) for record in records}
    incoming = {key: [] for key in records}
    for source, kind, target in sorted(edges):
        outgoing = records[source].setdefault("relationships", [])
        incoming[target].append({"source": source, "edge_index": len(outgoing)})
        outgoing.append({"type": kind, "target": target})
    return {"artifacts": [
        {"location": {"source": "src", "path": f"{key}.yaml"}, "record": record}
        for key, record in sorted(records.items())
    ], "incoming": incoming}


def result_for(snapshot, code):
    return next(row for row in snapshot.policy_results if row["rule"] == code)


def assert_population(snapshot, code, **expected):
    result = result_for(snapshot, code)
    assert result["summary"] == {key: expected.get(key, 0) for key in
                                ("passed", "violated", "waived", "disabled", "not_applicable")}
    assert sum(result["violations_by_severity"].values()) == expected.get("violated", 0)


@pytest.mark.parametrize(("code", "kind", "direction", "edge_kind", "other_kind", "warns"), COMPLETENESS)
@pytest.mark.parametrize("status", STATUSES)
@pytest.mark.parametrize("scenario", ("alone", "context", "linked", "obsolete", "explicit"))
def test_completeness_table(code, kind, direction, edge_kind, other_kind, warns, status, scenario):
    candidate = item(kind, 1, status)
    other = item(other_kind, 2, "obsolete" if scenario == "obsolete" else "draft")
    records = [candidate] if scenario in ("alone", "explicit") else [candidate, other]
    edges = []
    if scenario in ("linked", "obsolete"):
        source, target = (candidate, other) if direction == "outgoing" else (other, candidate)
        edges.append((source["id"], edge_kind, target["id"]))
    overrides = {code: {"severity": "info"}} if scenario == "explicit" else {}
    result = execute(as_graph(records, edges), overrides, [])
    if scenario == "explicit":
        outcome = "violated"
    elif status in ("draft", "obsolete") or not warns:
        outcome = "disabled"
    else:
        outcome = {"alone": "not_applicable", "context": "violated",
                   "linked": "passed", "obsolete": "not_applicable"}[scenario]
    assert_population(result, code, **{outcome: 1})


@pytest.mark.parametrize(("edge_kind", "source_kind", "target_kind"), ENDPOINTS)
@pytest.mark.parametrize(("source_status", "target_status"), list(product(STATUSES, repeat=2)))
@pytest.mark.parametrize("override", [None, "error", "off"])
def test_lifecycle_table(edge_kind, source_kind, target_kind, source_status, target_status, override):
    source, target = item(source_kind, 1, source_status), item(target_kind, 2, target_status)
    graph = as_graph([source, target], [(source["id"], edge_kind, target["id"])])
    approval = APPROVAL_RULES.get(edge_kind)
    overrides = {REFERENCE: {"severity": override}} if override else {}
    if approval and override:
        overrides[approval[0]] = {"severity": override, "by_status": {"draft": "info"}}
    run = execute(graph, overrides, [])
    outcome = ("not_applicable" if source_status == "obsolete" else
               "disabled" if override == "off" else
               "violated" if target_status == "obsolete" else "passed")
    assert_population(run, REFERENCE, **{outcome: 1})
    if outcome == "violated":
        assert result_for(run, REFERENCE)["violations_by_severity"][override or "warning"] == 1
    if approval:
        rule, default = approval
        outcome = ("not_applicable" if source_status != "approved" or target_status == "obsolete" else
                   "disabled" if (override or default) == "off" else
                   "passed" if target_status == "approved" else "violated")
        assert_population(run, rule, **{outcome: 1})
        if outcome == "violated":
            assert result_for(run, rule)["violations_by_severity"][override or default] == 1


def test_origin_activation_and_lifecycle_independence():
    parent, child = item("requirement", 1, "draft"), item("requirement", 2, "approved")
    standalone = execute(as_graph([child]), {}, [])
    assert standalone.diagnostics == ()
    inheritance = execute(as_graph([parent, child], [(child["id"], "derives_from", parent["id"])]), {}, [])
    assert [item["code"] for item in inheritance.diagnostics] == ["APPROVED_REQUIREMENT_FROM_UNAPPROVED"]
    assert_population(inheritance, "REQUIREMENT_WITHOUT_ORIGIN", disabled=1, not_applicable=1)
    active_case = item("use_case", 1, "draft")
    contextual = execute(as_graph([parent, child, active_case],
                                  [(child["id"], "derives_from", parent["id"])]), {}, [])
    assert_population(contextual, "REQUIREMENT_WITHOUT_ORIGIN", disabled=1, passed=1)


@pytest.mark.parametrize(("scenario", "expected"), [
    ("missing-source", "artifact_missing"), ("missing-target", "relationship_missing"),
    ("no-edge", "relationship_missing"), ("intrinsic", "rule_not_applicable"),
    ("disabled", "rule_disabled"), ("passes", "violation_absent"),
    ("matches", None),
])
def test_waiver_hygiene_precedence(scenario, expected):
    source = item("requirement", 1, "obsolete" if scenario == "intrinsic" else "approved")
    target = item("requirement", 2, "obsolete" if scenario == "matches" else "approved")
    records = [source, target]
    edges = [(source["id"], "derives_from", target["id"])]
    if scenario in ("missing-source", "missing-target", "no-edge"):
        edges = []
        if scenario != "no-edge":
            records = [target] if scenario == "missing-source" else [source]
    waiver = {"rule": REFERENCE, "artifact": source["id"], "rationale": "Historical.",
              "relationship": {"type": "derives_from", "target": target["id"]}}
    overrides = {REFERENCE: {"severity": "off"}} if scenario not in ("passes", "matches") else {}
    data = execute(as_graph(records, edges), overrides, [waiver])
    hygiene = [diagnostic for diagnostic in data.diagnostics if diagnostic["code"] == "WAIVER_UNUSED"]
    if expected is None:
        assert hygiene == []
        assert_population(data, "WAIVER_UNUSED", passed=1)
        assert_population(data, REFERENCE, waived=1)
    else:
        assert [diag["reason"] for diag in hygiene] == [expected]
        assert hygiene[0]["identity"]["relationship"] == waiver["relationship"]
        assert_population(data, "WAIVER_UNUSED", violated=1)


def test_edge_waiver_is_exact_persistent_and_path_independent():
    source = item("requirement", 1, "approved")
    targets = [item("requirement", number, "obsolete") for number in (2, 3)]
    edges = [(source["id"], "derives_from", target["id"]) for target in targets]
    waiver = {"rule": REFERENCE, "artifact": source["id"], "rationale": "Long! " * 20_000,
              "relationship": {"type": "derives_from", "target": targets[0]["id"]}}
    graph = as_graph([source, *targets], edges)
    for severity in ("error", "off", "info"):
        graph["artifacts"][0]["location"]["path"] += "-moved"
        snapshot = execute(graph, {REFERENCE: {"severity": severity}}, [waiver])
        if severity == "off":
            assert_population(snapshot, REFERENCE, disabled=2)
            assert snapshot.diagnostics[0]["reason"] == "rule_disabled"
        else:
            assert_population(snapshot, REFERENCE, waived=1, violated=1)
            waived = next(diag for diag in snapshot.diagnostics if diag["outcome"] == "waived")
            assert waived["identity"]["relationship"] == waiver["relationship"]
            assert waived["severity"] == severity and waived["rationale"] == waiver["rationale"]


def test_waiver_fix_and_recurrence():
    candidate = item("requirement", 1, "approved")
    component = item("component", 1, "approved")
    waiver = {"rule": "REQUIREMENT_WITHOUT_ALLOCATION", "artifact": candidate["id"],
              "rationale": "Applies across components."}
    overrides = {waiver["rule"]: {"severity": "error"}}
    absent = as_graph([candidate, component])
    implemented = as_graph([candidate, component], [(candidate["id"], "allocated_to", component["id"])])
    phases = [execute(graph, overrides, [waiver]) for graph in (absent, implemented, absent)]
    assert [phase.waived for phase in phases] == [1, 0, 1]
    assert phases[1].diagnostics[0]["reason"] == "violation_absent"
    context = execute(as_graph([candidate]), {}, [waiver])
    assert context.diagnostics[0]["reason"] == "rule_not_applicable"


@pytest.mark.parametrize(("code", "kind", "direction", "relation", "other_kind"), [
    ("REQUIREMENT_WITHOUT_ORIGIN", "requirement", "outgoing", "derives_from", "requirement"),
    ("REQUIREMENT_WITHOUT_ALLOCATION", "requirement", "outgoing", "allocated_to", "interface"),
    ("COMPONENT_UNUSED", "component", "incoming", "connects", "interface"),
    ("DECISION_WITHOUT_SUBJECT", "decision", "outgoing", "documents", "component"),
    ("DECISION_WITHOUT_SUBJECT", "decision", "outgoing", "documents", "interface"),
])
@pytest.mark.parametrize("scenario", ["mixed", "obsolete_only", "explicit_off"])
def test_alternative_completeness_edges(code, kind, direction, relation, other_kind, scenario):
    candidate = item(kind, 1, "approved")
    eligible = item(other_kind, 2, "approved")
    obsolete = item(other_kind, 3, "obsolete")
    settings = {code: {"severity": "info",
                       "by_status": {"approved": "off"} if scenario == "explicit_off" else {"draft": "off"}}}

    def edge(other):
        return ((candidate["id"], relation, other["id"]) if direction == "outgoing"
                else (other["id"], relation, candidate["id"]))

    edges = [edge(obsolete)]
    if scenario != "obsolete_only":
        edges.append(edge(eligible))
    result = execute(as_graph([candidate, eligible, obsolete], edges), settings, [])
    row = result_for(result, code)["summary"]
    if scenario == "explicit_off":
        assert row["disabled"] == (2 if kind == other_kind else 1)
    elif scenario == "mixed":
        assert row["passed"] == 1
    else:
        matches = [d for d in result.diagnostics if d["code"] == code]
        assert candidate["id"] in [d["artifact_id"] for d in matches]
        assert row["passed"] == 0


def test_installed_mixed_policy_results(project_factory):
    project = project_factory()
    for path in (project / "artifacts").iterdir():
        path.unlink()
    config = {"config_version": "0.2", "project": "Mixed", "sources": [
        {"key": "src", "path": ".", "namespaces": ["SYS"], "include": ["artifacts/*.yaml"]}]}
    (project / "reqspindle.yaml").write_text(json.dumps(config), encoding="utf-8")
    req, parent = item("requirement", 1, "approved"), item("requirement", 2, "draft")
    interface = item("interface", 1, "obsolete")
    component = item("component", 1, "approved")
    req["relationships"] = [{"type": "allocated_to", "target": interface["id"]},
                            {"type": "derives_from", "target": parent["id"]}]
    parent["relationships"] = [{"type": "allocated_to", "target": component["id"]}]
    records = [req, parent, interface, component]
    for record in records:
        record.update(title="Fixture", description="Mixed direct and indirect links.")
    (project / "artifacts" / "mixed.yaml").write_text(
        json.dumps({"schema_version": "0.1", "artifacts": records}), encoding="utf-8")
    report = payload(cli(project), "validate", 0)
    assert {(d["code"], d["artifact_id"], d["severity"]) for d in report["diagnostics"]} == {
        ("ACTIVE_ARTIFACT_REFERENCES_OBSOLETE", req["id"], "warning"),
        ("APPROVED_REQUIREMENT_FROM_UNAPPROVED", req["id"], "warning"),
        ("REQUIREMENT_WITHOUT_ALLOCATION", req["id"], "warning"),
    }
    rows = {r["rule"]: {k: v for k, v in r["summary"].items() if v}
            for r in report["policy_results"]}
    assert rows == {
        "ACTIVE_ARTIFACT_REFERENCES_OBSOLETE": {"passed": 2, "violated": 1},
        "ACTOR_UNUSED": {}, "APPROVED_REQUIREMENT_FROM_UNAPPROVED": {"violated": 1},
        "APPROVED_REQUIREMENT_UNAPPROVED_ALLOCATION": {"not_applicable": 2},
        "APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE": {}, "COMPONENT_UNUSED": {"disabled": 1},
        "DECISION_WITHOUT_SUBJECT": {}, "INTERFACE_WITHOUT_COMPONENT": {"disabled": 1},
        "INTERFACE_WITHOUT_REQUIREMENT": {"disabled": 1},
        "REQUIREMENT_WITHOUT_ALLOCATION": {"disabled": 1, "violated": 1},
        "REQUIREMENT_WITHOUT_ORIGIN": {"disabled": 1, "not_applicable": 1},
        "REQUIREMENT_WITHOUT_TEST_COVERAGE": {"not_applicable": 2},
        "RISK_WITHOUT_MITIGATION": {}, "USE_CASE_WITHOUT_ACTOR": {},
        "USE_CASE_WITHOUT_REQUIREMENT": {}, "WAIVER_UNUSED": {},
    }


def test_interface_only_context_activates_default_allocation():
    req = item("requirement", 1, "approved")
    interface = item("interface", 1, "approved")
    result = execute(as_graph([req, interface]), {}, [])
    assert_population(result, "REQUIREMENT_WITHOUT_ALLOCATION", violated=1)
    assert result_for(result, "REQUIREMENT_WITHOUT_ALLOCATION")["violations_by_severity"]["warning"] == 1
