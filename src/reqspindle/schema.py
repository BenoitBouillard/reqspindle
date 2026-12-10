"""Load and validate against the bundled offline schema registry."""

from importlib.resources import files
import json

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource
from rfc3339_validator import validate_rfc3339
from rfc3986_validator import validate_rfc3986

def _load_schema(name):
    return json.loads(files("reqspindle").joinpath("schemas", f"{name}.schema.json").read_bytes())


VERSIONED_SCHEMAS = {
    (kind, revision): _load_schema(f"{kind}-{revision}")
    for kind, revision in (
        ("artifacts", "0.1"), ("config", "0.1"), ("config", "0.2"),
        ("report", "0.1"), ("report", "0.2"), ("rules", "0.1"), ("policies", "0.1"),
    )
}
SCHEMAS = {kind: VERSIONED_SCHEMAS[kind, "0.1"] for kind in ("artifacts", "config", "report")}
PORTAL_SCHEMAS = {
    name: _load_schema(name)
    for name in (
        "build-result-0.1", "context-profiles-1", "disclosure-projection-0.1",
        "engineering-handoff-0.1", "feedback-0.1", "feedback-response-0.1",
        "identities-1", "managed-transaction-1", "normalized-input-1", "portal-data-0.1",
        "portal-manifest-0.1", "project-config-0.3", "shared", "supplemental-resources-0.1",
        "url-state-1", "workspace-0.1", "workspace-backup-0.1",
    )
}
REGISTRY = Registry().with_resources(
    (schema["$id"], Resource.from_contents(schema))
    for group in (VERSIONED_SCHEMAS, PORTAL_SCHEMAS)
    for schema in group.values()
)
FORMATS = FormatChecker()


@FORMATS.checks("date-time")
def date_time(value):
    return not isinstance(value, str) or validate_rfc3339(value.upper())


@FORMATS.checks("uri")
def uri(value):
    return not isinstance(value, str) or bool(validate_rfc3986(value, rule="URI"))


def validator(schema):
    return Draft202012Validator(schema, registry=REGISTRY, format_checker=FORMATS)


CONFIG = validator(SCHEMAS["config"])
ARTIFACT = validator({"$ref": SCHEMAS["artifacts"]["$id"] + "#/$defs/artifact"})
ARTIFACT_ID = SCHEMAS["artifacts"]["$defs"]["artifactId"]["pattern"]
TYPES = {
    variant["properties"]["type"]["const"]: variant["properties"]["id"]["pattern"]
    for variant in SCHEMAS["artifacts"]["$defs"]["artifact"]["oneOf"]
}
