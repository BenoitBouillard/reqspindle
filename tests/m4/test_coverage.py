"""Identity-based candidate checks for RSP-TST-214–216/219–221/229."""

from collections import Counter

import pytest
import yaml

from reqspindle.configuration import decode_common, resolve_engineering
from reqspindle.coverage import compute_coverage, project_coverage, ratio
from reqspindle.decomposition import check_cycles
from reqspindle.evaluation import Evaluation
from reqspindle.graph import Collection
from reqspindle.policies import evaluate_policies
from reqspindle.report import Problem, location
from reqspindle.restitution import select_diagnostics
from reqspindle.rules import TEST_COVERAGE


def record(kind, number, status, **fields):
    prefix = {"requirement": "REQ", "test_case": "TST", "test_execution": "EXE"}[kind]
    return {"id": f"DEMO-{prefix}-{number:03d}", "type": kind, "status": status,
            "title": "Title", "description": "Description", **fields}


def req(number, status="approved", parents=()):
    return record("requirement", number, status, relationships=[
        {"type": "derives_from", "target": f"DEMO-REQ-{parent:03d}"} for parent in parents
    ])


def case_record(number, status, method, targets):
    return record("test_case", number, status, method=method, level="unit",
                  steps=["Observe"], expected=["Observed"], relationships=[
                      {"type": "verifies", "target": f"DEMO-REQ-{target:03d}"}
                      for target in targets
                  ])


DIAMOND = [
    req(1), req(2, parents=(1,)), req(3, "in_review", (1,)), req(4, parents=(2, 3)),
    req(5), req(6), req(7, "draft", (1,)), req(8, "obsolete", (1,)),
    case_record(1, "approved", "manual", (2, 4)),
    case_record(2, "approved", "automated", (3, 4, 6)),
    case_record(3, "draft", "manual", (5,)),
    case_record(4, "obsolete", "automated", (5,)),
    case_record(5, "in_review", "manual", (7,)),
]


def configuration(revision="0.2", policies=None, waivers=()):
    data = {"config_version": revision, "project": "Demo",
            "sources": [{"key": "demo", "path": ".", "include": ["*.yaml"],
                         "namespaces": ["DEMO"]}]}
    if policies is not None:
        data["policies"] = policies
    if waivers:
        data["waivers"] = list(waivers)
    return resolve_engineering(decode_common(yaml.safe_dump(data).encode()))


def evaluate(records, policies=None, waivers=()):
    run = Evaluation(configuration=configuration(policies=policies, waivers=waivers))
    collection = Collection(run, ["DEMO"])
    collection.add(records, location("demo", "graph.yaml"))
    graph = collection.resolve()
    assert run.diagnostics == []
    order = check_cycles(graph, run)
    assert run.integrity != "invalid"
    facts = compute_coverage(graph, order)
    results, ledger, uses = evaluate_policies(graph, run, facts)
    return run, facts, results, ledger, uses


def test_diamond_and_inert_execution():
    _, facts, _, _, _ = evaluate(DIAMOND)
    assert project_coverage(facts)["global"] == {
        "state": "applicable", "assessed": 5, "covered": 3, "uncovered": 2,
        "percent": "60.00", "excluded": {"draft": 1, "in_review": 1, "obsolete": 1},
        "missing": {"no_test_links": 1, "ineligible_only": 1},
        "methods": {"manual_only": 1, "automated_only": 1, "both": 1, "uncovered": 2},
    }
    assert [fact.descendants for fact in facts.values()] == [
        (2, 2), (1, 1), (1, 1), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0)
    ]
    assert [fact.mask for fact in facts.values()] == [0, 1, 2, 3, 0, 2, 0, 0]
    for outcome in ("pass", "fail", "skipped", "error"):
        execution = record("test_execution", 1, "approved", outcome=outcome,
                           executed_at="2026-01-01T12:00:00Z",
                           evidence="https://example.test/opaque",
                           test_definition_commit="a"*40,
                           configuration={"software": [{"key": "demo", "commit": "b"*40}]},
                           relationships=[{"type": "executes", "target": "DEMO-TST-004"}])
        assert evaluate([*DIAMOND, execution])[1] == facts


@pytest.mark.parametrize(("assessed", "covered", "percent"), [
    (32, 1, "3.13"), (1, 0, "0.00"), (20001, 20000, "100.00"), (0, 0, None)
])
def test_exact_rounding(assessed, covered, percent):
    assert ratio(assessed, covered)["percent"] == percent


@pytest.mark.parametrize(("overrides", "outcome", "severity", "origin"), [
    ({}, "violated", "warning", "built_in"),
    ({"severity": "info"}, "violated", "info", "global"),
    ({"severity": "off", "by_status": {"approved": "error"}}, "violated", "error", "status"),
    ({"severity": "error", "by_status": {"approved": "warning"}}, "violated", "warning", "status"),
    ({"severity": "warning", "by_status": {"approved": "off"}}, "disabled", "off", "status"),
])
def test_policy_precedence(overrides, outcome, severity, origin):
    _, facts, results, ledger, _ = evaluate(DIAMOND, {TEST_COVERAGE: overrides} if overrides else None)
    assert facts == evaluate(DIAMOND)[1]
    assert [ledger[i]["outcome"] for i in (0, 4)] == [outcome, outcome]
    assert all((ledger[i]["severity"], ledger[i]["origin"]) == (severity, origin) for i in (0, 4))
    assert all(ledger[i]["reason"] == "intrinsic" for i in (2, 6, 7))
    counters = next(row["summary"] for row in results if row["rule"] == TEST_COVERAGE)
    assert +Counter(counters) == Counter(row["outcome"] for row in ledger)


def waiver(number):
    return {"rule": TEST_COVERAGE, "artifact": f"DEMO-REQ-{number:03d}", "rationale": "Reason"}


@pytest.mark.parametrize(("status", "reason"), [
    (None, "context"), ("obsolete", "context"), ("draft", None),
    ("in_review", None), ("approved", None),
])
def test_context_and_explicit_bypass(status, reason):
    records = [req(1), req(2, "draft")]
    if status:
        records.append(case_record(1, status, "manual", (2,)))
    _, _, _, ledger, uses = evaluate(records, waivers=[waiver(1)])
    assert ledger[0]["reason"] == reason
    assert uses[0]["unused_reason"] == ("rule_not_applicable" if reason else None)
    for severity in ("info", "warning", "error", "off"):
        ledger = evaluate(records, {TEST_COVERAGE: {"severity": severity}})[3]
        assert ledger[0]["outcome"] == ("disabled" if severity == "off" else "violated")


def test_exact_usage_independent_of_hygiene_and_clipping():
    waivers = [waiver(number) for number in (1, 2, 3, 9)]
    _, _, _, ledger, uses = evaluate(DIAMOND, {"WAIVER_UNUSED": {"severity": "off"}}, waivers)
    assert ledger[0]["waiver_identity"] == {"rule": TEST_COVERAGE, "artifact": "DEMO-REQ-001"}
    assert [row["unused_reason"] for row in uses] == [
        None, "violation_absent", "rule_not_applicable", "artifact_missing"
    ]

    records = [req(i) for i in range(2001, 3003)] + [req(3003, "draft"),
                                                case_record(1, "draft", "manual", (3003,))]
    run, _, results, ledger, uses = evaluate(
        records, {TEST_COVERAGE: {"severity": "error"}}, [waiver(3002)]
    )
    selected = select_diagnostics(run.diagnostics)
    assert len(run.diagnostics) == 1002
    assert [item["artifact_id"] for item in selected] == [req(i)["id"] for i in range(2001, 3001)]
    assert ledger[1000]["outcome"] == "violated"
    assert ledger[1001]["outcome"] == "waived"
    assert uses[0]["usage"] == "used"
    rule = next(row for row in results if row["rule"] == TEST_COVERAGE)
    assert rule["violations_by_severity"] == {"error": 1001, "warning": 0, "info": 0}


@pytest.mark.parametrize("version", ["0.2", "0.3"])
def test_configuration_admits_only_exact_coverage_waivers(version):
    config = configuration(version, {TEST_COVERAGE: {"by_status": {"approved": "error"}}},
                           [waiver(1)])
    assert config.waivers == [waiver(1)]
    assert next(row for row in config.settings if row["rule"] == TEST_COVERAGE)["settings"] == [
        {"status": "approved", "severity": "error", "origin": "status", "bypass_context": True}
    ]
    for bad in (dict(waiver(1), artifact="DEMO-TST-001"), dict(waiver(1), rationale=" "),
                dict(waiver(1), relationship={"type": "addresses", "target": "DEMO-UC-001"})):
        with pytest.raises(Problem, match="CONFIG_INVALID"):
            configuration(version, waivers=[bad])
