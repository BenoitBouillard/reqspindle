"""WP4 policy precedence, identity and atomic hygiene checks."""

import pytest

from reqspindle import policies
from reqspindle.decomposition import check_cycles
from reqspindle.evaluation import DiscoveryOutcome, Evaluation, ResolvedConfiguration, evaluate_stages
from reqspindle.rules import effective_settings
from test_integrity import graph


def execute(sample, overrides, declarations, run=None):
    if run is None:
        run = Evaluation()
    cfg = ResolvedConfiguration("Example", {}, [], 0, effective_settings(overrides), declarations)
    evaluate_stages(run, None, lambda root, state: cfg,
                    lambda root, state: ({"key": "src"}, None),
                    lambda root, state, git: DiscoveryOutcome("usable", ("data.yaml",)),
                    lambda root, paths, state: sample, check_cycles,
                    policies.evaluate_policies)
    return run.snapshot()


@pytest.mark.parametrize(("overrides", "outcome", "severity"), [
    ({}, "disabled", None),
    ({"severity": "info"}, "waived", "info"),
    ({"severity": "error", "by_status": {"obsolete": "off"}}, "disabled", None),
    ({"by_status": {"obsolete": "warning"}}, "waived", "warning"),
])
def test_completeness_precedence_and_exact_waiver(overrides, outcome, severity):
    code = "REQUIREMENT_WITHOUT_ALLOCATION"
    waiver = {"rule": code, "artifact": "SYS-REQ-001", "rationale": "System-wide."}
    snap = execute(graph({1: [], 2: []}), {code: overrides}, [waiver])
    rows = {row["rule"]: row for row in snap.policy_results}
    assert len(rows) == 16
    assert sum(rows[code]["summary"].values()) == 2
    if outcome == "waived":
        assert rows[code]["summary"]["waived"] == 1
        assert rows[code]["violations_by_severity"][severity] == 1
        assert snap.diagnostics[0]["rationale"] == waiver["rationale"]
        assert rows["WAIVER_UNUSED"]["summary"]["passed"] == 1
    else:
        assert rows[code]["summary"]["disabled"] == 2
        assert snap.diagnostics[0]["reason"] == "rule_disabled"


def test_lifecycle_and_hygiene_interruption(monkeypatch):
    sample = graph({1: [], 2: [1]})
    sample["artifacts"][1]["record"]["status"] = "approved"
    declaration = {"rule": "REQUIREMENT_WITHOUT_ALLOCATION",
                   "artifact": "SYS-REQ-003", "rationale": "Temporary."}
    committed = policies.record_outcome

    def interrupt(run, row, *args, **kwargs):
        if row["rule"] == "WAIVER_UNUSED":
            raise RuntimeError
        return committed(run, row, *args, **kwargs)

    monkeypatch.setattr(policies, "record_outcome", interrupt)
    snap = execute(sample, {}, [declaration])
    assert snap.integrity == "valid"
    assert snap.policy_results is None
    assert [item["code"] for item in snap.diagnostics] == [
        "ACTIVE_ARTIFACT_REFERENCES_OBSOLETE", "INTERNAL_FAILURE"]
    assert snap.warnings == snap.errors == 1
