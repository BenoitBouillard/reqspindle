"""Read-only round-one planning checks. Run with the isolated M2 Python.

Arguments are the directory containing the repeat baseline reports and an
empty output directory for fixture materialization and the coverage ledger.
"""
from collections import Counter
import csv
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

import yaml
from jsonschema.exceptions import ValidationError

ROOT = Path(__file__).resolve().parents[4]
PLAN = ROOT / "docs/planning/m3-implementation"
sys.path.insert(0, str(PLAN / "evidence"))
from semantic_contracts import build, exchange, normalized, schema
from disclosure_probe import load, canonical
from reqspindle.parsing import yaml_data

baseline_dir, output = map(Path, sys.argv[1:3])
output.mkdir(parents=True, exist_ok=True)


def read(path):
    return json.loads(path.read_bytes())


def cmd(*args, cwd=ROOT):
    return subprocess.check_output(args, cwd=cwd, text=True).strip()


def baseline(name):
    for operation in ("validate", "policies", "rules"):
        first = baseline_dir / f"{name}-{operation}-1.json"
        second = baseline_dir / f"{name}-{operation}-2.json"
        assert first.read_bytes() == second.read_bytes()
    return read(baseline_dir / f"{name}-validate-1.json")


release, spec, engineering, plan = map(baseline, ("release", "specification", "engineering", "plan"))
assert release["diagnostics"] == spec["diagnostics"]
extras = [row for row in engineering["diagnostics"] if row not in release["diagnostics"]]
assert [row for row in engineering["diagnostics"] if row not in extras] == release["diagnostics"]
assert len(extras) == 11
spec_records = {a["record"]["id"]: a["record"] for a in spec["graph"]["artifacts"]}
eng_records = {a["record"]["id"]: a["record"] for a in engineering["graph"]["artifacts"]}
for row in extras:
    source = row["identity"]["artifact"]
    target = row["identity"]["relationship"]["target"]
    assert row["code"] == "APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE"
    assert spec_records[source]["status"] == "draft"
    assert eng_records[source]["status"] == "approved"
    assert eng_records[target]["status"] == spec_records[target]["status"] == "draft"
    print("extra lifecycle warning", source, target)
for name, data in zip(("release", "specification", "engineering", "plan"), (release, spec, engineering, plan)):
    edges = sum(len(a["record"].get("relationships", [])) for a in data["graph"]["artifacts"])
    print(name, data["summary"], edges, data["integrity"], data["policy_compliance"], data["evaluation_complete"])
assert engineering.pop("sources") != plan.pop("sources")
assert engineering == plan
print("Engineering/candidate validate differs only in source provenance (pinned commit HEAD).")

index = read(PLAN / "criterion-plan.json")
registry = read(PLAN / "observation-registry.json")
criteria = index["criteria"]
assert registry.keys() == criteria.keys()
observations = []
for key, group in registry.items():
    rows = [group["defaults"] | o for o in group["observations"]]
    observations.extend(rows)
    assert [r["id"] for r in rows] == criteria[key]["observation_ids"]
    assert all(r["status"] == "NOT_RUN" and r["id"].startswith(key + ".") for r in rows)
    assert all((PLAN / r["fixture_source"]).is_file() for r in rows)
    for dimension, singular in (("by_case", "cases"), ("by_requirement", "requirements")):
        assert set(criteria[key][singular]) == {k for k, members in index[dimension].items() if key in members}
approved_requirements = yaml.safe_load((ROOT / "docs/requirements/m3.yaml").read_bytes())["artifacts"]
legacy_requirements = yaml.safe_load((ROOT / "docs/requirements/requirements.yaml").read_bytes())["artifacts"]
approved_requirements += [r for r in legacy_requirements if r.get("milestone") == "M3"]
approved_cases = yaml.safe_load((ROOT / "tests/acceptance/m3.yaml").read_bytes())["artifacts"]
assert {x["id"] for x in approved_requirements if x["status"] == "approved"} == index["by_requirement"].keys()
assert {x["id"] for x in approved_cases if x["status"] == "approved"} == index["by_case"].keys()
decisions = set(re.findall(r"^## (M3-D[0-9]{2}) ", (ROOT / "docs/planning/m3-decisions.md").read_text(), re.M))
assert decisions == index["by_decision"].keys()
assert len(set(o["id"] for o in observations)) == len({o["evidence"] for o in observations}) == len(observations)
print("Coverage", len(approved_requirements), len(approved_cases), len(decisions), len(criteria), len(observations))
print("Evidence methods", sorted(Counter(o["method"] for o in observations).items()))

with tempfile.TemporaryDirectory() as temp:
    manifests = []
    for run in ("one", "two"):
        fixture = Path(temp) / run
        print(cmd(sys.executable, str(PLAN / "evidence/acceptance_inputs.py"), str(fixture)))
        manifests.append({p.relative_to(fixture).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in fixture.rglob("*") if p.is_file()})
    assert manifests[0] == manifests[1]
    fixture = Path(temp) / "two"
    catalogue = read(fixture / "catalogue/docs/records.yaml")["artifacts"]
    selected = sorted((r["id"] for r in catalogue if r["type"] == "requirement" and
                       r["status"] == "approved" and "motor" in r["title"].lower() and
                       {"motor", "power"}.intersection(r.get("tags", []))), reverse=True)
    assert selected == ["EX-REQ-001"]
    print("Catalogue control using generated rows yields", selected, "for the R2-19 query.")
    for name in ("diamond", "hierarchy"):
        rows = read(fixture / name / "docs/records.yaml")["artifacts"]
        assert all(r["type"] == "requirement" for r in rows)
        print(name, [(r["id"], e["target"]) for r in rows for e in r.get("relationships", [])])
    print("Fixture files match over two materializations:", len(manifests[0]))

result = load("build-result-0.1.valid.json")
for key, value in (("staging", "not_run"), ("activation", "not_run"), ("destination_authorization", "rejected")):
    changed = deepcopy(result)
    changed["stages"][key] = value
    schema("build-result-0.1", changed)
    build(changed)
    print("Contradictory successful build accepted by planning validators:", key, value)

normalized_input = load("normalized-input-1.valid.json")
changed = deepcopy(normalized_input)
changed["diagnostic_scope"][0] = {
    "availability": "established",
    "candidate": {"rule": "APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE", "artifact": "EX-REQ-991"},
    "context_key": "approved",
    "original_lifecycle": "approved",
}
schema("normalized-input-1", changed)
normalized(changed)
print("Mismatched selected diagnostic and scope accepted by planning validators.")

data = load("workspace-0.1.valid.json")
data["saved_views"].append({
    "view_id": "12345678-0000-4000-8000-000000000031",
    "entity_revision": "12345678-0000-4000-8000-000000000032",
    "name": "Local review",
    "criteria": load("url-state-1.valid.json"),
})
schema("workspace-0.1", data)
data["saved_views"][0]["criteria"]["facets"] = [{"facet": "favorite", "values": [True]}]
try:
    schema("workspace-0.1", data)
except ValidationError:
    print("Workspace schema cannot use the share grammar to store a private favorite facet.")
else:
    raise AssertionError("Private favorite unexpectedly admitted by shared grammar")

data = load("feedback-response-0.1.valid.json")
response = data["payload"]["responses"][0]
response["previous_response_id"] = response["response_id"]
schema("feedback-response-0.1", data)
exchange(data)
print("Response self-predecessor accepted by planning validators.")

raw = 'quoted: "1e2"\ninteger: 9007199254740993\nfloat: 1e2\nfloat_zero: -0.0\ninteger_zero: -0\n'
expected = b'{"float":100.0,"float_zero":-0.0,"integer":9007199254740993,"integer_zero":0,"quoted":"1e2"}\n'
assert canonical(yaml_data(raw)) == expected
literal = '{"\ue000":1,"😀":2,"null":null,"empty":[],"ordered":[2,1]}'
expected_unicode = '{"empty":[],"null":null,"ordered":[2,1],"\ue000":1,"😀":2}\n'.encode()
assert canonical(json.loads(literal)) == expected_unicode
for value in (expected, expected_unicode):
    openssl = subprocess.check_output(["openssl", "dgst", "-sha256"], input=value).decode().split()[-1]
    assert openssl == hashlib.sha256(value).hexdigest()
    print("Independently derived wire bytes SHA-256", openssl, value.hex())
print("Released YAML normalizes redundant decimal spelling and integer negative zero by design.")

inner = load("workspace-0.1.valid.json")
outer = load("workspace-backup-0.1.valid.json")
for project_case in (inner, inner | {"preferences": [{"key": "literal", "value": "a\\\u0001😀"}]}):
    envelope = outer | {"payload": project_case}
    schema("workspace-backup-0.1", envelope)
    assert len(canonical(envelope)) - len(canonical(project_case)) == 173
print("Workspace canonical backup adds fixed 173 bytes (dictionary splicing, no stringification).")

selection_data = load("disclosure-cases.json")
projection = deepcopy(selection_data["mixed_omissions"])
projection["projection_id"] = "12345678-0000-4000-8000-000000000311"
mixed_original = selection_data["mixed_original"]
projection["selected"] = {
    "title": mixed_original["title"],
    "fingerprints": mixed_original["selected_context"]["fingerprints"],
}
for name in projection["selected"]:
    projection["omissions"][name] = "disclosed"
preimage = {"domain": "reqspindle-disclosure-v1"}
for name in ("original", "contributor", "annotation_type", "target", "body",
             "selected", "omissions", "projecting_reviewer"):
    preimage[name] = projection[name]
projection["projection_fingerprint"] = hashlib.sha256(canonical(preimage)).hexdigest()
schema("disclosure-projection-0.1", projection)
assert preimage["selected"]["title"] == mixed_original["title"]
assert "snapshot" not in projection["selected"]
assert projection["omissions"]["snapshot"] == "omitted_in_original"
assert projection["omissions"]["updated_at"] == "unavailable_in_original"
assert canonical(selection_data["optional_values"]["original_contribution_digest"]).strip() not in canonical(projection)
print("Independent mixed projection (title and fingerprint bundle selected):", projection["projection_fingerprint"])

# Distinguish exact original correlation from a reference to a known projection.
state = load("workspace-0.1.valid.json")
existing_projection = state["disclosure_projections"][0]
existing_projection["projection_fingerprint"] = hashlib.sha256(canonical({
    "domain": "reqspindle-disclosure-v1",
    **{k: existing_projection[k] for k in ("original", "contributor", "annotation_type",
        "target", "body", "selected", "omissions", "projecting_reviewer")},
})).hexdigest()
response = state["responses"][0]
response["original"]["contribution_revision_id"] = "12345678-0000-4000-8000-000000000099"
response["projection"] = {"projection_id": existing_projection["projection_id"], "basis": "partial_context"}
assert response["original"] != existing_projection["original"]
schema("workspace-0.1", state)
from semantic_contracts import workspace
workspace(state)
print("Response pointing at a known projection of a different exact revision passes both planning validators.")

# The smallest admitted annotation target is the project pair; even this
# lower bound makes B45's claimed simultaneously unclipped population impossible.
project_id = inner["project_id"]
target = {"type": "project", "project_id": project_id}
minimal_annotation = {
    "annotation_id": "12345678-0000-4000-8000-000000000311",
    "entity_revision": "12345678-0000-4000-8000-000000000312",
    "author": "A", "body": "B", "annotation_type": "comment", "state": "active",
    "target": target,
    "original_context": {"project_id": project_id, "target": target, "generation_id": "0" * 64},
}
schema("workspace-0.1", inner | {"annotations": [minimal_annotation]})
lexer = re.compile(rb'"(?:[^"\\]|\\.)*"|[\[\]{}:,]|(?:true|false|null|-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)')
annotation_tokens = len(lexer.findall(canonical(minimal_annotation)))
assert annotation_tokens == 61
assert 10_000 * annotation_tokens + 9_999 > 399_980
print("B45 lower bound:", annotation_tokens, "tokens/annotation; at least",
      10_000 * annotation_tokens + 9_999, "at 10,000 before the workspace envelope.")
