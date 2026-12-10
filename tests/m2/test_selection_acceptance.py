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
    assert reference_selection([item]) == [candidate]
    assert reduced["related_locations"] == []
    assert reduced["related_location_count"] == 10
    assert reduced["details"]["relationships"] == edges


def test_rationale_is_removed_atomically():
    item = {**detection(0), "outcome": "waived", "rationale": "際" * 40_000}
    selected = select_diagnostics([item])
    expected = {key: value for key, value in item.items() if key != "rationale"}
    expected["details_complete"] = False
    assert selected == [expected]


def reference_selection(items):
    """Select from complete objects using whole-object serialization for every fit probe."""
    from copy import deepcopy

    def loc(value):
        return tuple((value or {}).get(name) or "" for name in ("source", "path"))

    def order(item):
        identity = item.get("identity", {})
        edge = identity.get("relationship", {})
        if item["code"] in {"PROJECT_UNAVAILABLE", "INPUT_UNREADABLE", "GIT_UNAVAILABLE",
                            "GIT_ROOT_INVALID", "GIT_HEAD_UNRESOLVED", "GIT_INSPECTION_FAILED",
                            "INTERNAL_FAILURE"}:
            priority = 0
        elif item.get("outcome") == "waived":
            priority = 5
        else:
            priority = {"error": 2 if identity else 1, "warning": 3, "info": 4}[item["severity"]]
        return (priority, *loc(item["location"]), item["artifact_id"] or "", item["code"],
                item["severity"], item["message"], tuple(map(loc, item["related_locations"])),
                identity.get("rule", ""), identity.get("artifact", ""), identity.get("waiver_rule", ""),
                edge.get("type", ""), edge.get("target", ""), canonical(item))

    def clip(item):
        if len(canonical(item)) <= 65_536:
            return item
        item = deepcopy(item)
        item["details_complete"] = False
        cycle = item.get("details", {})
        for owner, name in ((item, "rationale"), (cycle, "cycle_example")):
            if owner.get(name) is not None:
                if name == "rationale":
                    del owner[name]
                else:
                    owner[name] = None
                if len(canonical(item)) <= 65_536:
                    return item
        for owner, key in ((item, "related_locations"), (cycle, "member_locations"),
                           (cycle, "relationships"), (cycle, "members")):
            if key not in owner:
                continue
            original = owner[key]
            dependent = cycle.get("member_locations") if key == "members" else None
            low, high = 0, len(original)
            best = None
            while low <= high:
                size = (low + high) // 2
                owner[key] = original[:size]
                if dependent is not None:
                    cycle["member_locations"] = dependent[:size]
                if len(canonical(item)) <= 65_536:
                    best = size
                    low = size + 1
                else:
                    high = size - 1
            owner[key] = original[:best or 0]
            if dependent is not None:
                cycle["member_locations"] = dependent[:best or 0]
            if best is not None:
                return item
        return None

    emitted = []
    size = 2
    for original in sorted(items, key=order):
        candidate = clip(original)
        if candidate is None:
            continue
        size += len(canonical(candidate)) + bool(emitted)
        if size > 16_777_216 or len(emitted) == 1000:
            break
        emitted.append(candidate)
    return emitted


def test_reference_differential_actual_byte_stop_and_full_detail_ties():
    prefix = [detection(index) for index in range(255)]
    for item in prefix:
        item["message"] += "x" * (65_536 - len(canonical(item)))
    # Tied fields remain identical after rationale is clipped. Full objects
    # sort before clipping. Use a separate comparison to reach this priority.
    shared = {**detection(256), "outcome": "waived", "artifact_id": "SYS-REQ-001",
              "identity": {"rule": "REQUIREMENT_WITHOUT_ALLOCATION", "artifact": "SYS-REQ-001"}}
    waived = [{**shared, "rationale": value * 40_000} for value in ("界", "é")]
    ties = [{**detection(255), "details": {
        "cycle_example": None, "members": [], "member_locations": [], "relationships": [],
        "member_count": number, "relationship_count": 0}} for number in (10, 2)]
    overflow = detection(257)
    overflow["message"] += "x" * (65_536 - len(canonical(overflow)))
    later = detection(258)
    oversized = {**detection(0), "artifact_id": "X" * 70_000}
    items = [*prefix, *ties, overflow, later, oversized, *waived]
    expected = reference_selection(items)
    assert overflow not in expected and later not in expected
    assert len(expected) == 257
    for ordering in (items, list(reversed(items)), items[30:] + items[:30]):
        assert canonical(select_diagnostics(ordering)) == canonical(expected)
    assert canonical(select_diagnostics(waived + ties)) == canonical(reference_selection(waived + ties))


@pytest.mark.parametrize("warning_count", [999, 1000, 1001])
def test_mixed_policy_population_and_selection(warning_count):
    from reqspindle.restitution import validation_report
    from test_policies import execute
    from test_policy_acceptance import as_graph, item

    code = "REQUIREMENT_WITHOUT_ALLOCATION"
    records = [item("requirement", n, "draft") for n in range(1, warning_count + 1)]
    error, info, waived = [item("requirement", warning_count + n, status)
                           for n, status in enumerate(("approved", "in_review", "draft"), 1)]
    overrides = {code: {"severity": "warning", "by_status": {"approved": "error", "in_review": "info"}}}
    declarations = [{"rule": code, "artifact": waived["id"], "rationale": "Retained."}]
    snapshot = execute(as_graph([*records, error, info, waived]), overrides, declarations)
    exit_code, report = validation_report(snapshot)
    assert exit_code == 1 and report["graph"] is not None
    assert report["summary"] == {"files": 0, "artifacts": 0, "errors": 1,
                                 "warnings": warning_count, "infos": 1, "waived": 1}
    assert report["diagnostic_counts"] == {"detected": warning_count + 3, "exported": 1000,
                                          "omitted": warning_count - 997}
    assert report["diagnostics"][0]["artifact_id"] == error["id"]
    assert canonical(report["diagnostics"]) == canonical(reference_selection(snapshot.diagnostics))
