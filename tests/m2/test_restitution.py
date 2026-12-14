"""WP5 evaluation and restitution faults and byte boundaries."""

import json

import pytest

from reqspindle import policies, restitution
from reqspindle.evaluation import Evaluation
from reqspindle.report import render_json
from reqspindle.schema import VERSIONED_SCHEMAS, validator
from reqspindle.transport import deliver
from test_selection_acceptance import canonical
from test_policies import execute
from test_integrity import graph


def assembled(snapshot, write, *, encode=render_json, flush=lambda: None):
    return deliver(lambda: restitution.validation_report(snapshot),
                   lambda: restitution.validation_report(snapshot, recovery=True),
                   encode, write, flush)


def collector():
    output = bytearray()

    def write(data):
        output.extend(data)
        return len(data)

    return output, write


@pytest.mark.parametrize("severity", [None, "error"])
@pytest.mark.parametrize("fault", ["selection", "encoding", "zero"])
def test_complete_recovery_retains_policy_state(monkeypatch, severity, fault):
    sample = graph({1: []})
    overrides = {"REQUIREMENT_WITHOUT_ALLOCATION": {"severity": severity}} if severity else {}
    run = Evaluation()
    execute(sample, overrides, [], run)
    run.provenance = {"key": "src", "commit": "a" * 40, "workspace": "dirty"}
    snapshot = run.snapshot()
    output, write = collector()

    def failing_encode(payload):
        if payload["status"] != "failure":
            raise ValueError
        return render_json(payload)

    def fail_selection(items):
        raise RuntimeError

    def fail_write_once(data):
        if not output and b"Report restitution failed." not in data.tobytes():
            return 0
        return write(data)

    if fault == "selection":
        monkeypatch.setattr(restitution, "select_diagnostics", fail_selection)
    assert assembled(snapshot, fail_write_once if fault == "zero" else write,
                     encode=failing_encode if fault == "encoding" else render_json) == 2
    payload = json.loads(output)
    validator(VERSIONED_SCHEMAS["report", "0.3"]).validate(payload)
    assert payload["evaluation_complete"]
    assert payload["policy_compliance"] == ("non_compliant" if severity else "compliant")
    assert payload["policy_results"] == snapshot.policy_results
    assert payload["summary"]["errors"] == (2 if severity else 1)
    assert payload["graph"] is None
    assert payload["diagnostics"] == [restitution.RECOVERY]


def test_evaluation_interruption_is_a_normal_failure_report(monkeypatch):
    def interrupted(*args, **kwargs):
        raise RuntimeError
    monkeypatch.setattr(policies, "record_outcome", interrupted)
    run = Evaluation()
    execute(graph({1: []}), {}, [], run)
    run.provenance = {"key": "src", "commit": "a" * 40, "workspace": "dirty"}
    output, write = collector()
    assert assembled(run.snapshot(), write) == 2
    payload = json.loads(output)
    validator(VERSIONED_SCHEMAS["report", "0.3"]).validate(payload)
    assert payload["integrity"] == "valid"
    assert not payload["evaluation_complete"]
    assert payload["policy_results"] is None
    assert payload["diagnostics"][0]["message"] == "Validation could not complete."


@pytest.mark.parametrize("fault", ["partial", "flush", "recovery"])
def test_transport_does_not_append_or_repeat(fault):
    calls = []

    def write(data):
        calls.append(data.tobytes())
        if fault == "partial" and len(calls) == 1:
            return 1
        if fault == "flush":
            return len(data)
        raise OSError

    def flush():
        raise OSError

    assert deliver(lambda: (0, {"normal": True}), lambda: (2, {"recovery": True}),
                   render_json, write, flush) == 2
    expected = {"partial": [b'{"normal":true}\n', b'"normal":true}\n'],
                "flush": [b'{"normal":true}\n'],
                "recovery": [b'{"normal":true}\n', b'{"recovery":true}\n']}
    assert calls == expected[fault]


@pytest.mark.parametrize("delta", [-1, 0, 1])
def test_exact_utf8_core_boundary(delta):
    run = Evaluation()
    run.add("ARTIFACT_ID_INVALID")
    item = run.diagnostics[0]
    item["message"] = 'é"'
    item["message"] += "a" * (65_536 + delta - len(canonical(item)))
    choice = restitution.reduce_item(item)
    assert (choice is not None) == (delta <= 0)
    if choice:
        assert choice == (item, 65_536 + delta)


def test_order_budget_stops_even_when_later_item_fits(monkeypatch):
    run = Evaluation()
    for path in ("a", "b", "c"):
        run.add("ARTIFACT_SCHEMA_INVALID", {"source": "src", "path": path})
    a, b, c = run.diagnostics
    b["message"] += "é" * 100
    monkeypatch.setattr(restitution, "ARRAY_LIMIT", len(render_json([a, c])) - 1)
    assert restitution.select_diagnostics((c, b, a)) == [a]


def test_incomplete_text_recovery_retains_counts(monkeypatch):
    snapshot = Evaluation()
    snapshot.add("CONFIG_INVALID")
    output, write = collector()

    def fail_selection(items):
        raise RuntimeError

    monkeypatch.setattr(restitution, "select_diagnostics", fail_selection)
    assert assembled(snapshot.snapshot(), write, encode=restitution.render_m2_text) == 2
    assert b"Failure" in output and b"2 errors" in output
    assert b"1 diagnostics omitted." in output and b"Report restitution failed." in output


RECOVERY_EXPECTED = {
    "code": "INTERNAL_FAILURE", "severity": "error", "message": "Report restitution failed.",
    "artifact_id": None, "location": None, "related_locations": [],
    "related_location_count": 0, "details_complete": True,
}


def expected_recovery(normal):
    detected = normal["diagnostic_counts"]["detected"]
    return {**normal, "status": "failure", "graph": None, "coverage": None,
            "coverage_policy": None,
            "summary": {**normal["summary"], "errors": normal["summary"]["errors"] + 1},
            "diagnostics": [RECOVERY_EXPECTED], "diagnostics_complete": detected == 0,
            "diagnostic_counts": {"detected": detected + 1, "exported": 1, "omitted": detected}}


def verify_recovery(report, normal):
    assert report == expected_recovery(normal)


@pytest.mark.parametrize("outcome", ["compliant", "blocking", "incomplete"])
@pytest.mark.parametrize("fault", ["selection", "construction", "encoding", "zero", "partial",
                                  "recovery_construction", "recovery_write"])
def test_command_restitution_fault_matrix(project_factory, monkeypatch, outcome, fault):
    from reqspindle import cli as command
    from reqspindle import engine

    project = project_factory()
    if outcome == "blocking":
        config = project / "reqspindle.yaml"
        config.write_text(config.read_text(encoding="utf-8").replace("0.1", "0.2")
                          + "\npolicies: {REQUIREMENT_WITHOUT_ALLOCATION: {severity: error}}\n",
                          encoding="utf-8")
    elif outcome == "incomplete":
        (project / "artifacts" / "malformed.yaml").write_bytes(b"bad: [")
    snapshot, cleanup_failed = engine.validate_project(project)
    assert not cleanup_failed
    normal_exit, normal = restitution.validation_report(snapshot)
    assert normal_exit == int(outcome != "compliant")
    assert normal["evaluation_complete"] == (outcome != "incomplete")
    wanted = expected_recovery(normal)
    schema = validator(VERSIONED_SCHEMAS["report", "0.3"])
    builds, writes = [], []
    original = restitution.validation_report

    def build(state, recovery=False):
        builds.append(recovery)
        if fault == "construction" and not recovery:
            raise OSError("construction fault")
        if fault == "recovery_construction":
            raise OSError("normal and recovery construction fault")
        return original(state, recovery=recovery)

    def select(items):
        raise RuntimeError("selector fault")

    def encoder(data):
        if data["diagnostics"] != [RECOVERY_EXPECTED]:
            raise OSError("encoding fault")
        return render_json(data)

    def write(data):
        writes.append(bytes(data))
        if fault in ("zero", "recovery_write") and len(writes) == 1:
            return 0
        if fault == "partial":
            if len(writes) == 1:
                return 1
            raise BrokenPipeError
        if fault == "recovery_write":
            raise BrokenPipeError
        return len(data)

    monkeypatch.setattr(restitution, "validation_report", build)
    monkeypatch.setattr(command, "raw_stdout", write)
    if fault == "selection":
        monkeypatch.setattr(restitution, "select_diagnostics", select)
    if fault == "encoding":
        monkeypatch.setattr(command, "render_json", encoder)
    assert command.main(["validate", "--project", str(project), "--format", "json"]) == 2
    if fault == "partial":
        assert builds == [False]
        assert writes == [render_json(normal), render_json(normal)[1:]]
    elif fault == "recovery_construction":
        assert builds == [False, True] and writes == []
    else:
        assert builds == [False, True]
        assert len(writes) == (2 if fault in ("zero", "recovery_write") else 1)
        if fault != "recovery_write":
            actual = json.loads(writes[-1])
            schema.validate(actual)
            verify_recovery(actual, normal)
            wrong = {**actual, "summary": {**actual["summary"], "errors": actual["summary"]["errors"] + 1}}
            schema.validate(wrong)
            with pytest.raises(AssertionError):
                verify_recovery(wrong, normal)
        if fault in ("zero", "recovery_write"):
            assert writes == [render_json(normal), render_json(wanted)]
