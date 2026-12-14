"""Reconcile D11 from two released validation graphs and a complete candidate export."""

import argparse
import hashlib
import json
from pathlib import Path

import yaml

RULE = "REQUIREMENT_WITHOUT_TEST_COVERAGE"
HISTORICAL = {"RSP-TST-009", "RSP-TST-013", "RSP-TST-015"}


def load(path):
    raw = path.read_bytes()
    return json.loads(raw), hashlib.sha256(raw).hexdigest()


def graph_facts(report):
    assert report["status"] == "success" and report["integrity"] == "valid"
    assert report["evaluation_complete"] and report["diagnostics_complete"]
    assert report["diagnostics"] == []
    assert report["diagnostic_counts"] == {"detected": 0, "exported": 0, "omitted": 0}
    assert report["sources"][0]["workspace"] == "clean"
    assert report["waivers"] == []
    entries = report["graph"]["artifacts"]
    records = {entry["record"]["id"]: entry["record"] for entry in entries}
    locations = {entry["record"]["id"]: entry["location"] for entry in entries}
    edges = {(identity, edge["type"], edge["target"])
             for identity, record in records.items() for edge in record.get("relationships", ())}
    approved = {identity: [] for identity, record in records.items()
                if record["type"] == "requirement" and record["status"] == "approved"}
    for source, relation, target in sorted(edges):
        if (relation == "verifies" and target in approved
                and records[source]["type"] == "test_case" and records[source]["status"] == "approved"):
            approved[target].append(source)
    return records, locations, edges, approved


def summary(label, data, sha, facts):
    records, _, edges, approved = facts
    return {"label": label, "report_sha256": sha, "tool_version": data["tool_version"],
            "report_version": data["report_version"], "provenance": data["sources"],
            "files": data["summary"]["files"], "artifacts": len(records), "edges": len(edges),
            "approved_tests": sorted(key for key, row in records.items()
                                     if row["type"] == "test_case" and row["status"] == "approved"),
            "approved_requirements_and_eligible_tests": approved,
            "diagnostic_identities": []}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("original", "amended", "candidate", "export", "original_config",
                 "amended_config", "candidate_config"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    original, original_sha = load(args.original)
    amended, amended_sha = load(args.amended)
    candidate, candidate_sha = load(args.candidate)
    export, export_sha = load(args.export)
    assert original["report_version"] == amended["report_version"] == "0.2"
    assert candidate["report_version"] == "0.3"
    baseline_facts, pre_facts, final_facts = [graph_facts(data) for data in (original, amended, candidate)]
    baseline, pre, final = [facts[-1] for facts in (baseline_facts, pre_facts, final_facts)]
    assert len(baseline) == 169 and len(pre) == len(final) == 199
    assert all(map(bool, baseline.values())) and all(map(bool, pre.values())) and final == pre
    assert final_facts[:3] == pre_facts[:3]
    assert set(baseline) <= set(pre) and len(pre.keys() - baseline.keys()) == 30
    assert "RSP-REQ-254" not in pre and pre_facts[0]["RSP-REQ-254"]["status"] == "draft"
    assert all(final_facts[0][identity]["status"] == "approved" for identity in HISTORICAL)
    assert all(any(identity not in HISTORICAL for identity in tests) for tests in final.values())

    assert export["matrix"] == "requirement-to-test" and export["scope"]["kind"] == "complete"
    assert export["sources"] == candidate["sources"]
    assert export["tool_version"] == candidate["tool_version"]
    assert export["global_coverage"] == export["scoped_coverage"] == candidate["coverage"]["global"]
    assert [row["id"] for row in export["requirements"]] == sorted(
        identity for identity, row in final_facts[0].items() if row["type"] == "requirement"
    )
    for row in export["requirements"]:
        expected = final_facts[0][row["id"]]
        assert row["status"] == expected["status"]
        assert row["target_count"] == len(row["targets"])
        test_ids = [test["id"] for test in row["targets"]]
        assert test_ids == sorted(source for source, relation, target in final_facts[2]
                                  if relation == "verifies" and target == row["id"])
        if row["assessed"]:
            assert row["direct_covered"] and final[row["id"]] == [
                target["id"] for target in row["targets"] if target["eligible"]
            ]
    ledger = {row["requirement_id"]: row for row in candidate["coverage_policy"]}
    assert set(ledger) == {row["id"] for row in export["requirements"]}
    for identity, row in ledger.items():
        expected = (("passed", None, "error", "status") if identity in final else
                    ("not_applicable", "intrinsic", None, None))
        assert tuple(row[key] for key in ("outcome", "reason", "severity", "origin")) == expected
        assert row["waiver_identity"] is None

    old, prior, migrated = [yaml.safe_load(path.read_bytes()) for path in
                            (args.original_config, args.amended_config, args.candidate_config)]
    assert old == prior and prior["config_version"] == "0.1"
    assert migrated == {**prior, "config_version": "0.2", "policies": {RULE: {"by_status": {"approved": "error"}}}}
    settings = {row["rule"]: row for row in candidate["effective_policies"]}
    coverage_settings = settings.pop(RULE)
    assert coverage_settings["settings"] == [
        {"status": "approved", "severity": "error", "origin": "status", "bypass_context": True}
    ]
    assert list(settings.values()) == amended["effective_policies"] == original["effective_policies"]

    json.dump({
        "original": summary("released structural reconstruction", original, original_sha, baseline_facts),
        "amended": summary("released structural reconstruction", amended, amended_sha, pre_facts),
        "candidate": summary("candidate report and unfiltered traceability export", candidate,
                             candidate_sha, final_facts),
        "export_sha256": export_sha, "authorized_departure_from_200_id_set": "RSP-REQ-254",
        "approved_entries_since_original": sorted(pre.keys() - baseline.keys()),
        "approved_exits_since_original": sorted(baseline.keys() - pre.keys()),
        "changed_links_since_original": {
            identity: {"original": baseline[identity], "candidate": final[identity]}
            for identity in baseline.keys() & final.keys() if baseline[identity] != final[identity]
        },
        "coverage_settings": coverage_settings, "unchanged_effective_policies": len(settings),
        "uncovered_approved_requirements": [], "individual_waivers": [],
        "retained_approved_historical_tests": sorted(HISTORICAL),
    }, __import__("sys").stdout, ensure_ascii=False, sort_keys=True, indent=2)
    print()


if __name__ == "__main__":
    main()
