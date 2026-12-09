"""Shared configuration-only validation and policy normalization."""

from .evaluation import ResolvedConfiguration
from .filesystem import TOTAL_LIMIT, patterns, read_input
from .parsing import parse
from .report import Problem, location
from .rules import effective_settings
from .schema import VERSIONED_SCHEMAS, validator

CONFIG_PATH = "reqspindle.yaml"
VALIDATORS = {revision: validator(VERSIONED_SCHEMAS["config", revision])
              for revision in ("0.1", "0.2")}


def identity_key(identity):
    edge = identity.get("relationship", {})
    return identity["rule"], identity["artifact"], edge.get("type"), edge.get("target")


def configuration(root):
    raw = read_input(root, CONFIG_PATH, TOTAL_LIMIT)
    document = parse(raw)
    if not isinstance(document, dict) or not isinstance(document.get("config_version"), str):
        raise Problem("CONFIG_INVALID")
    schema = VALIDATORS.get(document["config_version"])
    if schema is None:
        raise Problem("CONFIG_VERSION_UNSUPPORTED")
    if not schema.is_valid(document):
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
        document["project"], source, includes, len(raw),
        effective_settings(document.get("policies", {})),
        [waivers[key] for key in sorted(waivers)],
    )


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
