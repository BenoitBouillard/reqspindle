"""Load and validate against the bundled offline schema registry."""

from importlib.resources import files
import json

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource
from rfc3339_validator import validate_rfc3339
from rfc3986_validator import validate_rfc3986

VERSIONED_SCHEMAS = {
    (kind, revision): json.loads(
        files("reqspindle").joinpath("schemas", f"{kind}-{revision}.schema.json").read_bytes()
    )
    for kind, revision in (
        ("artifacts", "0.1"), ("config", "0.1"), ("config", "0.2"),
        ("report", "0.1"), ("report", "0.2"), ("rules", "0.1"), ("policies", "0.1"),
    )
}
SCHEMAS = {kind: VERSIONED_SCHEMAS[kind, "0.1"] for kind in ("artifacts", "config", "report")}
REGISTRY = Registry().with_resources(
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
