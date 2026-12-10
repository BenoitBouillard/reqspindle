"""Reproduce follow-up contract and acceptance checks using only planning data."""

import ast
import csv
from copy import deepcopy
import json
from pathlib import Path
import sys

repo = Path(__file__).resolve().parents[4]
plan = repo / "docs/planning/m3-implementation"
sys.path.insert(0, str(plan / "evidence"))

from disclosure_probe import canonical, digest, load
from semantic_contracts import build, proof_fixture, schema, sha, verify_delivery


def check_d52():
    baseline = load("build-result-0.1.valid.json")
    for field, value in (("integrity", "invalid"), ("policy_compliance", "compliant")):
        result = deepcopy(baseline)
        result["validation"][field] = value
        schema("build-result-0.1", result)
        build(result)
        proof, bootstrap, manifest, files = proof_fixture()
        proof["input"]["facts"]["validation"][field] = value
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
        schema("identities-1", proof)
        schema("portal-manifest-0.1", manifest)
        schema("portal-data-0.1", bootstrap)
        verify_delivery(result, 0, canonical(manifest), manifest, proof, files)
        print(f"D52 semantic consumer accepted {field}={value} with matching payload bytes.")


def check_registry():
    registry = json.loads((plan / "observation-registry.json").read_bytes())
    index = json.loads((plan / "criterion-plan.json").read_bytes())
    assert registry.keys() == index["criteria"].keys()
    observations = []
    for criterion, group in registry.items():
        rows = [group["defaults"] | o for o in group["observations"]]
        assert [o["id"] for o in rows] == index["criteria"][criterion]["observation_ids"]
        assert all((plan / o["fixture_source"]).is_file() for o in rows)
        observations.extend(rows)
    assert len({o["id"] for o in observations}) == len(observations) == 2244
    assert {o["status"] for o in observations} == {"NOT_RUN"}
    print(f"{len(registry)} criteria / {len(observations)} unique NOT_RUN observations.")
    with (plan / "fixtures/build-cases.tsv").open(newline="") as stream:
        cases = list(csv.DictReader(stream, delimiter="\t"))
    missing = [policy for policy in ("integrity_valid", "diagnostic_allowed")
               if not any(r["policy"] == policy and r["cleanliness"] == "dirty" for r in cases)]
    assert missing == ["integrity_valid", "diagnostic_allowed"]
    print(f"BLD-A04 has {len(cases)} table rows; no dirty rows for {', '.join(missing)}.")

    source = ast.parse((plan / "evidence/revised_acceptance_probe.py").read_text())
    gate_def = next(n for n in source.body if isinstance(n, ast.FunctionDef) and n.name == "gate")
    namespace = {}
    exec(compile(ast.Module(body=[gate_def], type_ignores=[]), "<planning gate>", "exec"), namespace)
    gate = namespace["gate"]
    expected = {"id": "manual-review", "status": "PASS", "candidate": "commit-tree",
                "fixture": "fixture-hash", "environment": "edge-keyboard",
                "wheel": "approved-wheel-hash", "actual": "expected observation"}
    assert gate(("manual-review",), [expected], "commit-tree", "fixture-hash", "edge-keyboard")[0]
    wrong_wheel = expected | {"wheel": "other-wheel-hash"}
    assert gate(("manual-review",), [wrong_wheel], "commit-tree", "fixture-hash", "edge-keyboard")[0]
    contradictory_pass = expected | {"actual": "contradictory observation"}
    assert gate(("manual-review",), [expected, contradictory_pass],
                "commit-tree", "fixture-hash", "edge-keyboard")[0]
    print("Sample evidence gate accepts a wrong-wheel PASS and conflicting actuals labeled PASS.")


if __name__ == "__main__":
    check_d52()
    check_registry()
