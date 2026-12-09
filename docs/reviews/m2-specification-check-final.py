"""Static M2 final review checks. Run with the M2 and M1 source trees as arguments."""

from copy import deepcopy
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

from jsonschema import Draft202012Validator
from referencing import Registry, Resource
import yaml


def bundle(path):
    content = path.read_text()
    if path.suffix == ".md":
        content = content.split("---", 2)[1]
    return yaml.safe_load(content)


def catalogue(root):
    config = bundle(root / "reqspindle.yaml")
    paths = {path for pattern in config["sources"][0]["include"] for path in root.glob(pattern)}
    records = [record for path in sorted(paths) for record in bundle(path)["artifacts"]]
    index = {record["id"]: record for record in records}
    assert len(index) == len(records), "duplicate ID"
    return index


def references(value):
    if isinstance(value, dict):
        if "$ref" in value:
            yield value["$ref"]
        for child in value.values():
            yield from references(child)
    elif isinstance(value, list):
        for child in value:
            yield from references(child)


m2, m1 = map(lambda value: Path(value).resolve(), sys.argv[1:])
records = catalogue(m2)
baseline = catalogue(m1)
changed = {key for key, value in baseline.items() if records.get(key) != value}
assert changed == {"RSP-REQ-013", "RSP-REQ-014", "RSP-REQ-015", "RSP-UC-011", "RSP-IFC-001", *(f"RSP-CMP-{i:03}" for i in range(1, 5))}
print(f"Catalogue: {len(records)} unique IDs, {len(records.keys() - baseline.keys())} additions, only {sorted(changed)} revised")
historical = [
    *m1.glob("docs/architecture/m1-*.md"), *m1.glob("schemas/*"),
    *m1.glob("docs/decisions/*"), *m1.glob("examples/reports/*"),
    m1 / "tests/acceptance/m1.yaml", m1 / "docs/reviews/m1-baseline-approval.md",
]
for path in historical:
    assert path.read_bytes() == (m2 / path.relative_to(m1)).read_bytes(), path
print(f"Historical files byte-identical: {len(historical)}")

edge_count = 0
endpoint_table = {}
for row in (m2 / "docs/architecture/traceability.md").read_text().splitlines():
    match = re.match(r"\| `(\w+)` \| (.*?) \| (.*?) \|", row)
    if match:
        name, source, target = match.groups()
        endpoint_table[name] = (set(re.findall(r"`(\w+)`", source)), set(re.findall(r"`(\w+)`", target)))
for record in records.values():
    seen = set()
    for edge in record.get("relationships", []):
        kind, target = edge["type"], edge["target"]
        assert (kind, target) not in seen and target != record["id"]
        seen.add((kind, target))
        sources, targets = endpoint_table[kind]
        assert record["type"] in sources and records[target]["type"] in targets
        edge_count += 1
print(f"Typed edges resolved: {edge_count}")

m2_reqs = {key for key, record in records.items() if record.get("milestone") == "M2" and record["type"] == "requirement"}
assert m2_reqs == {f"RSP-REQ-{number:03}" for number in [13, 14, 15, *range(44, 65)]}
for req in sorted(m2_reqs):
    links = records[req]["relationships"]
    tests = [record["id"] for record in records.values() if record["type"] == "test_case"
             and {"type": "verifies", "target": req} in record["relationships"]]
    assert tests and {"addresses", "allocated_to"} <= {link["type"] for link in links}
    print(req, *(link["target"] for link in links), *sorted(tests))

link_count = 0
broken = []
for path in sorted(m2.rglob("*.md")):
    for link in re.findall(r"(?<!!)\[[^\]\n]+\]\(([^\s)]+)\)", path.read_text()):
        url = urlsplit(link)
        if url.scheme or url.netloc or not url.path:
            continue
        link_count += 1
        if not (path.parent / unquote(url.path)).exists():
            broken.append((str(path.relative_to(m2)), link))
print(f"Relative Markdown link targets: {link_count}, missing: {broken}")

schemas = {path.name.split(".schema")[0]: json.loads(path.read_text())
           for path in sorted((m2 / "schemas").glob("*.schema.json"))}
registry = Registry().with_resources((schema["$id"], Resource.from_contents(schema))
                                    for schema in schemas.values())
ref_count = 0
for schema in schemas.values():
    Draft202012Validator.check_schema(schema)
    for ref in references(schema):
        registry.resolver(schema["$id"]).lookup(ref)
        ref_count += 1
print(f"{len(schemas)} meta-schema checks, {ref_count} local references resolved")


def validator(name):
    schema = schemas[name]
    return Draft202012Validator(schema, registry=registry)


def probe(name, label, instance, expected, gap=False):
    valid = validator(name).is_valid(instance)
    print(f"{name} | {label} | {'accepted' if valid else 'rejected'}" + (" | schema gap or semantic check" if gap else ""))
    assert valid == expected, label


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


config = dict(bundle(m2 / "reqspindle.yaml"), config_version="0.2")
codes = list(schemas["config-0.2"]["properties"]["policies"]["properties"])
statuses = ["draft", "in_review", "approved", "obsolete"]
units = dict(zip(codes, ["artifact"] * 10 + ["relationship"] * 4 + ["waiver"], strict=True))
completeness_warnings = set(codes[:5] + ["INTERFACE_WITHOUT_COMPONENT"])
unused = "WAIVER_UNUSED"
allocation = "REQUIREMENT_WITHOUT_ALLOCATION"
origin = "REQUIREMENT_WITHOUT_ORIGIN"
maturity = "APPROVED_REQUIREMENT_FROM_UNAPPROVED"
edge_waiver = dict(rule=maturity, artifact="RSP-REQ-001", rationale="Exception",
                  relationship=dict(type="derives_from", target="RSP-REQ-002"))
probe("config-0.2", "valid override and edge declaration",
      dict(config, waivers=[edge_waiver], policies={allocation: {"severity": "warning", "by_status": {"draft": "off"}}}), True)
probe("config-0.2", "unknown version", dict(config, config_version="0.3"), False)
probe("config-0.2", "invariant override", dict(config, policies={"DECOMPOSITION_CYCLE": {"severity": "off"}}), False)
probe("config-0.2", "hygiene status override", dict(config, policies={unused: {"by_status": {"draft": "off"}}}), False)
for label, change in [
    ("blank rationale", dict(rationale=" \t ")), ("wrong source type", dict(artifact="RSP-UC-001")),
    ("wrong relationship", dict(relationship=dict(type="addresses", target="RSP-UC-001"))),
    ("wrong target type", dict(relationship=dict(type="derives_from", target="RSP-UC-001"))),
]:
    probe("config-0.2", label, dict(config, waivers=[dict(edge_waiver, **change)]), False)
duplicate = dict(config, waivers=[edge_waiver, dict(edge_waiver, rationale="Other")])
probe("config-0.2", "duplicate key, different rationale", duplicate, True, gap=True)


def waiver_keys(waivers):
    return {(d["rule"], d["artifact"], d.get("relationship", {}).get("type"),
             d.get("relationship", {}).get("target")) for d in waivers}


assert len(waiver_keys(duplicate["waivers"])) < len(duplicate["waivers"])
print("Semantic duplicate waiver probe: rejected")

rows = {}
for code in codes:
    if code == unused:
        entries = [(None, "warning")]
    elif code == codes[10]:
        entries = [(status, "warning") for status in statuses[:3]]
    elif code in codes[11:14]:
        entries = [("approved", "off" if code.endswith("ALLOCATION") else "warning")]
    else:
        entries = [(status, "warning" if code in completeness_warnings and status in statuses[1:3] else "off")
                   for status in statuses]
    rows[code] = [dict(status=status, severity=severity, origin="built_in", bypass_context=False)
                  for status, severity in entries]
settings = [
    dict(rule=code, settings=rows[code], intrinsic_applicability="Fixture predicate",
         contextual_activation="Fixture predicate") for code in sorted(codes)
]
results = [
    dict(rule=code, unit=units[code], summary=dict(passed=0, violated=0, waived=0, not_applicable=0, disabled=0),
         violations_by_severity=dict(error=0, warning=0, info=0)) for code in sorted(codes)
]


def row(result_rows, code):
    return next(value for value in result_rows if value["rule"] == code)


for code in ["USE_CASE_WITHOUT_ACTOR", "USE_CASE_WITHOUT_REQUIREMENT", origin, allocation]:
    row(results, code)["summary"]["disabled"] = 1
row(results, codes[10])["summary"]["passed"] = 1
row(results, "APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE")["summary"]["not_applicable"] = 1

report = dict(json.loads((m2 / "examples/reports/success.json").read_text()), report_version="0.2",
              integrity="valid", policy_compliance="compliant", evaluation_complete=True,
              diagnostics_complete=True, diagnostic_counts=dict(detected=0, exported=0, omitted=0),
              effective_policies=settings, waivers=[], policy_results=results)
report["summary"].update(infos=0, waived=0)
loc = report["graph"]["artifacts"][0]["location"]


def diag(code, **fields):
    return dict(dict(code=code, severity="error", message="Fixture", artifact_id=None, location=None,
                     related_locations=[], related_location_count=0, details_complete=True), **fields)


def counts(document, errors=0, warnings=0, infos=0, waived=0, diagnostics=()):
    detected = errors + warnings + infos + waived
    return dict(document, summary=dict(document["summary"], errors=errors, warnings=warnings, infos=infos, waived=waived),
                diagnostics=list(diagnostics), diagnostic_counts=dict(detected=detected, exported=len(diagnostics),
                omitted=detected - len(diagnostics)), diagnostics_complete=detected == len(diagnostics))


def consistent(document):
    total = document["summary"]
    seen = document["diagnostics"]
    detected = total["errors"] + total["warnings"] + total["infos"] + total["waived"]
    assert document["diagnostic_counts"] == dict(detected=detected, exported=len(seen), omitted=detected - len(seen))
    assert document["diagnostics_complete"] == (detected == len(seen))
    assert len(canonical(seen)) <= 16 * 1024**2
    operational = {"PROJECT_UNAVAILABLE", "INPUT_UNREADABLE", "GIT_UNAVAILABLE", "GIT_ROOT_INVALID",
                   "GIT_HEAD_UNRESOLVED", "GIT_INSPECTION_FAILED", "INTERNAL_FAILURE"}
    assert (document["status"] == "failure") == any(issue["code"] in operational for issue in seen)
    for issue in seen:
        assert len(canonical(issue)) <= 65536
        if issue["code"] == "DECOMPOSITION_CYCLE":
            assert issue["location"] is not None
        if issue.get("identity"):
            assert issue["artifact_id"] == issue["identity"]["artifact"]
        assert len(issue["related_locations"]) <= issue["related_location_count"]
        if issue["details_complete"]:
            assert len(issue["related_locations"]) == issue["related_location_count"]
            if issue["code"] == "DECOMPOSITION_CYCLE":
                d = issue["details"]
                assert len(d["members"]) == len(d["member_locations"]) == d["member_count"]
                assert len(d["relationships"]) == d["relationship_count"]
                path = d["cycle_example"]
                assert path and path[0] == path[-1] == issue["artifact_id"] == min(d["members"])
                pairs = {(e["source"], e["target"]) for e in d["relationships"]}
                assert all(pair in pairs for pair in zip(path, path[1:]))
    if document["policy_results"] is not None:
        assert [r["rule"] for r in document["policy_results"]] == sorted(codes)
        for r in document["policy_results"]:
            assert r["summary"]["violated"] == sum(r["violations_by_severity"].values())
        policy_errors = sum(r["violations_by_severity"]["error"] for r in document["policy_results"])
        if document["status"] in {"success", "invalid"}:
            assert total["errors"] == policy_errors
            assert (document["status"] == "invalid") == (policy_errors > 0)
        else:
            assert total["errors"] == policy_errors + 1
            assert seen == [recovery_diagnostic]


def semantic_reject(label, document):
    try:
        consistent(document)
    except AssertionError:
        print(f"Semantic fixture rejected: {label}")
    else:
        raise AssertionError(label)


early = dict(report, status="invalid", evaluation_complete=False, integrity="not_evaluated", policy_compliance="not_evaluated",
             graph=None, policy_results=None)
config_failure = dict(early, project=None, sources=[], effective_policies=None, waivers=None)
failure = diag("INTERNAL_FAILURE")
recovery_diagnostic = diag("INTERNAL_FAILURE", message="Report restitution failed.")
probe("report-0.2", "complete success", report, True)
consistent(report)
for severity in ("info", "warning", "error"):

    revised_results = deepcopy(results)
    r = row(revised_results, allocation)
    r["summary"].update(disabled=0, violated=1)
    r["violations_by_severity"][severity] = 1
    revised_settings = deepcopy(settings)
    row(revised_settings, allocation)["settings"][0].update(severity=severity, origin="status", bypass_context=True)
    identity = dict(rule=allocation, artifact="DEMO-REQ-001")
    issue = diag(allocation, severity=severity, artifact_id=identity["artifact"], location=loc, identity=identity, outcome="violated")
    document = counts(dict(report, status="invalid" if severity == "error" else "success",
                           policy_compliance="non_compliant", policy_results=revised_results,
                           effective_policies=revised_settings), **{severity + "s": 1}, diagnostics=[issue])
    probe("report-0.2", f"complete with {severity}", document, True)
    consistent(document)
blocking = document
waived_results = deepcopy(blocking["policy_results"])
row(waived_results, allocation)["summary"].update(violated=0, waived=1)
row(waived_results, allocation)["violations_by_severity"]["error"] = 0
row(waived_results, unused)["summary"]["passed"] = 1
declared = dict(identity, rationale="Exception")
waived_diag = dict(issue, outcome="waived", rationale=declared["rationale"])
waived_report = counts(dict(blocking, status="success", policy_compliance="compliant_with_waivers",
                           policy_results=waived_results, waivers=[declared]), waived=1, diagnostics=[waived_diag])
probe("report-0.2", "waived error stays nonblocking", waived_report, True)
consistent(waived_report)
mixed_results = deepcopy(waived_results)
missing_actor = "USE_CASE_WITHOUT_ACTOR"
row(mixed_results, missing_actor)["summary"].update(disabled=0, violated=1)
row(mixed_results, missing_actor)["violations_by_severity"]["info"] = 1
mixed_settings = deepcopy(waived_report["effective_policies"])
row(mixed_settings, missing_actor)["settings"][0].update(severity="info", origin="status", bypass_context=True)
uc_id = "DEMO-UC-001"
uc_loc = report["graph"]["artifacts"][1]["location"]
info_issue = diag(missing_actor, severity="info", artifact_id=uc_id, location=uc_loc,
                  identity=dict(rule=missing_actor, artifact=uc_id), outcome="violated")
mixed = counts(dict(waived_report, policy_compliance="non_compliant", policy_results=mixed_results,
                    effective_policies=mixed_settings), infos=1, waived=1, diagnostics=[info_issue, waived_diag])
probe("report-0.2", "mixed info and waived error remains nonblocking", mixed, True)
consistent(mixed)
probe("report-0.2", "clipped waiver rationale with exact declaration", dict(waived_report, diagnostics=[dict(issue, outcome="waived", details_complete=False)]), True)

for label, document in [
    ("invalid configuration", counts(config_failure, errors=1, diagnostics=[diag("CONFIG_INVALID")])),
    ("pre-integrity resource rejection", counts(early, errors=1, diagnostics=[diag("INPUT_TOTAL_LIMIT")])),
    ("structural invalidity", counts(dict(early, integrity="invalid"), errors=1, diagnostics=[diag("RELATION_SELF_LINK")])),
    ("operational failure without integrity", counts(dict(early, status="failure"), errors=1, diagnostics=[failure])),
    ("operational failure after valid integrity", counts(dict(early, status="failure", integrity="valid"), errors=1, diagnostics=[failure])),
    ("operational failure after invalid integrity", counts(dict(early, status="failure", integrity="invalid"), errors=2,
                                                             diagnostics=[failure, diag("RELATION_SELF_LINK")])),
    ("interrupted policy evaluation", counts(dict(early, status="failure", integrity="valid"), errors=2, diagnostics=[failure, issue])),
    ("restitution failure after complete blocking evaluation", counts(dict(blocking, status="failure", graph=None), errors=2, diagnostics=[recovery_diagnostic])),
    ("recoverable restitution after no detected issues", counts(dict(report, status="failure", graph=None), errors=1, diagnostics=[recovery_diagnostic])),
    ("recoverable restitution before evaluation completion", counts(dict(early, status="failure", integrity="invalid"), errors=2, diagnostics=[recovery_diagnostic])),
    ("discovery has no eligible artifacts", counts(early, errors=1, diagnostics=[diag("NO_ARTIFACTS")])),
    ("unsafe artifact discovery", counts(early, errors=1, diagnostics=[diag("PATH_UNSAFE")])),
    ("malformed artifact YAML", counts(dict(early, integrity="invalid"), errors=1, diagnostics=[diag("YAML_INVALID")])),
    ("later input limit with earlier malformed artifact", counts(dict(early, integrity="invalid"), errors=2, diagnostics=[diag("YAML_INVALID"), diag("INPUT_TOTAL_LIMIT")])),
    ("retained outcome and aggregates when blocking diagnostic omitted", counts(blocking, errors=1)),
]:
    probe("report-0.2", label, document, True)
    consistent(document)

for label, adverse in [
    ("success with null graph", dict(report, graph=None)),
    ("incomplete with graph", dict(report, evaluation_complete=False)),
    ("invalid complete zero errors", dict(report, status="invalid")),
    ("success compliance not evaluated", dict(report, policy_compliance="not_evaluated")),
    ("complete null graph/settings/results", dict(report, status="invalid", graph=None, effective_policies=None, waivers=None, policy_results=None)),
    ("15 duplicate policy results", dict(report, policy_results=[results[0]] * 15)),
    ("invalid with valid integrity and incomplete scan", counts(dict(early, integrity="valid"), errors=1)),
    ("successful report without Git provenance", dict(report, sources=[])),
    ("result type mismatch", dict(report, policy_results=[dict(results[0], unit="waiver"), *results[1:]])),
]:
    probe("report-0.2", label, adverse, False)

hygiene = diag(unused, severity="warning", artifact_id="RSP-ACT-001", reason="artifact_missing",
               outcome="waived", rationale="Recursive", identity=dict(rule="ACTOR_UNUSED", artifact="RSP-ACT-001"))
probe("report-0.2", "recursive hygiene and incorrect rule key", dict(report, diagnostics=[hygiene]), False)
probe("report-0.2", "non-policy diagnostic with attached policy key",
      dict(early, diagnostics=[dict(failure, identity=identity)]), False)

cycle_doc = counts(dict(early, integrity="invalid"), errors=1, diagnostics=[diag("DECOMPOSITION_CYCLE")])
probe("report-0.2", "cycle with missing details", cycle_doc, False)
cycle = diag("DECOMPOSITION_CYCLE", artifact_id="RSP-REQ-001", location=loc, related_locations=[loc],
             related_location_count=1, details=dict(member_count=2, relationship_count=2,
             members=["RSP-REQ-001", "RSP-REQ-002"], cycle_example=["RSP-REQ-001", "RSP-REQ-002", "RSP-REQ-001"],
             member_locations=[dict(artifact=f"RSP-REQ-00{i}", location=loc) for i in [1, 2]],
             relationships=[dict(source=f"RSP-REQ-00{i}", target=f"RSP-REQ-00{3-i}", type="derives_from") for i in [1, 2]]))
valid_cycle_doc = dict(cycle_doc, diagnostics=[cycle])
probe("report-0.2", "full cycle", valid_cycle_doc, True)
consistent(valid_cycle_doc)
incomplete_details = dict(cycle["details"], relationships=[], member_locations=[], cycle_example=None)
probe("report-0.2", "clipped cycle with explicit omissions",
      dict(cycle_doc, diagnostics=[dict(cycle, details=incomplete_details, details_complete=False)]), True)
for label, adverse in [
    ("cycle marked complete with absent witness/edges/locations", dict(cycle_doc, diagnostics=[dict(cycle, details=incomplete_details)])),
    ("cycle with unrelated witness and empty edges/locations",
     dict(cycle_doc, diagnostics=[dict(cycle, details=dict(incomplete_details, cycle_example=["RSP-REQ-003"] * 3))])),
    ("cycle with unrelated complete witness", dict(cycle_doc, diagnostics=[dict(cycle, details=dict(cycle["details"], cycle_example=["RSP-REQ-003"] * 3))])),
    ("inconsistent diagnostic counts", dict(report, diagnostics_complete=False, diagnostic_counts=dict(detected=0, exported=19, omitted=4))),
    ("valid-state blocking report whose results only count a warning",
     dict(blocking, policy_results=[dict(r, violations_by_severity=dict(error=0, warning=1, info=0)) if r["rule"] == allocation else r for r in blocking["policy_results"]])),
    ("purported success with a policy error subtotal", counts(dict(blocking, status="success"))),
    ("supposed restitution failure with no operational error detected", dict(blocking, status="failure", graph=None)),
]:
    remaining_semantic = label in {"cycle with unrelated complete witness", "inconsistent diagnostic counts"}
    probe("report-0.2", label, adverse, remaining_semantic, gap=remaining_semantic)
    if remaining_semantic:
        semantic_reject(label, adverse)

policies = dict(policies_version="0.1", tool_version="0.1.0", status="success", diagnostics=[],
                project=report["project"], effective_policies=settings, waivers=[edge_waiver])
probe("policies-0.1", "success entirely independent of Git", policies, True)
probe("policies-0.1", "Git provenance prohibited", dict(policies, sources=report["sources"]), False)
probe("policies-0.1", "settings emitted on failure", dict(policies, status="failure", project=None, waivers=None, diagnostics=[failure]), False)
probe("policies-0.1", "null waivers on success", dict(policies, waivers=None), False)
probe("policies-0.1", "waivers emitted on failure", dict(policies, status="failure", effective_policies=None, project=None, diagnostics=[failure]), False)
probe("policies-0.1", "configuration rejection", dict(policies, status="invalid", project=None, effective_policies=None, waivers=None, diagnostics=[diag("CONFIG_INVALID")]), True)
probe("policies-0.1", "reordered status rows", dict(policies, effective_policies=[dict(p, settings=p["settings"][::-1]) for p in settings]), False)
probe("policies-0.1", "illegal status origin on hygiene",
      dict(policies, effective_policies=[dict(p, settings=[dict(p["settings"][0], origin="status")]) if p["rule"] == unused else p for p in settings]), False)

rules = dict(rules_version="0.1", tool_version="0.1.0", status="failure", rules=None, diagnostics=[failure])
probe("rules-0.1", "recoverable failure", rules, True)
probe("rules-0.1", "catalogue emitted on failure", dict(rules, rules=[]), False)
probe("rules-0.1", "empty success catalogue", dict(rules, status="success", rules=[], diagnostics=[]), False)
discovery_codes = schemas["rules-0.1"]["properties"]["rules"]["oneOf"][0]["items"]["properties"]["code"]["enum"]
catalogue_doc = (m2 / "docs/architecture/m2-rules.md").read_text().split("## Catalogue discovery")[1]
mandatory = re.findall(r"\b[A-Z]+(?:_[A-Z]+)+\b", "\n".join(line for line in catalogue_doc.splitlines() if line.startswith("- ")))
assert len(mandatory) == 27 and set(discovery_codes) == set(mandatory) | {"DECOMPOSITION_CYCLE", *codes}
assert len(discovery_codes) == 43 and "DIAGNOSTIC_LIMIT" not in discovery_codes
print("Discovery code agreement: 27 mandatory + 1 SCC + 15 policies")
# Measure compact input only. This construction creates no cycles and writes no fixtures.
side = 1415
links = [{"type": "derives_from", "target": f"A-REQ-{index:03}"} for index in range(1, side + 1)]
sizes = []
for start in range(1, 2 * side + 1, 70):
    block = []
    for index in range(start, min(start + 70, 2 * side + 1)):
        record = dict(id=f"A-REQ-{index:03}", type="requirement", title="x", status="draft", description="x")
        if index > side:
            record["relationships"] = links
        block.append(record)
    data = json.dumps(dict(schema_version="0.1", artifacts=block), separators=(",", ":"))
    sizes.append(len(data.encode("utf-8")))
assert side * side > 2_000_000 and sum(sizes) < 100 * 1024**2 and max(sizes) < 5 * 1024**2
print(f"Acyclic size model: {side * side} edges, {len(sizes)} files, {sum(sizes)} bytes, max file {max(sizes)}")

# Discovery metadata is deliberately mutated independently of the exact code population.
mandatory_groups = {
    "project": mandatory[:6] + ["INPUT_COUNT_LIMIT", "INPUT_TOTAL_LIMIT"],
    "file": mandatory[6:10] + ["INPUT_FILE_LIMIT", "INPUT_DEPTH_LIMIT"],
    "artifact": mandatory[10:15],
    "relationship": mandatory[15:23],
    "group": ["DECOMPOSITION_CYCLE"],
}
mandatory_units = {code: unit for unit, names in mandatory_groups.items() for code in names}
catalogue = [
    dict(code=code, title="Fixture rule", description="Fixture description", category="integrity",
         unit=mandatory_units[code], intrinsic_applicability="Fixture predicate",
         contextual_activation="No gate", defaults=[dict(status=None, severity="error", origin="built_in", bypass_context=False)],
         configurable=False, by_status=False, waivable=False)
    for code in sorted(set(discovery_codes) - set(codes))
]
for code in codes:
    category = {"artifact": "completeness", "relationship": "lifecycle", "waiver": "waiver"}[units[code]]
    catalogue.append(dict(code=code, title="Fixture rule", description="Fixture description", category=category,
                          unit=units[code], intrinsic_applicability="Fixture predicate", contextual_activation="Fixture gate",
                          defaults=rows[code], configurable=True, by_status=code != unused, waivable=code != unused))
rule_success = dict(rules, status="success", diagnostics=[], rules=sorted(catalogue, key=lambda r: r["code"]))
probe("rules-0.1", "full catalogue shape", rule_success, True)
probe("rules-0.1", "duplicate rule with catalogue size unchanged",
      dict(rule_success, rules=[rule_success["rules"][0], *rule_success["rules"][:-1]]), False)
wrong_defaults = [dict(r, configurable=True, waivable=True, defaults=[]) if r["code"] == "DECOMPOSITION_CYCLE" else r
                  for r in rule_success["rules"]]
probe("rules-0.1", "SCC falsely advertised as configurable and waivable",
      dict(rule_success, rules=wrong_defaults), False)

# These are byte arithmetic checks on synthetic diagnostic objects, not runtime output tests.
cap = 64 * 1024
array_cap = 16 * 1024**2
short = diag("INTERNAL_FAILURE", message="é")
padding = cap - len(canonical(short))
one = dict(short, message="é" + "x" * padding)
assert len(canonical(one)) == cap
assert len(canonical(dict(one, message=one["message"][:-1]))) == cap - 1
assert len(canonical(dict(one, message=one["message"] + "x"))) == cap + 1
# 255 full diagnostics plus a final diagnostic of the exact remaining capacity.
remaining = array_cap - 2 - 255 - 255 * cap
last = dict(short, message="é" + "x" * (remaining - len(canonical(short))))
assert len(canonical([one] * 255 + [last])) == array_cap
assert len(canonical([one] * 255 + [dict(last, message=last["message"][:-1])])) == array_cap - 1
assert len(canonical([one] * 255 + [dict(last, message=last["message"] + "x")])) == array_cap + 1
assert "maxItems" not in schemas["config-0.2"]["properties"]["waivers"]
print("Canonical UTF-8 byte arithmetic: exact 65536/16777216 and one byte over")

# State and metadata mutation probes isolate one change in an otherwise admissible fixture.
complete_recovery = counts(dict(blocking, status="failure", graph=None), errors=2,
                           diagnostics=[recovery_diagnostic])
for label, change in (
    ("recovery with extra prior issue", {"diagnostics": [recovery_diagnostic, issue]}),
    ("recovery with wrong standard message", {"diagnostics": [failure]}),
    ("recovery with non-null locator", {"diagnostics": [dict(recovery_diagnostic, location=loc)]}),
    ("recovery retaining the normal graph", {"graph": report["graph"]}),
    ("established integrity without provenance", {"sources": []}),
):
    probe("report-0.2", label, dict(complete_recovery, **change), False)
wrong_error_amount = counts(dict(blocking, status="failure", graph=None), errors=3,
                            diagnostics=[recovery_diagnostic])
probe("report-0.2", "recovery errors differ from policy errors by two", wrong_error_amount, True, gap=True)
semantic_reject("recovery errors differ from policy errors by two", wrong_error_amount)

for label, attrs in (
    ("cycle primary artifact not a requirement", {"artifact_id": "RSP-ACT-001"}),
    ("cycle member not a requirement", {"details": dict(cycle["details"], members=["RSP-ACT-001", "RSP-REQ-002"])}),
    ("cycle witness not requirement-typed", {"details": dict(cycle["details"], cycle_example=["RSP-ACT-001"] * 3)}),
    ("cycle member location uses actor ID", {"details": dict(cycle["details"], member_locations=[
        dict(artifact="RSP-ACT-001", location=loc), cycle["details"]["member_locations"][1]])}),
):
    probe("report-0.2", label, dict(cycle_doc, diagnostics=[dict(cycle, **attrs)]), False)
# Every exported cycle needs both coordinates, independently of clipping.
clipped_cycle = dict(cycle, details=incomplete_details, details_complete=False)
for shape, item in (("full", cycle), ("clipped", clipped_cycle)):
    for label, locator in (
        ("null location", None),
        ("null source", dict(loc, source=None)),
        ("null path", dict(loc, path=None)),
        ("absent source", {"path": loc["path"]}),
        ("absent path", {"source": loc["source"]}),
    ):
        probe("report-0.2", f"{shape} cycle with {label}",
              dict(cycle_doc, diagnostics=[dict(item, location=locator)]), False)

# Mutate only status from a consistent incomplete failure to invalid. A success
# envelope must independently reject each operational code even with zero totals.
for code in (
    "PROJECT_UNAVAILABLE", "INPUT_UNREADABLE", "GIT_UNAVAILABLE", "GIT_ROOT_INVALID",
    "GIT_HEAD_UNRESOLVED", "GIT_INSPECTION_FAILED", "INTERNAL_FAILURE",
):
    operation = diag(code)
    operational_report = counts(dict(early, status="failure"), errors=1, diagnostics=[operation])
    probe("report-0.2", f"failure with {code}", operational_report, True)
    consistent(operational_report)
    probe("report-0.2", f"invalid with {code}", dict(operational_report, status="invalid"), False)
    probe("report-0.2", f"success with {code}", dict(report, diagnostics=[operation]), False)

# Specification fixtures for the M2 side of the historical ApiScale comparison.
source_count_error = diag("SOURCE_COUNT_UNSUPPORTED", location={"source": None, "path": "reqspindle.yaml"})
probe("report-0.2", "rejected source count with no established config metadata",
      counts(config_failure, errors=1, diagnostics=[source_count_error]), True)
probe("report-0.2", "rejected source count falsely retains project name alone",
      counts(dict(config_failure, project="ApiScale reference example"),
             errors=1, diagnostics=[source_count_error]), False)
probe("policies-0.1", "source-count rejection without provenance",
      dict(policies, status="invalid", project=None, waivers=None, effective_policies=None,
           diagnostics=[source_count_error]), True)
probe("report-0.2", "confirmed invalid integrity without Git provenance",
      dict(valid_cycle_doc, sources=[]), False)
probe("report-0.2", "clipped waiver retaining a partial rationale",
      dict(waived_report, diagnostics=[dict(waived_diag, details_complete=False, rationale="Ex")]), False)
probe("report-0.2", "cycle edge uses non-requirement ID", dict(cycle_doc, diagnostics=[
    dict(cycle, details=dict(cycle["details"], relationships=[
        dict(cycle["details"]["relationships"][0], target="RSP-ACT-001"),
        cycle["details"]["relationships"][1],
    ]))
]), False)

for label, change in (
    ("wrong built-in severity", dict(severity="error")),
    ("built-in bypass", dict(bypass_context=True)),
    ("explicit enabled with missing bypass", dict(severity="warning", origin="status", bypass_context=False)),
    ("explicit off with bypass", dict(severity="off", origin="global", bypass_context=True)),
):
    changed_settings = deepcopy(settings)
    row(changed_settings, allocation)["settings"][0].update(change)
    probe("policies-0.1", label, dict(policies, effective_policies=changed_settings), False)
    probe("report-0.2", label, dict(report, effective_policies=changed_settings), False)

# Golden no-refill fixture. Equal-width member-location entries make the fitting
# prefix calculable directly. This checks expected output bytes, without a reducer.
members = [f"RSP-REQ-{index:03}" for index in range(1, 351)]
long_location = {"source": "fixture", "path": ("é" * 100 + "/") * 2 + "bundle.yaml"}
location_rows = [dict(artifact=member, location=long_location) for member in members]
edge_rows = [dict(source=source, type="derives_from", target=target)
             for source, target in zip(members, members[1:] + members[:1], strict=True)]
complete_details = dict(member_count=len(members), relationship_count=len(edge_rows), members=members,
                        member_locations=location_rows, relationships=edge_rows, cycle_example=members + members[:1])
large_cycle = diag("DECOMPOSITION_CYCLE", artifact_id=members[0], location=long_location,
                   related_locations=[long_location] * (len(members) - 1), related_location_count=len(members) - 1,
                   details=complete_details)
base = dict(large_cycle, details_complete=False, related_locations=[],
            details=dict(complete_details, cycle_example=None, member_locations=[]))
assert len(canonical(dict(base, related_locations=large_cycle["related_locations"]))) > cap
assert len(canonical(dict(base, details=dict(base["details"], member_locations=location_rows)))) > cap
base_bytes = len(canonical(base))
item_widths = {len(canonical(entry)) for entry in location_rows}
assert len(item_widths) == 1
entry_bytes = item_widths.pop()
kept = min(len(location_rows), (cap - base_bytes + 1) // (entry_bytes + 1))
assert 0 < kept < len(location_rows)
golden_cycle = dict(base, details=dict(base["details"], member_locations=location_rows[:kept]))
next_prefix = dict(base, details=dict(base["details"], member_locations=location_rows[:kept + 1]))
assert len(canonical(golden_cycle)) <= cap < len(canonical(next_prefix))
probe("report-0.2", "no-refill cycle golden shape", dict(cycle_doc, diagnostics=[golden_cycle]), True)
print(f"No-refill golden: 0 related locations; {kept}/{len(members)} member locations; "
      f"{len(canonical(golden_cycle))} bytes; next prefix {len(canonical(next_prefix))} bytes")

# Budget arithmetic for the order boundary: an oversized item is skipped before
# the first representable cumulative overflow. A later small item could fit the
# remaining bytes, so skipping the array-overflow item would change the result.
oversized = dict(one, message=one["message"] + "x")
before = [one] * 255
representable_overflow = dict(last, message=last["message"] + "x")
assert len(canonical(oversized)) > cap
assert len(canonical(representable_overflow)) <= cap
assert len(canonical(before + [representable_overflow])) == array_cap + 1
assert len(canonical(before + [short])) < array_cap
print("Golden selection boundary: mandatory oversized skip; representable overflow stops before smaller follower")
