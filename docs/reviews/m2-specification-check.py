"""Static M2 review checks. Run with the M2 and M1 source trees as arguments."""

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
assert changed == {"RSP-REQ-013", "RSP-REQ-014", "RSP-REQ-015"}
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


def check(schema, label, instance, expected, gap=False):
    valid = Draft202012Validator(schemas[schema], registry=registry).is_valid(instance)
    print(f"{schema}: {label}: {'accepted' if valid else 'rejected'}" + (" (contract gap)" if gap else ""))
    assert valid == expected


config = bundle(m2 / "reqspindle.yaml")
config["config_version"] = "0.2"
config["policies"] = {"REQUIREMENT_WITHOUT_ALLOCATION": {"severity": "warning", "by_status": {"draft": "off"}}}
edge_waiver = {"rule": "APPROVED_REQUIREMENT_FROM_UNAPPROVED", "artifact": "RSP-REQ-001",
               "relationship": {"type": "derives_from", "target": "RSP-REQ-002"}, "rationale": "Historical exception"}
config["waivers"] = [edge_waiver]
check("config-0.2", "override and edge waiver", config, True)
check("config-0.2", "unknown version", dict(config, config_version="0.3"), False)
check("config-0.2", "invariant override", dict(config, policies={"DECOMPOSITION_CYCLE": {"severity": "off"}}), False)
check("config-0.2", "blank rationale", dict(config, waivers=[dict(edge_waiver, rationale=" \t ")]), False)
check("config-0.2", "incompatible edge", dict(config, waivers=[dict(edge_waiver, relationship={"type": "addresses", "target": "RSP-UC-001"})]), True, True)
check("config-0.2", "duplicate waiver", dict(config, waivers=[edge_waiver, dict(edge_waiver, rationale="Other")]), True, True)

report = dict(json.loads((m2 / "examples/reports/success.json").read_text()), report_version="0.2",
              integrity="valid", policy_compliance="compliant", evaluation_complete=True,
              diagnostics_complete=True, diagnostic_counts=dict(detected=0, exported=0, omitted=0),
              effective_policies=[], waivers=[])
report["summary"].update(infos=0, waived=0)
codes = schemas["config-0.2"]["properties"]["policies"]["properties"]
units = ["artifact"] * 10 + ["relationship"] * 4 + ["waiver"]
report["policy_results"] = [
    dict(rule=rule, unit=unit,
         summary=dict(passed=0, violated=0, waived=0, not_applicable=0, disabled=0),
         violations_by_severity=dict(error=0, warning=0, info=0))
    for rule, unit in zip(codes, units, strict=True)
]
report["effective_policies"] = [
    dict(rule=rule, settings=[dict(status=status, severity=severity, origin="built_in", bypass_context=False)
                             for status in statuses],
         intrinsic_applicability="See rule catalogue", contextual_activation="See rule catalogue")
    for rule, statuses, severity in [
        (rule, ["draft", "in_review", "approved", "obsolete"], "warning") for rule in list(codes)[:10]
    ] + [(list(codes)[10], ["draft", "in_review", "approved"], "warning")]
      + [(rule, ["approved"], "warning") for rule in list(codes)[11:14]]
      + [("WAIVER_UNUSED", [None], "warning")]
]
check("report-0.2", "positive report shape", report, True)
check("report-0.2", "blocking policy graph shape", dict(report, status="invalid", policy_compliance="non_compliant", summary=dict(report["summary"], errors=1)), True)
check("report-0.2", "success with null graph", dict(report, graph=None), False)
check("report-0.2", "incomplete with graph", dict(report, evaluation_complete=False), False)
check("report-0.2", "invalid complete valid graph without errors", dict(report, status="invalid"), True, True)
check("report-0.2", "success while compliance not evaluated", dict(report, policy_compliance="not_evaluated"), True, True)
check("report-0.2", "complete with null graph, settings and results", dict(report, status="invalid", graph=None, effective_policies=None, waivers=None, policy_results=None), True, True)
check("report-0.2", "fifteen copies of one result", dict(report, policy_results=[report["policy_results"][0]] * 15), True, True)
check("report-0.2", "inconsistent truncation counts", dict(report, diagnostic_counts=dict(detected=0, exported=19, omitted=4)), True, True)

diagnostic = dict(code="WAIVER_UNUSED", severity="warning", message="Unused", artifact_id="RSP-REQ-001",
                  location=None, related_locations=[], reason="artifact_missing", outcome="waived",
                  rationale="Recursive", identity=dict(rule="ACTOR_UNUSED", artifact="RSP-REQ-001"))
check("report-0.2", "waived hygiene with mismatched identity", dict(report, diagnostics=[diagnostic]), True, True)
cycle = dict(code="DECOMPOSITION_CYCLE", severity="error", message="Cycle", artifact_id=None, location=None, related_locations=[])
early = dict(report, status="invalid", integrity="invalid", evaluation_complete=False, graph=None,
             policy_results=None, policy_compliance="not_evaluated", summary=dict(report["summary"], errors=1))
check("report-0.2", "cycle with missing details", dict(early, diagnostics=[cycle]), False)
check("report-0.2", "cycle with empty edges/locations and unrelated witness",
      dict(early, diagnostics=[dict(cycle, details=dict(members=["RSP-REQ-001", "RSP-REQ-002"],
           cycle_example=["RSP-REQ-003"] * 3, relationships=[], member_locations=[]))]), True, True)

rules = dict(rules_version="0.1", tool_version="0.1.0", status="failure", rules=None, diagnostics=[])
check("rules-0.1", "failure envelope", rules, True)
check("rules-0.1", "rules emitted on failure", dict(rules, rules=[]), False)
check("rules-0.1", "empty success catalogue", dict(rules, status="success", rules=[]), True, True)
policies = dict(policies_version="0.1", tool_version="0.1.0", status="success", diagnostics=[],
                sources=report["sources"], project=report["project"], effective_policies=report["effective_policies"],
                waivers=[edge_waiver])
check("policies-0.1", "success shape", policies, True)
check("policies-0.1", "settings on failure", dict(policies, status="failure"), False)
check("policies-0.1", "null waivers on success", dict(policies, waivers=None), True, True)
check("policies-0.1", "waivers emitted on failure", dict(policies, status="failure", effective_policies=None), True, True)

# Measure compact input only. This construction creates no cycles and writes no fixtures.
side = 1415
links = [{"type": "derives_from", "target": f"A-REQ-{index:03}"} for index in range(1, side + 1)]
sizes = []
for start in range(1, 2 * side + 1, 70):
    block = []
    for index in range(start, min(start + 70, 2 * side + 1)):
        row = dict(id=f"A-REQ-{index:03}", type="requirement", title="x", status="draft", description="x")
        if index > side:
            row["relationships"] = links
        block.append(row)
    data = json.dumps(dict(schema_version="0.1", artifacts=block), separators=(",", ":"))
    sizes.append(len(data.encode("utf-8")))
assert side * side > 2_000_000 and sum(sizes) < 100 * 1024**2 and max(sizes) < 5 * 1024**2
print(f"Acyclic size model: {side * side} edges, {len(sizes)} files, {sum(sizes)} bytes, max file {max(sizes)}")
