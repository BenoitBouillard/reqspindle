"""Derive the M3.5 configuration 0.5 and project-document successor schemas.

The committed files under schemas/ are authoritative. This helper documents how
each project-tier successor composes the released M3.4 (artifact-tier) schemas
by reference and overrides only the members that carry diagnostics or document
facts. Released schema files are never edited. Design: docs/architecture/
m3-5-project-documents.md (C1, C6, C7).
Run from the repository root: python scripts/m35_derive_schemas.py
"""

import copy
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import m34_derive_schemas as m34  # noqa: E402

ROOT = m34.ROOT
IDS = dict(m34.IDS)
NEW = ("config-0.5", "report-0.7", "report-0.8", "build-result-0.6", "build-result-0.7",
       "normalized-input-6", "normalized-input-7", "identities-6", "identities-7",
       "portal-data-0.6", "portal-data-0.7")
IDS.update({"config-0.4": m34.BASE + "schemas/config-0.4.schema.json",
            "config-0.5": m34.BASE + "schemas/config-0.5.schema.json"})
IDS.update({name: m34.BASE + f"schema/{name}.schema.json" for name in NEW if name != "config-0.5"})
m34.IDS.update(IDS)
load, ref = m34.load, m34.ref
CONFIG_PATH = "reqspindle.yaml"
CONFIG_REASONS = [reason for reason in m34.REASONS if reason != "section_missing"]


def configuration():
    raw = json.dumps(load("config-0.4")).replace(IDS["config-0.4"], IDS["config-0.5"])
    document = json.loads(raw)
    document["title"] = "ReqSpindle configuration 0.5"
    for context in ("standalone", "federated-source", "federated-project"):
        document["$defs"][context]["properties"]["config_version"] = {"const": "0.5"}
    for context in ("standalone", "federated-source"):
        document["$defs"][context]["properties"]["documents"] = {
            "type": "array", "items": ref("artifacts-0.3", "/$defs/documentReference"), "uniqueItems": True,
            "$comment": "Whole Markdown documents relative to the repository root; references are evaluated semantically.",
        }
    return document


def configuration_diagnostic():
    """A configuration-declared reference warning: no artifact, located at the root configuration."""
    released = ref("report-0.5", "/$defs/document_diagnostic/properties")["$ref"]
    properties = {key: {"$ref": f"{released}/{key}"} for key in (
        "message", "related_locations", "related_location_count", "details_complete")}
    return {
        "type": "object",
        "properties": {
            "code": {"const": "DOCUMENT_REFERENCE_INVALID"}, "severity": {"const": "warning"},
            **properties,
            "artifact_id": {"type": "null"},
            "location": {"type": "object", "properties": {
                "source": ref("artifacts-0.1", "/$defs/sourceKey"), "path": {"const": CONFIG_PATH}},
                "required": ["source", "path"], "additionalProperties": False},
            "document": {
                "type": "object",
                "properties": {"reference": ref("artifacts-0.3", "/$defs/documentReference"),
                               "reason": {"enum": CONFIG_REASONS}},
                "required": ["reference", "reason"], "additionalProperties": False,
            },
        },
        "required": ["code", "severity", "message", "artifact_id", "location", "related_locations",
                     "related_location_count", "details_complete", "document"],
        "additionalProperties": False,
    }


def report(name, base, version, released_diagnostic, title):
    document = m34.compose(name, base, "report_version", version, {}, title=title)
    diagnostics = copy.deepcopy(load(base)["properties"]["diagnostics"])
    diagnostics["items"] = {"$ref": "#/$defs/diagnostic"}
    document["properties"]["diagnostics"] = diagnostics
    document["$defs"] = {"diagnostic": {"oneOf": [
        released_diagnostic, ref("report-0.5", "/$defs/document_diagnostic"),
        ref("report-0.7", "/$defs/configuration_document_diagnostic"),
    ]}}
    if version == "0.7":
        document["$defs"]["configuration_document_diagnostic"] = configuration_diagnostic()
    return document


def build_result(name, base, version, diagnostics):
    document = m34.compose(name, base, "build_version", version, {},
                           title=f"ReqSpindle project-document build result {version}")
    released = load(base)["properties"]["diagnostics"]
    engineering = copy.deepcopy(released["properties"]["engineering"])
    engineering["oneOf"][0]["items"] = diagnostics
    document["properties"]["diagnostics"] = {
        "type": "object",
        "properties": {"engineering": engineering, "portal": ref(base, "/properties/diagnostics/properties/portal")},
        "required": ["engineering", "portal"], "additionalProperties": False,
    }
    return document


def documents_defs():
    configuration_reference = {
        "type": "object",
        "properties": {
            "origin": {"const": "configuration"},
            "index": {"type": "integer", "minimum": 0},
            "reference": ref("artifacts-0.3", "/$defs/documentReference"),
            "source": m34.SOURCE_KEY,
            "path": {"anyOf": [m34.LOGICAL_PATH, {"type": "null"}]},
            "fragment": {"type": "null"},
            "state": {"enum": ["resolved", "target_unavailable"]},
            "reason": {"anyOf": [{"enum": CONFIG_REASONS}, {"type": "null"}]},
        },
        "required": ["origin", "index", "reference", "source", "path", "fragment", "state", "reason"],
        "additionalProperties": False,
    }
    project = {
        "type": "array",
        "items": {"type": "object", "properties": {
            "source": m34.SOURCE_KEY,
            "references": {"type": "array", "items": ref("artifacts-0.3", "/$defs/documentReference"),
                           "uniqueItems": True},
        }, "required": ["source", "references"], "additionalProperties": False},
    }
    return {
        "reference": {"oneOf": [ref("normalized-input-4", "/$defs/reference"),
                                {"$ref": "#/$defs/configuration_reference"}]},
        "configuration_reference": configuration_reference,
        "project": project,
    }


def documents_member(files):
    return {"type": "object", "properties": {
        "files": files,
        "references": {"type": "array", "items": ref("normalized-input-6", "/$defs/reference")},
        "project": ref("normalized-input-6", "/$defs/project"),
    }, "required": ["files", "references", "project"], "additionalProperties": False}


def normalized(name, base, version, diagnostics):
    document = m34.compose(name, base, "input_version", version, {
        "diagnostics": diagnostics,
        "documents": documents_member(ref("normalized-input-4", "/properties/documents/properties/files")),
    }, title=f"ReqSpindle project-document normalized generator input {version}")
    if version == 6:
        document["$defs"] = documents_defs()
    return document


def identities(name, domain, base, diagnostics):
    released = load(base)["properties"]["input"]
    pointer = "/properties/input"
    properties = {key: ref(base, f"{pointer}/properties/{key}") for key in released["properties"]}
    properties["diagnostics"] = diagnostics
    properties["documents"] = documents_member(
        {"type": "array", "items": ref("normalized-input-4", "/$defs/file"), "maxItems": 1000})
    input_schema = {"type": "object", "properties": properties, "required": list(released["required"]),
                    "additionalProperties": False}
    if "allOf" in released:
        input_schema["allOf"] = [ref(base, f"{pointer}/allOf/{index}") for index in range(len(released["allOf"]))]
    document = m34.head(name, f"ReqSpindle project-document generation proof ({domain})")
    document.update(type="object", properties={"domain": {"const": domain}, "input": input_schema},
                    required=["domain", "input"], additionalProperties=False)
    return document


def portal_data(name, base, version, diagnostic, replacements):
    raw = json.dumps(load(base))
    for old, new in replacements:
        raw = raw.replace(IDS[old], IDS[new])
    document = json.loads(raw)
    document["$id"] = IDS[name]
    for variant in document["oneOf"]:
        variant["properties"]["schema_version"] = {"const": version}
    document["oneOf"][5]["properties"]["records"]["items"]["properties"]["record"] = diagnostic
    if "title" in document:
        document["title"] = document["title"].replace(load(base)["title"], f"ReqSpindle portal data {version}")
    return document


def main():
    outputs = {
        "config-0.5": configuration(),
        "report-0.7": report("report-0.7", "report-0.5", "0.7", ref("report-0.3", "/$defs/diagnostic"),
                             "ReqSpindle project-document validation report 0.7"),
        "report-0.8": report("report-0.8", "report-0.6", "0.8", ref("report-0.4", "/$defs/diagnostic"),
                             "ReqSpindle project-document federated validation report 0.8"),
        "build-result-0.6": build_result("build-result-0.6", "build-result-0.4", "0.6",
                                         ref("report-0.7", "/$defs/diagnostic")),
        "build-result-0.7": build_result("build-result-0.7", "build-result-0.5", "0.7",
                                         ref("report-0.8", "/$defs/diagnostic")),
        "normalized-input-6": normalized("normalized-input-6", "normalized-input-4", 6, {
            "type": "array", "items": ref("report-0.7", "/$defs/diagnostic"), "maxItems": 1000}),
        "normalized-input-7": normalized("normalized-input-7", "normalized-input-5", 7, {
            "type": "array", "items": ref("report-0.8", "/$defs/diagnostic")}),
        "identities-6": identities("identities-6", "reqspindle-generation-v6", "identities-4", {
            "type": "array", "items": ref("report-0.7", "/$defs/diagnostic"), "maxItems": 1000}),
        "identities-7": identities("identities-7", "reqspindle-generation-v7", "identities-5", {
            "type": "array", "items": ref("report-0.8", "/$defs/diagnostic")}),
        "portal-data-0.6": portal_data("portal-data-0.6", "portal-data-0.4", "0.6",
                                       ref("report-0.7", "/$defs/diagnostic"),
                                       (("portal-data-0.4", "portal-data-0.6"),)),
        "portal-data-0.7": portal_data("portal-data-0.7", "portal-data-0.5", "0.7",
                                       ref("report-0.8", "/$defs/diagnostic"),
                                       (("portal-data-0.4", "portal-data-0.6"), ("portal-data-0.5", "portal-data-0.7"))),
    }
    for name, document in outputs.items():
        (ROOT / f"{name}.schema.json").write_text(json.dumps(document, indent=2, ensure_ascii=False) + "\n",
                                                  encoding="utf-8")


if __name__ == "__main__":
    main()
