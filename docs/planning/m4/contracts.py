"""Generate offline design schemas from frozen released schemas and scoped M4 deltas."""
from copy import deepcopy
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
URI = "https://reqspindle.invalid/planning/m4/"
RULE = "REQUIREMENT_WITHOUT_TEST_COVERAGE"
TEMPLATE = "REQUIREMENT_WITHOUT_ORIGIN"
VERSIONS = {
    "rules-0.1": "rules-0.2", "policies-0.1": "policies-0.2",
    "config-0.2": "config-0.2", "project-config-0.3": "project-config-0.3",
    "report-0.2": "report-0.3", "shared": "shared-2",
    "normalized-input-1": "normalized-input-2", "identities-1": "identities-2",
    "portal-data-0.1": "portal-data-0.2", "build-result-0.1": "build-result-0.2",
}

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def obj(**props):
    return dict(type="object", required=list(props), additionalProperties=False, properties=props)

def ref(name, fragment=""):
    return {"$ref": URI + name + ".schema.json" + fragment}

def const(value):
    return {"const": value}

def array(items):
    return {"type": "array", "items": items}

def nullable(schema):
    return {"anyOf": [schema, {"type": "null"}]}

def test_field(field, shape):
    return {"required": [field], "properties": {field: shape}}

def state(field, value, then, otherwise=None):
    rule = {"if": test_field(field, const(value)), "then": {"properties": then}}
    if otherwise is not None:
        rule["else"] = {"properties": otherwise}
    return rule

def add_fields(schema, **props):
    schema["properties"].update(props)
    schema["required"].extend(props)

def replace(value, swaps):
    if isinstance(value, dict):
        return {key: replace(item, swaps) for key, item in value.items()}
    if isinstance(value, list):
        return [replace(item, swaps) for item in value]
    if isinstance(value, str):
        for old, new in swaps.items():
            value = value.replace(old, new)
    return value

def catalogue_delta(node):
    """Expand only enum populations and exact clauses applicable to the origin-like rule."""
    if isinstance(node, list):
        for item in list(node):
            catalogue_delta(item)
        return
    if not isinstance(node, dict):
        return
    for value in list(node.values()):
        catalogue_delta(value)
    if TEMPLATE in node.get("enum", []):
        node["enum"].append(RULE)
    for count in ("minItems", "maxItems"):
        if node.get(count) in (15, 43):
            node[count] += 1
    props = node.get("properties", {})
    if TEMPLATE in props:
        props[RULE] = deepcopy(props[TEMPLATE])
    for key in ("allOf", "prefixItems"):
        for clause in list(node.get(key, [])):
            match = clause.get("if", clause.get("contains", clause)).get("properties", {})
            slot = next((name for name, value in match.items() if value.get("const") == TEMPLATE), None)
            if slot is None:
                continue
            new = replace(clause, {TEMPLATE: RULE})
            changes = new.get("then", {}).get("properties", {})
            if "defaults" in changes:
                changes["defaults"]["const"] = [row for row in changes["defaults"]["const"] if row["status"] == "approved"]
                changes["title"] = const("Requirement without test coverage")
            if "settings" in changes:
                settings = changes["settings"]
                if "prefixItems" in settings:
                    settings["prefixItems"] = [row for row in settings["prefixItems"] if row["properties"]["status"] == const("approved")]
                    settings["allOf"] = [row for row in settings["allOf"] if row["contains"]["properties"]["status"] == const("approved")]
                    settings["minItems"] = settings["maxItems"] = 1
            node[key].append(new)

def attach_facts(schema, *, authority=False):
    add_fields(schema, coverage=nullable(ref("facts", "#/$defs/coverage")),
               coverage_policy=nullable(array(ref("facts", "#/$defs/policy"))))
    pair = ["coverage", "coverage_policy"]
    if authority:
        add_fields(schema, traceability_facts=nullable(array(ref("authority", "#/$defs/row"))))
        pair.append("traceability_facts")
    schema.setdefault("allOf", []).append(state("graph", None, {f: const(None) for f in pair},
                                                 {f: {"not": const(None)} for f in pair}))

def amend_usage(schema):
    schema["anyOf"][0]["items"] = {
        "oneOf": [
            ref("facts", "#/$defs/coverageWaiverUsage"),
            {"allOf": [schema["anyOf"][0]["items"], {"not": test_field("key", test_field("rule", const(RULE)))}]},
        ]
    }

def authority_schema():
    req = {"type": "string", "pattern": r"^[A-Z][A-Z0-9]*-REQ-(?:00[1-9]|0[1-9][0-9]|[1-9][0-9]{2,})(?![\s\S])"}
    tst = deepcopy(req)
    tst["pattern"] = req["pattern"].replace("-REQ-", "-TST-")
    return {"$schema": "https://json-schema.org/draft/2020-12/schema",
            "$id": URI + "authority.schema.json", "$defs": {
                "row": obj(requirement_id=req, method_mask={"enum": [0, 1, 2, 3]},
                           verifies=array(obj(test_id=tst, eligible={"type": "boolean"})))}}

def generate():
    prior = {name: read(ROOT / "schemas" / (name + ".schema.json"))
             for name in VERSIONS if name != "build-result-0.1"}
    prior["build-result-0.1"] = read(ROOT / "docs/planning/m3-implementation/schemas/build-result-0.1.schema.json")
    swaps = {doc["$id"]: URI + VERSIONS[name] + ".schema.json" for name, doc in prior.items()}
    artifact_records = "https://reqspindle.invalid/schema/artifacts-0.1.schema.json#/$defs/artifact"
    swaps[artifact_records + "\0"] = URI + "artifacts-0.2.schema.json#/$defs/artifact"
    generated = {}
    for name, original in prior.items():
        doc = replace(original, {key: val for key, val in swaps.items() if "\0" not in key})
        # Change only exact record-schema references, not ID/location and source primitives.
        def records(node):
            if isinstance(node, dict):
                if node.get("$ref") == artifact_records:
                    node["$ref"] = swaps[artifact_records + "\0"]
                for val in node.values():
                    records(val)
            elif isinstance(node, list):
                for val in node:
                    records(val)
        records(doc)
        catalogue_delta(doc)
        generated[VERSIONS[name]] = doc
    for name, field, value in [
        ("report-0.3", "report_version", "0.3"), ("rules-0.2", "rules_version", "0.2"),
        ("policies-0.2", "policies_version", "0.2"), ("normalized-input-2", "input_version", 2),
        ("build-result-0.2", "build_version", "0.2"),
    ]:
        generated[name]["properties"][field] = const(value)
    # Build result changes only the diagnostic item and discriminator.
    build = deepcopy(prior["build-result-0.1"])
    build["$id"] = URI + "build-result-0.2.schema.json"
    build["properties"]["build_version"] = const("0.2")
    old_report = prior["report-0.2"]["$id"]
    generated["build-result-0.2"] = replace(build, {old_report + "#/$defs/diagnostic": URI + "report-0.3.schema.json#/$defs/diagnostic"})
    report = generated["report-0.3"]
    attach_facts(report)
    diagnostic = report["$defs"]["diagnostic"]
    diagnostic["allOf"].append({
        "if": test_field("identity",test_field("waiver_rule",const(RULE))),
        "then": {"properties":{"reason":{"enum":["artifact_missing","rule_not_applicable","rule_disabled","violation_absent"]}}},
    })
    normalized = generated["normalized-input-2"]
    attach_facts(normalized, authority=True)
    amend_usage(normalized["properties"]["waiver_usage"])
    evaluation = {"properties": {
        "graph_available": const(True), "evaluation_complete": const(True), "integrity": const("valid"),
    }, "oneOf": [
        {"properties":{"status":const("success"),"exit_code":const(0)}},
        {"properties":{"status":const("invalid"),"exit_code":const(1)}},
    ]}
    evaluation["allOf"] = [
        {"if": {"properties":{"summary":test_field("errors",const(0))}},
         "then":{"properties":{"status":const("success"),"exit_code":const(0)}},
         "else":{"properties":{"status":const("invalid"),"exit_code":const(1)}}},
        {"if":{"properties":{"summary":{"anyOf":[test_field(k,{"minimum":1}) for k in ("errors","warnings","infos")]}}},
         "then":{"properties":{"policy_compliance":const("non_compliant")}},
         "else":{"if":{"properties":{"summary":test_field("waived",{"minimum":1})}},
                 "then":{"properties":{"policy_compliance":const("compliant_with_waivers")}},
                 "else":{"properties":{"policy_compliance":const("compliant")}}}},
    ]
    diagnostic_only = {"properties": {
        "graph_available": const(False), "evaluation_complete": const(False),
        "status": const("invalid"), "exit_code": const(1), "integrity":{"enum":["invalid","not_evaluated"]},
        "policy_compliance": const("not_evaluated"), "summary": test_field("errors",{"minimum":1}),
    }}
    definitive = nullable(array({"properties":{"usage":{"enum":["used","unused"]}}}))
    incomplete = nullable(array({"properties":{"usage":{"enum":["used","unknown"]}}}))
    normalized["allOf"].append(state("mode", "engineering",
        {"graph":{"type":"object"},"evaluation":evaluation,"waiver_usage":definitive},
        {"graph":const(None),"evaluation":diagnostic_only,"waiver_usage":incomplete,"results":const(None)}))
    identity = generated["identities-2"]
    identity["oneOf"][0]["properties"]["domain"] = const("reqspindle-generation-v2")
    for published in (identity["oneOf"][0]["properties"]["input"], identity["$defs"]["published_input"]):
        attach_facts(published, authority=True)
        amend_usage(published["properties"]["waiver_usage"])
        published["allOf"].append(state("mode", "engineering",
            {"graph":{"type":"object"},"facts":{"properties":{"validation":evaluation}},"waiver_usage":definitive},
            {"graph":const(None),"facts":{"properties":{"validation":diagnostic_only}},
             "waiver_usage":incomplete,"results":const(None)}))
    portal = generated["portal-data-0.2"]
    kinds = {}
    for shard in portal["oneOf"]:
        props = shard["properties"]
        props["schema_version"] = const("0.2")
        kinds[props["kind"]["const"]] = shard
    amend_usage(kinds["waiver"]["properties"]["usage"])
    bootstrap = kinds["bootstrap"]
    add_fields(bootstrap, global_coverage=nullable(ref("facts", "#/$defs/aggregate")))
    bootstrap.setdefault("allOf", []).append(state("mode", "engineering",
        {"global_coverage": {"not": const(None)}}, {"global_coverage": const(None)}))
    authority = authority_schema()
    digest = deepcopy(bootstrap["properties"]["generation_id"])
    path = {"type": "string", "pattern": "^trace/[0-9a-f]{64}\\.json$"}
    size = {"type": "integer", "minimum": 1, "maximum": 16 * 1024 * 1024}
    lane = {"enum": ["records", "requirement", "verifies", "allocates", "scopes", "descendants"]}
    # Ordinals and n-of-artifacts counts are bounded by the released total authored byte budget.
    number = {"type":"integer","minimum":0,"maximum":100 * 1024 * 1024}
    key = dict(array(number),minItems=2,maxItems=2)
    pointer = obj(lane=lane, first=key, last=key, path=path, size=size, sha256=digest)
    add_fields(bootstrap, traceability_index=nullable(obj(path=path, size=size, sha256=digest)))
    bootstrap["allOf"].append(state("mode", "engineering", {
        "traceability_index":{"type":"object"},"facts":{"properties":{"validation":evaluation}},
    }, {"traceability_index":const(None),"facts":{"properties":{"validation":diagnostic_only}}}))
    facts = read(HERE / "schemas/facts.schema.json")["$defs"]
    fact = deepcopy(facts["fact"])
    policy = deepcopy(facts["policy"])
    for shape in (fact,policy):
        del shape["properties"]["requirement_id"]
        shape["required"].remove("requirement_id")
    fact["properties"]["descendant_coverage"] = ref("facts","#/$defs/ratio")
    for k in ("assessed","covered"):
        facts["ratio"]["properties"][k] = number
    fact["properties"]["descendant_coverage"] = facts["ratio"]
    fact["properties"]["eligible_test_count"] = number
    policy["properties"]["waiver_identity"] = nullable(number)
    for variant in policy["allOf"]:
        assigned = variant.get("then",{}).get("properties",{})
        if "waiver_identity" in assigned:
            assigned["waiver_identity"] = number
    artifact_pointer = obj(path={"type":"string","pattern":r"^data/[a-f0-9]{64}\.json$"},size=size,sha256=digest,
                           kind={"enum":["artifact","assembly"]})
    partition = obj(schema_version=const("0.2"), generation_id=digest, kind=const("traceability"), lane=lane,
                    rows={"type": "array", "minItems": 1})
    partition["allOf"] = [
        state("lane", name, {"rows": array(shape)}) for name, shape in {
            "records":obj(ordinal=number,slot=number,artifact=artifact_pointer),
            "requirement": obj(ordinal=number,fact=fact,policy=policy,method_mask={"enum":[0,1,2,3]}),
            "verifies": obj(requirement=number,test=number,eligible={"type":"boolean"}),
            "allocates": obj(requirement=number,target=number),
            "scopes": obj(artifact=number,seed=number),
            "descendants": obj(parent=number,child=number),
        }.items()
    ]
    ordered_index = obj(schema_version=const("0.2"), generation_id=digest, kind=const("traceability-index"),
                        partitions=array(pointer), children=array(pointer))
    ordered_index["oneOf"] = [
        {"properties":{"partitions":{"maxItems":0},"children":{"minItems":1}}},
        {"properties":{"children":{"maxItems":0}}},
    ]
    portal["oneOf"].extend([partition, ordered_index])
    generated["authority"] = authority
    return generated

if __name__ == "__main__":
    destination = Path(sys.argv[1])
    destination.mkdir(parents=True, exist_ok=True)
    for name, schema in generate().items():
        (destination / (name + ".schema.json")).write_text(json.dumps(schema, indent=2) + "\n", encoding="utf-8")
