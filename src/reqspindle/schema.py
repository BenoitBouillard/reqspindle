"""Load and validate against the bundled offline schema registry."""

from functools import cache
from importlib.resources import files
import json

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource
from referencing.exceptions import NoSuchResource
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
PORTAL_SCHEMA_NAMES = (
    "build-result-0.1", "context-profiles-1", "disclosure-projection-0.1",
    "engineering-handoff-0.1", "feedback-0.1", "feedback-response-0.1",
    "identities-1", "managed-transaction-1", "normalized-input-1", "portal-data-0.1",
    "portal-manifest-0.1", "project-config-0.3", "shared", "supplemental-resources-0.1",
    "url-state-1", "workspace-0.1", "workspace-backup-0.1",
)
PORTAL_SCHEMA_IDS = {
    f"https://reqspindle.invalid/planning/m3/{name}.schema.json": name
    for name in PORTAL_SCHEMA_NAMES
}


@cache
def portal_schema(name):
    if name not in PORTAL_SCHEMA_NAMES:
        raise KeyError(name)
    return _load_schema(name)


@cache
def _retrieve_portal_schema(uri):
    name = PORTAL_SCHEMA_IDS.get(uri)
    if name is None:
        raise NoSuchResource(ref=uri)
    schema = portal_schema(name)
    if schema["$id"] != uri:
        raise NoSuchResource(ref=uri)
    return Resource.from_contents(schema)


REGISTRY = Registry(retrieve=_retrieve_portal_schema).with_resources(
    (schema["$id"], Resource.from_contents(schema)) for schema in VERSIONED_SCHEMAS.values()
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
