"""Independently check the targeted round-three closure against planning fixtures."""

from collections import Counter
import csv
from itertools import product
import json
from pathlib import Path
import sys

plan = Path(__file__).resolve().parents[4] / "docs/planning/m3-implementation"
sys.path.insert(0, str(plan / "evidence"))

from disclosure_probe import canonical, digest, load
from receipt_binding import gate
from semantic_contracts import proof_fixture, schema, sha, verify_delivery


def check_rebound_d52():
    for alteration in ({}, {"integrity": "invalid"}, {"policy_compliance": "compliant"}):
        result = load("build-result-0.1.valid.json")
        result["validation"].update(alteration)
        proof, bootstrap, manifest, files = proof_fixture()
        proof["input"]["facts"]["validation"].update(alteration)
        manifest["generation_id"] = digest(proof)
        bootstrap["generation_id"] = manifest["generation_id"]
        files["generation.json"] = canonical(proof)
        files["portal.json"] = canonical(bootstrap)
        manifest["inventory"] = [
            {"path": path, "size": len(files[path]), "sha256": sha(files[path])}
            for path in sorted(files)
        ]
        manifest["content_fingerprint"] = digest({
            "domain": "reqspindle-content-v1", "inventory": manifest["inventory"],
        })
        result["generation"]["manifest_digest"] = sha(canonical(manifest))
        result["generation"]["content_fingerprint"] = manifest["content_fingerprint"]
        for name, value in (("build-result-0.1", result), ("identities-1", proof),
                            ("portal-data-0.1", bootstrap), ("portal-manifest-0.1", manifest)):
            schema(name, value)
        try:
            verify_delivery(result, 0, canonical(manifest), manifest, proof, files)
        except ValueError as exc:
            assert alteration and str(exc) == "d52-lanes"
            print("Rebound D52 independently refused:", alteration)
        else:
            assert not alteration
            print("Nominal rebound D52 independently accepted.")


def check_matrix():
    policies = {"validated", "integrity_valid", "diagnostic_allowed"}
    policy_reason = {"validated": "VALIDATION_NOT_SUCCESS", "integrity_valid": "INTEGRITY_NOT_VALID",
                     "diagnostic_allowed": "MODE_NOT_ALLOWED"}
    # Read the expected policy columns directly from the normative BLD-02 table.
    architecture = plan.parents[1] / "architecture/m3-build.md"
    headers = {
        "valid": "Complete, no unwaived error (including warning-only noncompliance)",
        "warning": "Complete, no unwaived error (including warning-only noncompliance)",
        "waived": "Complete, no unwaived error (including warning-only noncompliance)",
        "blocking": "Complete, blocking policy",
        "structural": "Established structural or SCC violation",
        "unsafe": "Input rejection after valid common/engineering and portal settings, no established integrity violation",
        "d52": "Normal engineering configuration rejection with trusted common envelope and valid portal options",
    }
    cells = {}
    for line in architecture.read_text().splitlines():
        if line.startswith("|"):
            fields = [v.strip() for v in line.strip("|").split("|")]
            cells[fields[0]] = fields[1:]
    with (plan / "fixtures/build-policy-matrix.tsv").open() as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    keys = ("lane", "cleanliness", "disposition", "policy", "require_clean", "gate_requested")
    observed = {tuple(row[k] for k in keys) for row in rows}
    flags = {"true", "false"}
    expected = set(product(set(headers) - {"d52"}, {"clean", "dirty", "unknown"},
                           {"activated", "staging-failed"}, policies, flags, flags))
    expected.update(product({"d52"}, {"unknown"}, {"activated", "staging-failed"}, policies, flags, flags))
    expected.update(product({"denied"}, {"unknown"}, {"denied"}, policies, flags, flags))
    expected.update(product({"common"}, {"unknown"}, {"common"}, {"null"}, {"null"}, flags))
    assert observed == expected and len(observed) == len(rows) == 470
    for row in rows:
        wanted = set()
        if row["disposition"] != "activated":
            wanted |= {"BUILD_FAILURE", "NO_VERIFIED_ACTIVATION"}
            if row["policy"] == "null":
                wanted.add("POLICY_NOT_ESTABLISHED")
            status, code = "failure", "2"
        else:
            normative = cells[headers[row["lane"]]]
            observed_status, observed_exit = normative[0].split("/")
            assert (row["validation_status"], row["validation_exit"], row["integrity"],
                    row["evaluation_complete"], row["generation_mode"]) == (
                observed_status, observed_exit, *normative[1:4]
            )
            for policy, value in zip(("validated", "integrity_valid", "diagnostic_allowed"),
                                     normative[4:], strict=True):
                if policy == row["policy"] and value == "no":
                    wanted.add(policy_reason[policy])
            if row["require_clean"] == "true" and row["cleanliness"] in {"dirty", "unknown"}:
                wanted.add("CLEAN_REQUIRED_" + row["cleanliness"].upper())
            status, code = ("gate_rejected", "1") if wanted and row["gate_requested"] == "true" else ("success", "0")
        assert json.loads(row["reasons"]) == sorted(wanted)
        assert (status, code, not wanted) == (row["expected_status"], row["expected_exit"], json.loads(row["eligible"]))

    registry = json.loads((plan / "observation-registry.json").read_bytes())
    grouped = {k: [g["defaults"] | o for o in g["observations"]] for k, g in registry.items()}
    observations = [o for group in grouped.values() for o in group]
    assert len(grouped) == 140 and len({o["id"] for o in observations}) == len(observations) == 2686
    assert {o["status"] for o in observations} == {"NOT_RUN"}
    registered = {o["id"]: o for o in grouped["BLD-A04"]}
    for row in rows:
        o = registered[f"BLD-A04.{row['id']}.exact-outcome"]
        assert o["fixture_source"] == "fixtures/build-policy-matrix.tsv"
        assert json.loads(o["expected"])["reasons"] == json.loads(row["reasons"])
    print("470 independent product rows and normative policy outcomes verified.", dict(Counter(r["lane"] for r in rows)))
    print("470 distinct matrix evidence addresses; 2,686 unique NOT_RUN observations across 140 criteria.")


def check_receipts():
    binding = {"candidate_commit": "a" * 40, "candidate_tree": "b" * 40, "wheel_sha256": "c" * 64,
               "fixture_sha256": "d" * 64, "environment_sha256": "e" * 64}
    observation_id = "BLD-A04.d52-unknown-activated-diagnostic_allowed-false-true.exact-outcome"
    expected, different = {"status": "success", "exit": 0}, {"status": "gate_rejected", "exit": 1}
    obligation = {observation_id: {"binding": binding, "expected": expected}}
    receipt = {"id": observation_id, "status": "PASS", "binding": binding, "oracle_sha256": digest(expected),
               "actual": expected, "actual_sha256": digest(expected)}
    readback = {digest(item): canonical(item) for item in (expected, different)}
    assert gate(obligation, [receipt], readback) == (True, {observation_id: "PASS"})
    wrong_wheel = receipt | {"binding": binding | {"wheel_sha256": "f" * 64}}
    assert gate(obligation, [wrong_wheel], readback) == (False, {observation_id: "NOT_RUN"})
    contradictory = receipt | {"actual": different, "actual_sha256": digest(different)}
    for receipts in ([receipt, contradictory], [contradictory, receipt]):
        assert gate(obligation, receipts, readback) == (False, {observation_id: "ERROR"})
    assert gate(obligation, [contradictory], readback) == (False, {observation_id: "FAIL"})
    print("Receipt required the exact wheel and correct actual; conflicting PASS receipts blocked in both orders.")


if __name__ == "__main__":
    check_rebound_d52()
    check_matrix()
    check_receipts()
