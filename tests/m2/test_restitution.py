"""WP5 evaluation and restitution faults and byte boundaries."""

import json

import pytest

from reqspindle import policies, restitution
from reqspindle.evaluation import Evaluation
from reqspindle.report import render_json
from reqspindle.schema import VERSIONED_SCHEMAS, validator
from reqspindle.transport import deliver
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
    validator(VERSIONED_SCHEMAS["report", "0.2"]).validate(payload)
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
    validator(VERSIONED_SCHEMAS["report", "0.2"]).validate(payload)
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
    item["message"] += "a" * (65_536 + delta - (len(render_json(item)) - 1))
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
