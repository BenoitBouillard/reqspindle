"""Independent exact-byte and reduction cases for RSP-TST-031."""

import json

import pytest

from reqspindle.evaluation import Evaluation
from reqspindle.restitution import select_diagnostics


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def detection(index, severity="error"):
    return {"code": "YAML_INVALID", "severity": severity, "message": "Invalid input.",
            "artifact_id": None, "location": {"source": "src", "path": f"{index:04}.yaml"},
            "related_locations": [], "related_location_count": 0, "details_complete": True}


@pytest.mark.parametrize("count", (999, 1000, 1001, 1500))
def test_exact_count_prefix_and_severity(count):
    warnings = [detection(index, "warning") for index in range(count)]
    error = detection(count + 1)
    assert select_diagnostics(reversed(warnings)) == warnings[:1000]
    assert select_diagnostics([*reversed(warnings), error]) == [error, *warnings[:999]]


@pytest.mark.parametrize("delta", (-1, 0, 1))
def test_exact_array_boundaries(delta):
    entries = [detection(index) for index in range(256)]
    for item in entries:
        item["message"] = 'é"\n'
        item["message"] += 'a' * (65_535 - len(canonical(item)))
    entries[-1]["message"] = entries[-1]["message"][:len(entries[-1]["message"]) - (1 - delta)]
    items = canonical(entries)
    assert len(items) == 16_777_216 + delta
    selected = select_diagnostics(reversed(entries))
    assert canonical(selected) == (items if delta <= 0 else canonical(entries[:-1]))


def test_unrepresentable_error_is_skipped_without_affecting_exact_totals():
    run = Evaluation()
    for path in ("a.yaml", "b.yaml", "c.yaml"):
        run.add("ARTIFACT_SCHEMA_INVALID", {"source": "src", "path": path})
    unrepresentable, *expected = run.diagnostics
    unrepresentable["location"] = {"source": "é" * 50_000, "path": "a.yaml"}
    # Sort as an earlier core by giving later items a greater source.
    for item in expected:
        item["location"]["source"] = "界"
    selected = select_diagnostics(run.snapshot().diagnostics)
    assert selected == expected
    assert run.snapshot().errors == 3


def test_cycle_reduction_preserves_exact_prefix_without_refilling():
    item = detection(0)
    item["code"] = "DECOMPOSITION_CYCLE"
    item["artifact_id"] = "SYS-REQ-001"
    members = [f"SYS-REQ-{number:03}" for number in range(1, 12)]
    paths = [{"source": "src", "path": f"{n}-" + 'é' * 12_000 + ".yaml"} for n in range(1, 12)]
    edges = [{"source": src, "target": tgt, "type": "derives_from"}
             for src, tgt in zip(members, [*members[1:], members[0]])]
    item["related_locations"] = paths[1:]
    item["related_location_count"] = 10
    item["details"] = {
        "member_count": len(members), "relationship_count": len(edges),
        "members": members, "relationships": edges,
        "cycle_example": [*members, members[0]],
        "member_locations": [{"artifact": m, "location": path} for m, path in zip(members, paths)],
    }
    reduced = select_diagnostics([item])[0]
    candidate = {**item, "details_complete": False, "related_locations": [],
                 "details": {**item["details"], "cycle_example": None}}
    full_locations = candidate["details"]["member_locations"]
    for count in range(len(full_locations), -1, -1):
        candidate["details"]["member_locations"] = full_locations[:count]
        if len(canonical(candidate)) <= 65_536:
            break
    assert canonical(reduced) == canonical(candidate)
    assert reduced["related_locations"] == []
    assert reduced["related_location_count"] == 10
    assert reduced["details"]["relationships"] == edges


def test_rationale_is_removed_atomically():
    item = {**detection(0), "outcome": "waived", "rationale": "際" * 40_000}
    selected = select_diagnostics([item])
    expected = {key: value for key, value in item.items() if key != "rationale"}
    expected["details_complete"] = False
    assert selected == [expected]
