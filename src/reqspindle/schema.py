"""Load and validate against the bundled offline schema registry."""

from functools import cache
from importlib.resources import files
import json

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource
from referencing.exceptions import NoSuchResource
from rfc3339_validator import validate_rfc3339
from rfc3986_validator import validate_rfc3986

from .references import safe_implementation_path, safe_implementation_selector
from .report import InstalledSchemaError


def _load_schema(name):
    try:
        raw = files("reqspindle").joinpath("schemas", f"{name}.schema.json").read_bytes()
        return json.loads(raw)
    except (OSError, ValueError) as exc:
        raise InstalledSchemaError from exc


VERSIONED_SCHEMAS = {
    (kind, revision): _load_schema(f"{kind}-{revision}")
    for kind, revision in (
        ("artifacts", "0.1"), ("artifacts", "0.2"), ("config", "0.1"), ("config", "0.2"),
        ("config", "0.4"),
        ("report", "0.1"), ("report", "0.2"), ("report", "0.3"),
        ("rules", "0.1"), ("rules", "0.2"), ("policies", "0.1"), ("policies", "0.2"),
        ("build-result", "0.1"), ("build-result", "0.2"), ("next-id-report", "0.1"),
        ("report", "0.4"), ("policies", "0.3"), ("rules", "0.3"), ("traceability", "0.2"),
        ("build-result", "0.3"), ("artifacts", "0.3"), ("report", "0.5"), ("report", "0.6"),
        ("build-result", "0.4"), ("build-result", "0.5"),
        ("config", "0.5"), ("report", "0.7"), ("report", "0.8"),
        ("build-result", "0.6"), ("build-result", "0.7"),
    )
}
SCHEMAS = {kind: VERSIONED_SCHEMAS[kind, "0.1"] for kind in ("artifacts", "config", "report")}
PORTAL_SCHEMA_NAMES = (
    "identities-1", "normalized-input-1", "portal-data-0.1",
    "portal-manifest-0.1", "project-config-0.3", "shared", "supplemental-resources-0.1",
    "authority", "facts", "identities-2", "normalized-input-2", "portal-data-0.2",
    "m4-config-0.2", "m4-project-config-0.3", "shared-2", "traceability-0.1",
    "normalized-input-3", "identities-3", "portal-data-0.3", "portal-manifest-0.2",
    "normalized-input-4", "normalized-input-5", "identities-4", "identities-5",
    "portal-data-0.4", "portal-data-0.5", "portal-manifest-0.3", "portal-manifest-0.4",
    "normalized-input-6", "normalized-input-7", "identities-6", "identities-7",
    "portal-data-0.6", "portal-data-0.7",
    "normalized-input-8", "normalized-input-9", "identities-8", "identities-9",
)
FEDERATION_SCHEMA_START = PORTAL_SCHEMA_NAMES.index("normalized-input-3")
M4_SCHEMA_NAMES = PORTAL_SCHEMA_NAMES[7:FEDERATION_SCHEMA_START]
M5_SCHEMA_NAMES = PORTAL_SCHEMA_NAMES[FEDERATION_SCHEMA_START:]
PORTAL_SCHEMA_IDS = {
    **{f"https://reqspindle.invalid/planning/m3/{name}.schema.json": name
       for name in PORTAL_SCHEMA_NAMES[:7]},
    **{f"https://reqspindle.invalid/planning/m4/{name.removeprefix('m4-')}.schema.json": name
       for name in M4_SCHEMA_NAMES},
    **{f"https://reqspindle.invalid/schema/{name}.schema.json": name for name in M5_SCHEMA_NAMES},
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


# Register every packaged identity before validating a record. Resolving a
# missing resource lazily would repeatedly crawl the graph of closed schemas
# for each diagnostic or relationship in a shard.
REGISTRY = Registry().with_resources(
    (schema["$id"], Resource.from_contents(schema)) for schema in VERSIONED_SCHEMAS.values()
).with_resources(
    (uri, _retrieve_portal_schema(uri)) for uri in PORTAL_SCHEMA_IDS
).crawl()
FORMATS = FormatChecker()
FORMATS.checks("implementation-reference-path")(
    lambda value: not isinstance(value, str) or safe_implementation_path(value)
)
FORMATS.checks("implementation-reference-selector")(
    lambda value: not isinstance(value, str) or safe_implementation_selector(value)
)


@FORMATS.checks("date-time")
def date_time(value):
    return not isinstance(value, str) or validate_rfc3339(value.upper())


@FORMATS.checks("uri")
def uri(value):
    return not isinstance(value, str) or bool(validate_rfc3986(value, rule="URI"))


def validator(schema):
    return Draft202012Validator(schema, registry=REGISTRY, format_checker=FORMATS)


CONFIG = validator(SCHEMAS["config"])
ARTIFACT_VALIDATORS = {
    revision: validator({"$ref": schema["$id"] + "#/$defs/artifact"})
    for (kind, revision), schema in VERSIONED_SCHEMAS.items() if kind == "artifacts"
}
ARTIFACT_ID = SCHEMAS["artifacts"]["$defs"]["artifactId"]["pattern"]
TYPES = {
    variant["properties"]["type"]["const"]: variant["properties"]["id"]["pattern"]
    for variant in SCHEMAS["artifacts"]["$defs"]["artifact"]["oneOf"]
}
