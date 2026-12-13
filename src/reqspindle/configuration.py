"""Shared configuration-only validation and policy normalization."""

from dataclasses import dataclass

from .evaluation import ResolvedConfiguration
from .filesystem import TOTAL_LIMIT, patterns, read_input
from .parsing import parse
from .report import Problem, location
from .rules import effective_settings
from .schema import VERSIONED_SCHEMAS, portal_schema, validator

CONFIG_PATH = "reqspindle.yaml"
VALIDATORS = {
    "0.1": validator(VERSIONED_SCHEMAS["config", "0.1"]),
    "0.2": validator(portal_schema("m4-config-0.2")),
}
COMMON_KEYS = frozenset({"config_version", "project", "sources"})
SUPPORTED_VERSIONS = frozenset({"0.1", "0.2", "0.3"})
V03 = portal_schema("m4-project-config-0.3")
COMMON_V03 = validator({"$ref": V03["$id"] + "#/$defs/common"})


@dataclass(frozen=True)
class CommonConfiguration:
    version: str
    document: dict
    bytes_used: int


def identity_key(identity):
    edge = identity.get("relationship", {})
    return identity["rule"], identity["artifact"], edge.get("type"), edge.get("target")


def read_common(root):
    raw = read_input(root, CONFIG_PATH, TOTAL_LIMIT)
    return decode_common(raw)


def decode_common(raw, **parse_limits):
    document = parse(raw, **parse_limits)
    if not isinstance(document, dict) or not isinstance(document.get("config_version"), str):
        raise Problem("CONFIG_INVALID")
    revision = document["config_version"]
    if revision not in SUPPORTED_VERSIONS:
        raise Problem("CONFIG_VERSION_UNSUPPORTED")
    if revision == "0.3":
        valid = COMMON_V03.is_valid(document)
    else:
        allowed = COMMON_KEYS | ({"policies", "waivers"} if revision == "0.2" else set())
        project = document.get("project")
        valid = (COMMON_KEYS <= document.keys() <= allowed
                 and isinstance(project, str) and bool(project.strip())
                 and isinstance(document["sources"], list))
    if not valid:
        raise Problem("CONFIG_INVALID")
    return CommonConfiguration(revision, document, len(raw))


def resolve_engineering(common):
    revision, document = common.version, common.document
    if revision == "0.3":
        document = {key: value for key, value in document.items() if key != "portal"}
        revision = document["config_version"] = "0.2"
    if not VALIDATORS[revision].is_valid(document):
        raise Problem("CONFIG_INVALID")
    sources = document["sources"]
    if len(sources) != 1:
        raise Problem("SOURCE_COUNT_UNSUPPORTED")
    source = sources[0]
    if source["path"] != ".":
        raise Problem("CONFIG_INVALID")
    includes = patterns(source["include"])
    waivers = {}
    for waiver in document.get("waivers", ()):
        key = identity_key(waiver)
        if key in waivers:
            raise Problem("CONFIG_INVALID")
        waivers[key] = waiver
    return ResolvedConfiguration(
        document["project"], source, includes, common.bytes_used,
        effective_settings(document.get("policies", {})),
        [waivers[key] for key in sorted(waivers)],
    )


def configuration(root):
    return resolve_engineering(read_common(root))


def resolve_configuration(root, run):
    loc = location(None, CONFIG_PATH)
    try:
        return configuration(root)
    except FileNotFoundError:
        run.add("CONFIG_MISSING", loc)
    except OSError:
        run.add("INPUT_UNREADABLE", loc)
    except Problem as exc:
        run.add(str(exc), loc)
    return None
