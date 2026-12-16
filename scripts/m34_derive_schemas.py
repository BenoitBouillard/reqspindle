"""Derive the M3.4 document-aware schema successors from the released schemas.

The committed files under schemas/ are authoritative. This helper documents how
each successor composes released definitions by reference and overrides only
the members that carry artifact records, diagnostics, the rule catalogue,
publication reasons or document facts. Released schema files are never edited.
Run from the repository root: python scripts/m34_derive_schemas.py
"""

import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "schemas"
BASE = "https://reqspindle.invalid/"
DRAFT = "https://json-schema.org/draft/2020-12/schema"
IDS = {
    "artifacts-0.1": BASE + "schema/artifacts-0.1.schema.json",
    "artifacts-0.2": BASE + "planning/m4/artifacts-0.2.schema.json",
    "report-0.3": BASE + "planning/m4/report-0.3.schema.json",
    "report-0.4": BASE + "schema/report-0.4.schema.json",
    "rules-0.2": BASE + "planning/m4/rules-0.2.schema.json",
    "rules-0.3": BASE + "schema/rules-0.3.schema.json",
    "build-result-0.2": BASE + "planning/m4/build-result-0.2.schema.json",
    "build-result-0.3": BASE + "schema/build-result-0.3.schema.json",
    "normalized-input-2": BASE + "planning/m4/normalized-input-2.schema.json",
    "normalized-input-3": BASE + "schema/normalized-input-3.schema.json",
    "identities-2": BASE + "planning/m4/identities-2.schema.json",
    "identities-3": BASE + "schema/identities-3.schema.json",
    "portal-data-0.2": BASE + "planning/m4/portal-data-0.2.schema.json",
    "portal-data-0.3": BASE + "schema/portal-data-0.3.schema.json",
    "portal-manifest-0.1": BASE + "planning/m3/portal-manifest-0.1.schema.json",
    "portal-manifest-0.2": BASE + "schema/portal-manifest-0.2.schema.json",
    "supplemental-resources-0.1": BASE + "planning/m3/supplemental-resources-0.1.schema.json",
}
NEW = ("artifacts-0.3", "report-0.5", "report-0.6", "build-result-0.4",
       "build-result-0.5", "normalized-input-4", "normalized-input-5", "identities-4",
       "identities-5", "portal-data-0.4", "portal-data-0.5", "portal-manifest-0.3",
       "portal-manifest-0.4")
IDS.update({name: BASE + f"schema/{name}.schema.json" for name in NEW})
CODES = ["DOCUMENT_REFERENCE_INVALID", "DOCUMENT_SECTION_MISSING"]
REASONS = ["invalid", "outside_source", "unsafe", "missing", "limit", "encoding", "section_missing"]
SOURCE_KEY = {"type": "string", "pattern": "^[a-z][a-z0-9-]*(?![\\s\\S])"}
LOGICAL_PATH = {"type": "string", "maxLength": 4096,
                "pattern": "^(?!/)(?!.*(?:^|/)\\.{1,2}(?:/|$))[^\\\\/\\x00-\\x1f]+(?:/[^\\\\/\\x00-\\x1f]+)*(?![\\s\\S])"}
DIGEST = {"type": "string", "maxLength": 64, "pattern": "^[0-9a-f]{64}(?![\\s\\S])"}


def load(name):
    return json.loads((ROOT / f"{name}.schema.json").read_text(encoding="utf-8"))


def ref(name, pointer=""):
    return {"$ref": IDS[name] + ("#" + pointer if pointer else "")}


def head(name, title=None):
    document = {"$schema": DRAFT, "$id": IDS[name]}
    if title:
        document["title"] = title
    return document


def compose(name, base, version_key, version, overrides, *, required_extra=(), allof=True, title=None):
    """Reference every released member except the overridden ones."""
    released = load(base)
    properties = {key: ref(base, f"/properties/{key}") for key in released["properties"]}
    properties[version_key] = {"const": version}
    properties.update(overrides)
    document = head(name, title)
    document.update(type="object", properties=properties,
                    required=[*released["required"], *required_extra], additionalProperties=False)
    if allof and "allOf" in released:
        document["allOf"] = [ref(base, f"/allOf/{index}") for index in range(len(released["allOf"]))]
    return document


def artifacts():
    document = load("artifacts-0.2")
    document["$id"] = IDS["artifacts-0.3"]
    document["title"] = "ReqSpindle normalized artifact bundle 0.3"
    document["properties"]["schema_version"] = {"const": "0.3"}
    document["$defs"]["documentReference"] = {
        "type": "string", "minLength": 1, "maxLength": 1024, "pattern": "\\S",
        "$comment": "Reference grammar, resolution and section matching are evaluated semantically and reported as warnings.",
    }
    document["$defs"]["artifact"]["properties"]["documents"] = {
        "type": "array", "items": {"$ref": "#/$defs/documentReference"}, "uniqueItems": True,
    }
    return document


def report_standalone():
    graph = copy.deepcopy(load("report-0.3")["$defs"]["graph"])
    entry = graph["properties"]["artifacts"]["items"]["properties"]
    entry["record"] = ref("artifacts-0.3", "/$defs/artifact")
    entry["location"]["properties"]["path"] = ref("report-0.3", "/$defs/path")
    document = compose("report-0.5", "report-0.3", "report_version", "0.5", {
        "diagnostics": {"type": "array", "items": {"$ref": "#/$defs/diagnostic"}, "maxItems": 1000},
        "graph": {"oneOf": [{"$ref": "#/$defs/graph"}, {"type": "null"}]},
    }, title="ReqSpindle document-aware validation report 0.5")
    document["$defs"] = {
        "graph": graph,
        "diagnostic": {"oneOf": [ref("report-0.3", "/$defs/diagnostic"), {"$ref": "#/$defs/document_diagnostic"}]},
        "document_diagnostic": {
            "type": "object",
            "properties": {
                "code": {"enum": CODES}, "severity": {"const": "warning"},
                "message": {"type": "string", "minLength": 1, "pattern": "\\S"},
                "artifact_id": ref("artifacts-0.1", "/$defs/artifactId"),
                "location": ref("report-0.3", "/$defs/location"),
                "related_locations": {"type": "array", "maxItems": 0},
                "related_location_count": {"const": 0}, "details_complete": {"const": True},
                "document": {
                    "type": "object",
                    "properties": {"reference": ref("artifacts-0.3", "/$defs/documentReference"),
                                   "reason": {"enum": REASONS}},
                    "required": ["reference", "reason"], "additionalProperties": False,
                },
            },
            "required": ["code", "severity", "message", "artifact_id", "location", "related_locations",
                         "related_location_count", "details_complete", "document"],
            "additionalProperties": False,
            "if": {"properties": {"code": {"const": "DOCUMENT_SECTION_MISSING"}}},
            "then": {"properties": {"document": {"properties": {"reason": {"const": "section_missing"}}}}},
            "else": {"properties": {"document": {"properties": {"reason": {"not": {"const": "section_missing"}}}}}},
        },
    }
    return document


def report_federated():
    document = compose("report-0.6", "report-0.4", "report_version", "0.6", {
        "diagnostics": {"type": "array", "items": {"$ref": "#/$defs/diagnostic"}},
        "graph": ref("report-0.5", "/properties/graph"),
    }, title="ReqSpindle document-aware federated validation report 0.6")
    document["$defs"] = {"diagnostic": {"oneOf": [
        ref("report-0.4", "/$defs/diagnostic"), ref("report-0.5", "/$defs/document_diagnostic"),
    ]}}
    released = load("report-0.4")["properties"]["diagnostics"]
    for key, value in released.items():
        if key not in ("items", "type"):
            document["properties"]["diagnostics"][key] = value
    return document


def catalogue_defs():
    """Document-aware rule catalogue carried by normalized input 4/5 and proofs 4/5.

    The context-free `reqspindle rules` command keeps rules 0.3 (backward compatibility);
    the two fixed document warning rules appear only in document-aware generator input.
    """
    item = "/properties/rules/oneOf/0/items"
    shared = {key: ref("rules-0.2", f"{item}/properties/{key}") for key in (
        "title", "description", "unit", "intrinsic_applicability", "contextual_activation", "defaults")}
    return {
        "catalogue": {"type": "array", "items": {"oneOf": [
            ref("rules-0.3", f"{item}/oneOf/0"), ref("rules-0.3", f"{item}/oneOf/1"),
            ref("normalized-input-4", "/$defs/document_rule"),
        ]}},
        "document_rule": {
            "type": "object",
            "properties": {**shared, "code": {"enum": CODES}, "category": {"const": "document"},
                           "configurable": {"const": False}, "by_status": {"const": False},
                           "waivable": {"const": False}},
            "required": ["title", "description", "category", "unit", "intrinsic_applicability",
                         "contextual_activation", "defaults", "configurable", "by_status", "waivable", "code"],
            "additionalProperties": False,
        },
    }


def build_result(name, base, version, diagnostics):
    overrides = {}
    if base == "build-result-0.2":
        # The released federated result already admits open reason strings.
        publication = copy.deepcopy(load(base)["properties"]["publication"])
        reasons = publication["properties"]["reasons"]
        reasons["items"]["enum"].append("DOCUMENT_NOT_COMMITTED")
        reasons["maxItems"] += 1
        overrides["publication"] = publication
    engineering = {"oneOf": [{"type": "array", "items": diagnostics, "maxItems": 1000}, {"type": "null"}]}
    return compose(name, base, "build_version", version, {
        **overrides,
        "diagnostics": {"type": "object", "properties": {
            "engineering": engineering,
            "portal": ref("build-result-0.2", "/properties/diagnostics/properties/portal"),
        }, "required": ["engineering", "portal"], "additionalProperties": False},
    }, title=f"ReqSpindle document-aware build result {version}")


def documents_member():
    reference = {
        "type": "object",
        "properties": {
            "artifact": ref("artifacts-0.1", "/$defs/artifactId"),
            "index": {"type": "integer", "minimum": 0},
            "reference": ref("artifacts-0.3", "/$defs/documentReference"),
            "source": SOURCE_KEY,
            "path": {"anyOf": [LOGICAL_PATH, {"type": "null"}]},
            "fragment": {"anyOf": [{"type": "string", "minLength": 1}, {"type": "null"}]},
            "state": {"enum": ["resolved", "target_unavailable", "section_missing"]},
            "reason": {"anyOf": [{"enum": REASONS}, {"type": "null"}]},
        },
        "required": ["artifact", "index", "reference", "source", "path", "fragment", "state", "reason"],
        "additionalProperties": False,
    }
    identity = {"source": SOURCE_KEY, "path": LOGICAL_PATH,
                "size": {"type": "integer", "minimum": 0, "maximum": 1048576}, "sha256": DIGEST,
                "provenance": {"enum": ["committed_match", "unknown"]}}
    return reference, identity


def normalized(name, base, version, graph, diagnostics):
    reference, identity = documents_member()
    file_row = {"type": "object", "properties": {**identity, "text": {"type": "string"}},
                "required": [*identity, "text"], "additionalProperties": False}
    document = compose(name, base, "input_version", version, {
        "graph": graph, "catalogue": ref("normalized-input-4", "/$defs/catalogue"), "diagnostics": diagnostics,
        "documents": {"type": "object", "properties": {
            "files": {"type": "array", "items": file_row, "maxItems": 1000},
            "references": {"type": "array", "items": reference},
        }, "required": ["files", "references"], "additionalProperties": False},
    }, required_extra=("documents",), title=f"ReqSpindle document-aware normalized generator input {version}")
    document["properties"]["input_version"] = {"const": version}
    document["$defs"] = {"reference": reference, "file": {
        "type": "object", "properties": identity, "required": list(identity), "additionalProperties": False}}
    if version == 4:
        document["$defs"].update(catalogue_defs())
        document["allOf"][1] = engineering_compliance()
    return document


def relax_compliance(node):
    """Released generator contracts tie any warning to non-compliance; document warnings are
    not policy outcomes (RSP-REQ-347). Errors and infos still imply non-compliance and a
    warning-free summary keeps the released compliant/compliant_with_waivers rule; with warnings,
    policy compliance is any evaluated value and the generator checks the totals against policy
    results plus unresolved document references (portal.input.freeze_input). Applied in place.
    """
    if isinstance(node, list):
        for item in node:
            relax_compliance(item)
        return node
    if not isinstance(node, dict):
        return node
    branches = node.get("if", {}).get("properties", {}).get("summary", {}).get("anyOf")
    if isinstance(branches, list) and any("warnings" in branch.get("properties", {}) for branch in branches):
        node["if"]["properties"]["summary"]["anyOf"] = [
            branch for branch in branches if "warnings" not in branch["properties"]]
        node["else"] = {
            "if": {"properties": {"summary": {"required": ["warnings"],
                                              "properties": {"warnings": {"minimum": 1}}}}},
            "then": {"properties": {"policy_compliance": {
                "enum": ["compliant", "compliant_with_waivers", "non_compliant"]}}},
            "else": node["else"],
        }
        return node
    for value in node.values():
        relax_compliance(value)
    return node


def engineering_compliance():
    return relax_compliance(copy.deepcopy(load("normalized-input-2")["allOf"][1]))


def identities(name, domain, base_input, overrides):
    base_properties = {
        "identities-2": load("identities-2")["oneOf"][0]["properties"]["input"],
        "identities-3": load("identities-3")["properties"]["input"],
    }[base_input]
    pointer = "/oneOf/0/properties/input" if base_input == "identities-2" else "/properties/input"
    properties = {key: ref(base_input, f"{pointer}/properties/{key}") for key in base_properties["properties"]}
    properties.update(overrides)
    properties["documents"] = {"type": "object", "properties": {
        "files": {"type": "array", "items": ref("normalized-input-4", "/$defs/file"), "maxItems": 1000},
        "references": {"type": "array", "items": ref("normalized-input-4", "/$defs/reference")},
    }, "required": ["files", "references"], "additionalProperties": False}
    document = head(name, f"ReqSpindle document-aware generation proof ({domain})")
    input_schema = {"type": "object", "properties": properties,
                    "required": [*base_properties["required"], "documents"], "additionalProperties": False}
    if "allOf" in base_properties:
        # Keep the released cross-field proof constraints, relaxed only for document warnings.
        input_schema["allOf"] = relax_compliance(copy.deepcopy(base_properties["allOf"]))
    document.update(type="object", properties={"domain": {"const": domain}, "input": input_schema},
                    required=["domain", "input"], additionalProperties=False)
    return document


def portal_data_standalone():
    document = relax_compliance(copy.deepcopy(load("portal-data-0.2")))
    document["$id"] = IDS["portal-data-0.4"]
    for variant in document["oneOf"]:
        variant["properties"]["schema_version"] = {"const": "0.4"}
    kinds = {variant["properties"]["kind"]["const"]: variant for variant in document["oneOf"]}
    kinds["artifact"]["properties"]["records"]["items"]["properties"]["record"] = ref("artifacts-0.3", "/$defs/artifact")
    kinds["diagnostic"]["properties"]["records"]["items"]["properties"]["record"] = ref("report-0.5", "/$defs/diagnostic")
    kinds["rule"]["properties"]["catalogue"] = ref("normalized-input-4", "/$defs/catalogue")
    for descriptor in (kinds["directory"]["properties"]["children"]["items"],
                       kinds["bootstrap"]["properties"]["directory"]["items"]):
        descriptor["properties"]["kind"]["enum"].append("document")
    kinds["assembly"]["properties"]["row_kind"]["enum"].append("document")
    document["oneOf"].append({
        "type": "object",
        "properties": {
            "schema_version": {"const": "0.4"},
            "generation_id": copy.deepcopy(kinds["artifact"]["properties"]["generation_id"]),
            "kind": {"const": "document"},
            "documents": {"type": "array", "items": {
                "type": "object",
                "properties": {"source": SOURCE_KEY, "path": LOGICAL_PATH,
                               "title": {"type": "string", "minLength": 1}, "text": {"type": "string"}},
                "required": ["source", "path", "title", "text"], "additionalProperties": False,
            }},
        },
        "required": ["schema_version", "generation_id", "kind", "documents"],
        "additionalProperties": False,
    })
    return document


def portal_data_federated():
    raw = json.dumps(load("portal-data-0.3"))
    raw = raw.replace(IDS["portal-data-0.2"], IDS["portal-data-0.4"])
    document = json.loads(raw)
    document["$id"] = IDS["portal-data-0.5"]
    for variant in document["oneOf"]:
        variant["properties"]["schema_version"] = {"const": "0.5"}
    kinds = {index: variant for index, variant in enumerate(document["oneOf"])}
    kinds[5]["properties"]["records"]["items"]["properties"]["record"] = ref("report-0.6", "/$defs/diagnostic")
    kinds[6]["properties"]["catalogue"] = ref("normalized-input-4", "/$defs/catalogue")
    document["oneOf"].append({
        "type": "object",
        "properties": {
            "schema_version": {"const": "0.5"},
            "generation_id": ref("portal-data-0.4", "/oneOf/11/properties/generation_id"),
            "kind": {"const": "document"},
            "documents": ref("portal-data-0.4", "/oneOf/11/properties/documents"),
        },
        "required": ["schema_version", "generation_id", "kind", "documents"],
        "additionalProperties": False,
    })
    return document


def manifest(name, base, version):
    return compose(name, base, "manifest_version", version, {
        "documents": {"type": "array", "items": ref("normalized-input-4", "/$defs/file"), "maxItems": 1000},
    }, required_extra=("documents",), allof=False, title=f"ReqSpindle document-aware portal manifest {version}")


def main():
    graph5 = {"anyOf": [ref("report-0.5", "/$defs/graph"), {"type": "null"}]}
    outputs = {
        "artifacts-0.3": artifacts(),
        "report-0.5": report_standalone(),
        "report-0.6": report_federated(),
        "build-result-0.4": build_result("build-result-0.4", "build-result-0.2", "0.4",
                                         ref("report-0.5", "/$defs/diagnostic")),
        "build-result-0.5": build_result("build-result-0.5", "build-result-0.3", "0.5",
                                         ref("report-0.6", "/$defs/diagnostic")),
        "normalized-input-4": normalized("normalized-input-4", "normalized-input-2", 4, graph5, {
            "type": "array", "items": ref("report-0.5", "/$defs/diagnostic"), "maxItems": 1000}),
        "normalized-input-5": normalized("normalized-input-5", "normalized-input-3", 5, graph5, {
            "type": "array", "items": ref("report-0.6", "/$defs/diagnostic")}),
        "identities-4": identities("identities-4", "reqspindle-generation-v4", "identities-2", {
            "graph": graph5, "catalogue": ref("normalized-input-4", "/$defs/catalogue"),
            "diagnostics": {"type": "array", "items": ref("report-0.5", "/$defs/diagnostic"), "maxItems": 1000},
        }),
        "identities-5": identities("identities-5", "reqspindle-generation-v5", "identities-3", {
            "graph": graph5, "catalogue": ref("normalized-input-4", "/$defs/catalogue"),
            "diagnostics": {"type": "array", "items": ref("report-0.6", "/$defs/diagnostic")},
        }),
        "portal-data-0.4": portal_data_standalone(),
        "portal-data-0.5": portal_data_federated(),
        "portal-manifest-0.3": manifest("portal-manifest-0.3", "portal-manifest-0.1", "0.3"),
        "portal-manifest-0.4": manifest("portal-manifest-0.4", "portal-manifest-0.2", "0.4"),
    }
    for name, document in outputs.items():
        (ROOT / f"{name}.schema.json").write_text(json.dumps(document, indent=2, ensure_ascii=False) + "\n",
                                                  encoding="utf-8")


if __name__ == "__main__":
    main()
