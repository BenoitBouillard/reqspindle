"""Shared configuration-only validation and policy normalization."""

from dataclasses import dataclass
from hashlib import sha256

from .evaluation import ResolvedConfiguration
from .filesystem import TOTAL_LIMIT, patterns, read_input, stat_signature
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
SUPPORTED_VERSIONS = frozenset({"0.1", "0.2", "0.3", "0.4", "0.5"})
V03 = portal_schema("m4-project-config-0.3")
COMMON_V03 = validator({"$ref": V03["$id"] + "#/$defs/common"})
COMMON_V04 = validator({"$ref": VERSIONED_SCHEMAS["config", "0.4"]["$id"] + "#/$defs/common"})
COMMON_V05 = validator({"$ref": VERSIONED_SCHEMAS["config", "0.5"]["$id"] + "#/$defs/common"})
CONTEXT_VALIDATORS = {"0.4": COMMON_V04, "0.5": COMMON_V05}


@dataclass(frozen=True)
class CommonConfiguration:
    version: str
    document: dict
    bytes_used: int
    context: str = "standalone"
    digest: str | None = None
    file_binding: tuple | None = None


def identity_key(identity):
    edge = identity.get("relationship", {})
    return identity["rule"], identity["artifact"], edge.get("type"), edge.get("target")


def read_common(root, remaining=TOTAL_LIMIT, *, read=None):
    signature = None

    def capture(_raw, info):
        nonlocal signature
        signature = stat_signature(info)

    if read is None:
        raw = read_input(root, CONFIG_PATH, remaining, capture=capture)
    else:
        raw = read(root, CONFIG_PATH, capture=capture)
    return decode_common(raw, file_binding=signature)


def decode_common(raw, *, file_binding=None, **parse_limits):
    document = parse(raw, **parse_limits)
    if not isinstance(document, dict) or not isinstance(document.get("config_version"), str):
        raise Problem("CONFIG_INVALID")
    revision = document["config_version"]
    if revision not in SUPPORTED_VERSIONS:
        raise Problem("CONFIG_VERSION_UNSUPPORTED")
    context = "standalone"
    if revision in CONTEXT_VALIDATORS:
        valid = CONTEXT_VALIDATORS[revision].is_valid(document)
        if valid:
            context = document["context"]
    elif revision == "0.3":
        valid = COMMON_V03.is_valid(document)
    else:
        allowed = COMMON_KEYS | ({"policies", "waivers"} if revision == "0.2" else set())
        project = document.get("project")
        valid = (COMMON_KEYS <= document.keys() <= allowed
                 and isinstance(project, str) and bool(project.strip())
                 and isinstance(document["sources"], list))
    if not valid:
        raise Problem("CONFIG_INVALID")
    digest = sha256(raw).hexdigest() if context == "federated-project" else None
    return CommonConfiguration(revision, document, len(raw), context, digest, file_binding)


def resolve_engineering(common):
    revision, document = common.version, common.document
    if common.context == "federated-project":
        raise Problem("CONFIG_INVALID")
    # Configuration 0.5 (M3.5) adds only the owning source's documents list.
    declared = document.get("documents") if revision == "0.5" else None
    if revision in {"0.3", "0.4", "0.5"}:
        document = {key: value for key, value in document.items()
                    if key not in {"portal", "context", "documents"}}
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
        if key in waivers or (common.context == "federated-source"
                              and waiver["artifact"].partition("-")[0] not in source["namespaces"]):
            raise Problem("CONFIG_INVALID")
        waivers[key] = waiver
    return ResolvedConfiguration(
        document["project"], source, includes, common.bytes_used,
        effective_settings(document.get("policies", {})),
        [waivers[key] for key in sorted(waivers)],
        None if declared is None else tuple(declared),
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
